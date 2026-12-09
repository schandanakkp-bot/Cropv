"""Crop Recommendation, Full Crop Details, Saving, Comparison & Download Routes."""

from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, Response
from database import db
from database.models import FarmDetail, Recommendation, SavedCrop, SoilReport, Reminder
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity
from services.crop_engine import (
    recommend_crops_simple,
    recommend_crops_advanced,
    get_localized_crop,
    get_all_localized_crops,
)
from services.beginner_guide_service import build_beginner_profit_plan

crop_bp = Blueprint("crop", __name__)


@crop_bp.route("/recommend", methods=["GET", "POST"])
@login_required
def recommend():
    user = get_current_user()
    lang = get_active_lang()

    latest_farm = FarmDetail.query.filter_by(user_id=user.id).order_by(FarmDetail.updated_at.desc()).first()
    latest_soil = SoilReport.query.filter_by(user_id=user.id).order_by(SoilReport.uploaded_at.desc()).first()

    if request.method == "POST":
        mode = request.form.get("mode", "simple")
        district = (request.form.get("district") or user.district).strip()
        village = (request.form.get("village") or user.village).strip()

        def _opt_float(val):
            try:
                return float(val) if val not in (None, "") else None
            except ValueError:
                return None

        land_area = _opt_float(request.form.get("land_area")) or 1.0
        land_unit = request.form.get("land_unit") or "acres"
        soil_type = request.form.get("soil_type") or "Not sure"
        irrigation_type = request.form.get("irrigation_type") or "Not sure"
        water_availability = request.form.get("water_availability") or "Not sure"

        # Save or update FarmDetails
        farm = FarmDetail(
            user_id=user.id,
            district=district,
            village=village,
            land_area=land_area,
            land_unit=land_unit,
            soil_type=soil_type,
            irrigation_type=irrigation_type,
            water_availability=water_availability,
            soil_ph=_opt_float(request.form.get("soil_ph")),
            nitrogen=_opt_float(request.form.get("nitrogen")),
            phosphorus=_opt_float(request.form.get("phosphorus")),
            potassium=_opt_float(request.form.get("potassium")),
        )
        db.session.add(farm)
        db.session.flush()

        if mode == "advanced":
            input_details = {
                "mode": "advanced",
                "district": district,
                "village": village,
                "soil_ph": farm.soil_ph,
                "nitrogen": farm.nitrogen,
                "phosphorus": farm.phosphorus,
                "potassium": farm.potassium,
                "temperature": _opt_float(request.form.get("temperature")),
                "humidity": _opt_float(request.form.get("humidity")),
                "rainfall": _opt_float(request.form.get("rainfall")),
                "soil_type": soil_type,
                "irrigation_type": irrigation_type,
            }
            ranked, explanation = recommend_crops_advanced(input_details, lang=lang)
        else:
            input_details = {
                "mode": "simple",
                "district": district,
                "village": village,
                "land_area": land_area,
                "land_unit": land_unit,
                "season": request.form.get("season") or "Kharif",
                "soil_type": soil_type,
                "irrigation_type": irrigation_type,
                "water_availability": water_availability,
                "budget": _opt_float(request.form.get("budget")),
                "previous_crop": (request.form.get("previous_crop") or "").strip(),
            }
            ranked, explanation = recommend_crops_simple(input_details, lang=lang)

        stored_summary = [
            {"crop_id": c["id"], "score": c["score"], "category": c["category"]} for c in ranked
        ]
        rec = Recommendation(
            user_id=user.id,
            farm_id=farm.id,
            mode=mode,
            recommended_crops=stored_summary,
            input_details=input_details,
            explanation=explanation,
            is_saved=False,
        )
        db.session.add(rec)
        db.session.commit()

        top_name = ranked[0]["name"] if ranked else "Crops"
        log_activity(
            user.id,
            "recommendation",
            f"Generated {mode.title()} Recommendation (Top: {top_name})",
            {"recommendation_id": rec.id, "mode": mode},
        )
        return redirect(url_for("crop.recommendation_results", rec_id=rec.id))

    all_crops = get_all_localized_crops(lang)
    return render_template(
        "recommend.html",
        user=user,
        lang=lang,
        latest_farm=latest_farm,
        latest_soil=latest_soil,
        all_crops=all_crops,
    )


@crop_bp.route("/recommend/results/<int:rec_id>")
@login_required
def recommendation_results(rec_id: int):
    user = get_current_user()
    lang = get_active_lang()
    rec = Recommendation.query.filter_by(id=rec_id, user_id=user.id).first_or_404()

    enriched_crops = []
    for item in rec.recommended_crops:
        crop = get_localized_crop(item["crop_id"], lang)
        if crop:
            enriched_crops.append({**crop, "score": item["score"], "category": item.get("category", "")})

    saved_ids = {sc.crop_id for sc in SavedCrop.query.filter_by(user_id=user.id).all()}
    return render_template(
        "recommend_results.html",
        user=user,
        lang=lang,
        rec=rec,
        crops=enriched_crops,
        saved_ids=saved_ids,
    )


@crop_bp.route("/recommend/save/<int:rec_id>", methods=["POST"])
@login_required
def save_recommendation(rec_id: int):
    user = get_current_user()
    rec = Recommendation.query.filter_by(id=rec_id, user_id=user.id).first_or_404()
    rec.is_saved = True
    db.session.commit()
    flash("Recommendation saved to your Farm History!", "success")
    return redirect(url_for("crop.recommendation_results", rec_id=rec.id))


@crop_bp.route("/recommend/download/<int:rec_id>")
@login_required
def download_recommendation(rec_id: int):
    user = get_current_user()
    lang = get_active_lang()
    rec = Recommendation.query.filter_by(id=rec_id, user_id=user.id).first_or_404()

    lines = [
        "CropVision - Smart Farming Decision Support System",
        "=" * 54,
        f"Farmer: {user.full_name} ({user.district}, {user.village})",
        f"Date: {rec.created_at.strftime('%Y-%m-%d %H:%M UTC')}",
        f"Mode: {rec.mode.upper()}",
        f"Summary: {(rec.explanation or {}).get('summary', '')}",
        "",
        "Input Details:",
    ]
    for k, v in rec.input_details.items():
        if v not in (None, ""):
            lines.append(f"  - {k}: {v}")
    lines.append("")
    lines.append("Recommended Crops:")
    for idx, item in enumerate(rec.recommended_crops, 1):
        c = get_localized_crop(item["crop_id"], lang)
        if c:
            lines.append(f"{idx}. {c['name']} - Score: {item['score']}% ({item.get('category', '')})")
            lines.append(f"   Season: {c['season_label']} | Water: {c['water_label']} | Duration: {c['duration_days']}")
            lines.append(f"   Indicative Cost: {c['cost_note']}")
            lines.append(f"   Reference Yield: {c['yield_note']}")
            lines.append("")
    lines.append("Disclaimer: Verify crop suitability and chemical inputs with your local Agricultural Officer or KVK.")

    return Response(
        "\n".join(lines),
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename=cropvision_recommendation_{rec.id}.txt"},
    )


@crop_bp.route("/crops/bookmark/<crop_id>", methods=["POST"])
@login_required
def bookmark_crop(crop_id: str):
    user = get_current_user()
    crop = get_localized_crop(crop_id, get_active_lang())
    if not crop:
        flash("Crop not found.", "danger")
        return redirect(url_for("crop.recommend"))

    existing = SavedCrop.query.filter_by(user_id=user.id, crop_id=crop_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash(f"Removed {crop['name']} from saved crops.", "info")
    else:
        db.session.add(SavedCrop(user_id=user.id, crop_id=crop_id))
        db.session.commit()
        log_activity(user.id, "saved_crop", f"Saved Crop: {crop['name']}", {"crop_id": crop_id})
        flash(f"Saved {crop['name']} to your profile!", "success")

    return redirect(request.referrer or url_for("crop.crop_detail", crop_id=crop_id))


@crop_bp.route("/crops/<crop_id>")
@login_required
def crop_detail(crop_id: str):
    user = get_current_user()
    lang = get_active_lang()
    crop = get_localized_crop(crop_id, lang)
    if not crop:
        flash("Crop not found.", "warning")
        return redirect(url_for("crop.recommend"))

    is_saved = SavedCrop.query.filter_by(user_id=user.id, crop_id=crop_id).first() is not None
    log_activity(user.id, "crop_viewed", f"Viewed Crop Guide: {crop['name']}", {"crop_id": crop_id})
    return render_template("crop_detail.html", user=user, lang=lang, crop=crop, is_saved=is_saved)


@crop_bp.route("/beginner-guide", methods=["GET", "POST"])
@login_required
def beginner_guide():
    user = get_current_user()
    lang = get_active_lang()
    latest_farm = FarmDetail.query.filter_by(user_id=user.id).order_by(FarmDetail.updated_at.desc()).first()

    form_params = {
        "land_area": latest_farm.land_area if latest_farm and latest_farm.land_area else 2.0,
        "land_unit": latest_farm.land_unit if latest_farm else "acres",
        "soil_type": latest_farm.soil_type if latest_farm and latest_farm.soil_type else "Not sure",
        "water_availability": latest_farm.water_availability if latest_farm and latest_farm.water_availability else "Medium",
        "budget": 30000,
        "goal_style": "balanced",
        "market_access": "near_town",
    }

    if request.method == "POST":
        action = request.form.get("action")
        form_params = {
            "land_area": request.form.get("land_area") or 2.0,
            "land_unit": request.form.get("land_unit") or "acres",
            "soil_type": request.form.get("soil_type") or "Not sure",
            "water_availability": request.form.get("water_availability") or "Medium",
            "budget": request.form.get("budget") or 30000,
            "goal_style": request.form.get("goal_style") or "balanced",
            "market_access": request.form.get("market_access") or "near_town",
        }
        plan = build_beginner_profit_plan(form_params, lang=lang)

        if action == "add_milestones":
            for ms in plan["milestones"]:
                db.session.add(
                    Reminder(
                        user_id=user.id,
                        title=ms["title"],
                        description=f"Beginner Guide Plan: {plan['strategy_title']}",
                        reminder_date=ms["date"],
                        status="pending",
                    )
                )
            db.session.commit()
            log_activity(user.id, "farm_activity", f"Added 5 Beginner Guide Milestones ({plan['primary_crop']['name']})", {})
            flash("All 5 starter farming milestones added to your Reminders & Dashboard!", "success")
    else:
        plan = build_beginner_profit_plan(form_params, lang=lang)

    return render_template("beginner_guide.html", user=user, lang=lang, plan=plan, params=form_params)


@crop_bp.route("/api/recommend", methods=["POST"])
@login_required
def api_recommend():
    user = get_current_user()
    lang = get_active_lang()
    data = request.get_json(silent=True) or {}
    mode = data.get("mode", "simple")
    if mode == "advanced":
        ranked, explanation = recommend_crops_advanced(data, lang=lang)
    else:
        ranked, explanation = recommend_crops_simple(data, lang=lang)
    return jsonify({"mode": mode, "explanation": explanation, "recommendations": ranked})


@crop_bp.route("/api/crops/<crop_id>", methods=["GET"])
@login_required
def api_crop_detail(crop_id: str):
    crop = get_localized_crop(crop_id, get_active_lang())
    if not crop:
        return jsonify({"error": "Crop not found"}), 404
    return jsonify({"crop": crop})
