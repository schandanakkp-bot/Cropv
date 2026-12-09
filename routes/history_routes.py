"""Farm Activity Diary, Reminders & Unified My Farm History Routes."""

from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import db
from database.models import (
    FarmActivity,
    Reminder,
    Recommendation,
    SavedCrop,
    SoilReport,
    CropHealthRecord,
    Expense,
    ContactMessage,
    ActivityLog,
)
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity
from services.crop_engine import get_all_localized_crops, get_localized_crop

history_bp = Blueprint("history", __name__)


@history_bp.route("/diary", methods=["GET", "POST"])
@login_required
def diary():
    user = get_current_user()
    lang = get_active_lang()

    if request.method == "POST":
        form_kind = request.form.get("form_kind")
        if form_kind == "activity":
            crop = (request.form.get("crop") or "").strip()
            act_type = (request.form.get("activity_type") or "").strip()
            act_date = (request.form.get("activity_date") or "").strip()
            notes = (request.form.get("notes") or "").strip()
            if not crop or not act_type or not act_date:
                flash("Please enter crop, activity type, and date.", "danger")
            else:
                act = FarmActivity(
                    user_id=user.id,
                    crop=crop,
                    activity_type=act_type,
                    activity_date=act_date,
                    notes=notes,
                )
                db.session.add(act)
                db.session.commit()
                log_activity(user.id, "farm_activity", f"{act_type} on {crop}", {"date": act_date})
                flash("Farm diary activity saved!", "success")
                return redirect(url_for("history.diary"))

        elif form_kind == "reminder":
            title = (request.form.get("title") or "").strip()
            desc = (request.form.get("description") or "").strip()
            rem_date = (request.form.get("reminder_date") or "").strip()
            if not title or not rem_date:
                flash("Please enter reminder title and date.", "danger")
            else:
                rem = Reminder(
                    user_id=user.id,
                    title=title,
                    description=desc,
                    reminder_date=rem_date,
                    status="pending",
                )
                db.session.add(rem)
                db.session.commit()
                flash("Reminder added to your dashboard!", "success")
                return redirect(url_for("history.diary"))

    activities = FarmActivity.query.filter_by(user_id=user.id).order_by(FarmActivity.activity_date.desc()).all()
    reminders = Reminder.query.filter_by(user_id=user.id).order_by(Reminder.reminder_date.asc()).all()
    crops = get_all_localized_crops(lang)
    return render_template("diary.html", user=user, lang=lang, activities=activities, reminders=reminders, crops=crops)


@history_bp.route("/reminders/toggle/<int:rem_id>", methods=["POST"])
@login_required
def toggle_reminder(rem_id: int):
    user = get_current_user()
    rem = Reminder.query.filter_by(id=rem_id, user_id=user.id).first_or_404()
    rem.status = "completed" if rem.status == "pending" else "pending"
    db.session.commit()
    return redirect(request.referrer or url_for("history.diary"))


@history_bp.route("/reminders/delete/<int:rem_id>", methods=["POST"])
@login_required
def delete_reminder(rem_id: int):
    user = get_current_user()
    rem = Reminder.query.filter_by(id=rem_id, user_id=user.id).first_or_404()
    db.session.delete(rem)
    db.session.commit()
    flash("Reminder removed.", "info")
    return redirect(request.referrer or url_for("history.diary"))


@history_bp.route("/history")
@login_required
def my_history():
    """Unified private history page covering all 9 farmer activity categories."""
    user = get_current_user()
    lang = get_active_lang()
    filter_type = (request.args.get("type") or "").strip()
    search_q = (request.args.get("q") or "").strip().lower()
    date_filter = (request.args.get("date") or "").strip()

    items = []

    # 1. Recommendations
    for r in Recommendation.query.filter_by(user_id=user.id).all():
        top = r.recommended_crops[0]["crop_id"] if r.recommended_crops else ""
        top_crop = get_localized_crop(top, lang)
        top_name = top_crop["name"] if top_crop else top
        items.append(
            {
                "dt": r.created_at,
                "date_str": r.created_at.strftime("%Y-%m-%d %H:%M"),
                "type": "recommendation",
                "type_label": "Crop Recommendation",
                "summary": f"{r.mode.title()} Mode → Top: {top_name} ({len(r.recommended_crops)} crops)",
                "link": url_for("crop.recommendation_results", rec_id=r.id),
            }
        )

    # 2. Saved Crops
    for s in SavedCrop.query.filter_by(user_id=user.id).all():
        c = get_localized_crop(s.crop_id, lang)
        items.append(
            {
                "dt": s.saved_at,
                "date_str": s.saved_at.strftime("%Y-%m-%d %H:%M"),
                "type": "saved_crop",
                "type_label": "Saved Crop",
                "summary": f"{c['name'] if c else s.crop_id}" + (f" — {s.notes}" if s.notes else ""),
                "link": url_for("crop.crop_detail", crop_id=s.crop_id),
            }
        )

    # 3. Soil Reports
    for sr in SoilReport.query.filter_by(user_id=user.id).all():
        items.append(
            {
                "dt": sr.uploaded_at,
                "date_str": sr.uploaded_at.strftime("%Y-%m-%d %H:%M"),
                "type": "soil_report",
                "type_label": "Soil Report",
                "summary": f"{sr.original_filename} ({sr.source_type}) — Confirmed: {sr.confirmed_values or 'Pending'}",
                "link": url_for("soil.soil_report"),
            }
        )

    # 4. Crop Health Submissions
    for ch in CropHealthRecord.query.filter_by(user_id=user.id).all():
        items.append(
            {
                "dt": ch.submitted_at,
                "date_str": ch.submitted_at.strftime("%Y-%m-%d %H:%M"),
                "type": "crop_health",
                "type_label": "Crop Health",
                "summary": f"{ch.crop_name}: {(ch.analysis_result or {}).get('summary', '')}",
                "link": url_for("health.crop_health"),
            }
        )

    # 5. Expense Records
    for ex in Expense.query.filter_by(user_id=user.id).all():
        items.append(
            {
                "dt": ex.created_at,
                "date_str": ex.created_at.strftime("%Y-%m-%d %H:%M"),
                "type": "expense",
                "type_label": "Expense Record",
                "summary": f"{ex.crop} ({ex.land_area} {ex.land_unit}) — ₹{ex.total_cost:,.0f}",
                "link": url_for("finance.expenses"),
            }
        )

    # 6. Farming Activities
    for fa in FarmActivity.query.filter_by(user_id=user.id).all():
        items.append(
            {
                "dt": fa.created_at,
                "date_str": f"{fa.activity_date}",
                "type": "farm_activity",
                "type_label": "Farm Diary",
                "summary": f"{fa.activity_type} — {fa.crop}" + (f": {fa.notes}" if fa.notes else ""),
                "link": url_for("history.diary"),
            }
        )

    # 7. Support / Contact Messages
    for cm in ContactMessage.query.filter_by(user_id=user.id).all():
        items.append(
            {
                "dt": cm.submitted_at,
                "date_str": cm.submitted_at.strftime("%Y-%m-%d %H:%M"),
                "type": "support",
                "type_label": "Support Request",
                "summary": f"[{cm.message_type}] {cm.subject}",
                "link": url_for("main.contact"),
            }
        )

    # 8 & 9. Crop Views & Market Searches from ActivityLog
    for lg in ActivityLog.query.filter(
        ActivityLog.user_id == user.id,
        ActivityLog.activity_type.in_(["crop_viewed", "market_search"]),
    ).all():
        items.append(
            {
                "dt": lg.created_at,
                "date_str": lg.created_at.strftime("%Y-%m-%d %H:%M"),
                "type": lg.activity_type,
                "type_label": "Crop Viewed" if lg.activity_type == "crop_viewed" else "Market Search",
                "summary": lg.title,
                "link": url_for("finance.market")
                if lg.activity_type == "market_search"
                else url_for("crop.crop_detail", crop_id=(lg.details or {}).get("crop_id", "ragi")),
            }
        )

    # Apply filters
    filtered = []
    for item in items:
        if filter_type and item["type"] != filter_type:
            continue
        if date_filter and not item["date_str"].startswith(date_filter):
            continue
        if search_q and search_q not in item["summary"].lower() and search_q not in item["type_label"].lower():
            continue
        filtered.append(item)

    filtered.sort(key=lambda x: x["dt"], reverse=True)

    return render_template(
        "history.html",
        user=user,
        lang=lang,
        items=filtered,
        filter_type=filter_type,
        search_q=search_q,
        date_filter=date_filter,
    )


@history_bp.route("/api/history")
@login_required
def api_history():
    user = get_current_user()
    logs = ActivityLog.query.filter_by(user_id=user.id).order_by(ActivityLog.created_at.desc()).limit(50).all()
    return jsonify(
        {
            "history": [
                {
                    "id": l.id,
                    "type": l.activity_type,
                    "title": l.title,
                    "details": l.details,
                    "created_at": l.created_at.isoformat(),
                }
                for l in logs
            ]
        }
    )
