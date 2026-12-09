"""Soil Report Assistant Routes."""

from __future__ import annotations

import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_file
from werkzeug.utils import secure_filename

from database import db
from database.models import SoilReport, FarmDetail
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity, allowed_file
from services.soil_service import extract_soil_values_from_file

soil_bp = Blueprint("soil", __name__)


def _opt_float(val):
    try:
        return float(val) if val not in (None, "") else None
    except (ValueError, TypeError):
        return None


@soil_bp.route("/soil-report", methods=["GET", "POST"])
@login_required
def soil_report():
    user = get_current_user()
    lang = get_active_lang()
    preview_report = None
    ocr_note = ""

    if request.method == "POST":
        action = request.form.get("action")

        if action == "upload":
            file = request.files.get("soil_file")
            if not file or not file.filename:
                flash("Please choose a soil report file to upload.", "danger")
                return redirect(url_for("soil.soil_report"))
            if not allowed_file(file.filename, current_app.config["ALLOWED_SOIL_EXTENSIONS"]):
                flash("Invalid file type. Allowed: PDF, TXT, PNG, JPG, JPEG.", "danger")
                return redirect(url_for("soil.soil_report"))

            orig_name = secure_filename(file.filename)
            unique_name = f"soil_{user.id}_{uuid.uuid4().hex[:10]}_{orig_name}"
            save_path = os.path.join(current_app.config["SOIL_UPLOAD_FOLDER"], unique_name)
            file.save(save_path)

            extraction = extract_soil_values_from_file(save_path)
            report = SoilReport(
                user_id=user.id,
                file_path=save_path,
                original_filename=orig_name,
                extracted_values=extraction["extracted_values"],
                confirmed_values={},
                source_type="extracted" if extraction["has_extracted"] else "manual",
            )
            db.session.add(report)
            db.session.commit()

            preview_report = report
            ocr_note = extraction["ocr_note"]
            log_activity(user.id, "soil_report", f"Uploaded Soil Report: {orig_name}", {"report_id": report.id})
            flash("Soil report uploaded. Please review and confirm the values below before saving.", "info")

        elif action == "confirm":
            report_id = request.form.get("report_id")
            confirmed = {
                "soil_ph": _opt_float(request.form.get("soil_ph")),
                "nitrogen": _opt_float(request.form.get("nitrogen")),
                "phosphorus": _opt_float(request.form.get("phosphorus")),
                "potassium": _opt_float(request.form.get("potassium")),
            }
            # Keep track of whether values were manually entered or extracted
            source_type = request.form.get("source_type") or "manual"

            if report_id:
                report = SoilReport.query.filter_by(id=int(report_id), user_id=user.id).first_or_404()
                report.confirmed_values = {k: v for k, v in confirmed.items() if v is not None}
                report.source_type = source_type
            else:
                report = SoilReport(
                    user_id=user.id,
                    file_path=None,
                    original_filename="Manual Entry",
                    extracted_values={},
                    confirmed_values={k: v for k, v in confirmed.items() if v is not None},
                    source_type="manual",
                )
                db.session.add(report)

            # Sync confirmed non-null values to latest FarmDetail
            farm = FarmDetail.query.filter_by(user_id=user.id).order_by(FarmDetail.updated_at.desc()).first()
            if not farm:
                farm = FarmDetail(user_id=user.id, district=user.district, village=user.village)
                db.session.add(farm)
            if confirmed["soil_ph"] is not None:
                farm.soil_ph = confirmed["soil_ph"]
            if confirmed["nitrogen"] is not None:
                farm.nitrogen = confirmed["nitrogen"]
            if confirmed["phosphorus"] is not None:
                farm.phosphorus = confirmed["phosphorus"]
            if confirmed["potassium"] is not None:
                farm.potassium = confirmed["potassium"]

            db.session.commit()
            log_activity(user.id, "soil_report", "Confirmed Soil Test Values", confirmed)
            flash("Soil values confirmed and ready for Smart Crop Recommendation!", "success")
            return redirect(url_for("soil.soil_report"))

    reports = SoilReport.query.filter_by(user_id=user.id).order_by(SoilReport.uploaded_at.desc()).all()
    if not preview_report and reports:
        preview_report = reports[0]
    return render_template(
        "soil_report.html",
        user=user,
        lang=lang,
        reports=reports,
        preview_report=preview_report,
        ocr_note=ocr_note,
    )


@soil_bp.route("/uploads/soil/<int:report_id>")
@login_required
def serve_soil_file(report_id: int):
    user = get_current_user()
    report = SoilReport.query.filter_by(id=report_id, user_id=user.id).first_or_404()
    if not report.file_path or not os.path.exists(report.file_path):
        return "File not found", 404
    return send_file(report.file_path)
