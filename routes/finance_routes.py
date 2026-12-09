"""Finance, Expense & Profit Calculator, Market Prices & Farming Knowledge Routes."""

from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import db
from database.models import Expense
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity
from services.crop_engine import get_all_localized_crops
from services.market_service import get_market_filters, query_market_prices
from services.knowledge_data import get_knowledge_articles

finance_bp = Blueprint("finance", __name__)


def _to_float(val, default=0.0) -> float:
    try:
        v = float(val)
        return max(0.0, v)
    except (ValueError, TypeError):
        return default


@finance_bp.route("/expenses", methods=["GET", "POST"])
@login_required
def expenses():
    user = get_current_user()
    lang = get_active_lang()
    calc_result = None

    if request.method == "POST":
        crop = (request.form.get("crop") or "").strip() or "Selected Crop"
        land_area = _to_float(request.form.get("land_area"), 1.0) or 1.0
        land_unit = request.form.get("land_unit") or "acres"

        cats = {
            "seed": _to_float(request.form.get("seed_cost")),
            "fertiliser": _to_float(request.form.get("fertiliser_cost")),
            "labour": _to_float(request.form.get("labour_cost")),
            "irrigation": _to_float(request.form.get("irrigation_cost")),
            "equipment": _to_float(request.form.get("equipment_cost")),
            "transport": _to_float(request.form.get("transport_cost")),
            "other": _to_float(request.form.get("other_cost")),
        }
        total_cost = round(sum(cats.values()), 2)
        est_yield = _to_float(request.form.get("estimated_yield"))
        exp_price = _to_float(request.form.get("expected_price"))

        cost_per_unit = round(total_cost / land_area, 2)
        break_even = round(total_cost / est_yield, 2) if est_yield > 0 else None
        est_revenue = round(est_yield * exp_price, 2) if (est_yield > 0 and exp_price > 0) else None
        est_profit = round(est_revenue - total_cost, 2) if est_revenue is not None else None

        scenarios = []
        if est_yield > 0 and exp_price > 0:
            for label, factor in [("-15% Lower Price", 0.85), ("Expected Price", 1.0), ("+15% Higher Price", 1.15)]:
                p = round(exp_price * factor, 2)
                rev = round(est_yield * p, 2)
                scenarios.append({"label": label, "price": p, "revenue": rev, "profit": round(rev - total_cost, 2)})

        calc_result = {
            "crop": crop,
            "land_area": land_area,
            "land_unit": land_unit,
            "categories": cats,
            "total_cost": total_cost,
            "cost_per_unit": cost_per_unit,
            "estimated_yield": est_yield,
            "expected_price": exp_price,
            "break_even": break_even,
            "est_revenue": est_revenue,
            "est_profit": est_profit,
            "scenarios": scenarios,
        }

        if request.form.get("action") == "save":
            rec = Expense(
                user_id=user.id,
                crop=crop,
                land_area=land_area,
                land_unit=land_unit,
                expense_categories=cats,
                total_cost=total_cost,
                expected_price=exp_price or None,
                estimated_yield=est_yield or None,
            )
            db.session.add(rec)
            db.session.commit()
            log_activity(user.id, "expense", f"Saved Expense Record for {crop} (₹{total_cost:,.0f})", {"expense_id": rec.id})
            flash("Expense record saved to your account!", "success")
            return redirect(url_for("finance.expenses"))

    records = Expense.query.filter_by(user_id=user.id).order_by(Expense.created_at.desc()).all()
    crops = get_all_localized_crops(lang)
    return render_template("expense_calculator.html", user=user, lang=lang, records=records, crops=crops, calc=calc_result)


@finance_bp.route("/expenses/delete/<int:exp_id>", methods=["POST"])
@login_required
def delete_expense(exp_id: int):
    user = get_current_user()
    rec = Expense.query.filter_by(id=exp_id, user_id=user.id).first_or_404()
    db.session.delete(rec)
    db.session.commit()
    flash("Expense record deleted.", "info")
    return redirect(url_for("finance.expenses"))


@finance_bp.route("/api/expenses", methods=["GET", "POST"])
@login_required
def api_expenses():
    user = get_current_user()
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        cats = data.get("expense_categories") or {}
        total_cost = round(sum(_to_float(v) for v in cats.values()), 2)
        rec = Expense(
            user_id=user.id,
            crop=(data.get("crop") or "Crop").strip(),
            land_area=_to_float(data.get("land_area"), 1.0) or 1.0,
            land_unit=data.get("land_unit") or "acres",
            expense_categories=cats,
            total_cost=total_cost,
            expected_price=_to_float(data.get("expected_price")) or None,
            estimated_yield=_to_float(data.get("estimated_yield")) or None,
        )
        db.session.add(rec)
        db.session.commit()
        return jsonify({"id": rec.id, "total_cost": rec.total_cost}), 201

    records = Expense.query.filter_by(user_id=user.id).order_by(Expense.created_at.desc()).all()
    return jsonify(
        {
            "expenses": [
                {
                    "id": e.id,
                    "crop": e.crop,
                    "land_area": e.land_area,
                    "land_unit": e.land_unit,
                    "total_cost": e.total_cost,
                    "created_at": e.created_at.isoformat(),
                }
                for e in records
            ]
        }
    )


@finance_bp.route("/market")
@login_required
def market():
    user = get_current_user()
    lang = get_active_lang()
    crop_id = (request.args.get("crop") or "").strip()
    district = (request.args.get("district") or "").strip()

    crop_opts, district_opts = get_market_filters(lang)
    prices = query_market_prices(crop_id=crop_id, district=district, lang=lang)

    if crop_id or district:
        log_activity(
            user.id,
            "market_search",
            f"Searched Market Prices ({crop_id or 'All crops'} / {district or 'All districts'})",
            {"crop_id": crop_id, "district": district},
        )

    return render_template(
        "market_prices.html",
        user=user,
        lang=lang,
        crop_opts=crop_opts,
        district_opts=district_opts,
        selected_crop=crop_id,
        selected_district=district,
        prices=prices,
    )


@finance_bp.route("/api/market")
@login_required
def api_market():
    lang = get_active_lang()
    crop_id = (request.args.get("crop") or "").strip()
    district = (request.args.get("district") or "").strip()
    return jsonify({"prices": query_market_prices(crop_id=crop_id, district=district, lang=lang)})


@finance_bp.route("/knowledge")
@login_required
def knowledge():
    user = get_current_user()
    lang = get_active_lang()
    category = (request.args.get("category") or "").strip()
    all_articles = get_knowledge_articles(lang)
    filtered = get_knowledge_articles(lang, category=category)
    return render_template(
        "knowledge.html",
        user=user,
        lang=lang,
        all_articles=all_articles,
        articles=filtered,
        selected_category=category,
    )
