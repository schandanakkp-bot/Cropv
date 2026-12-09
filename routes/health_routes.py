"""Crop Health Assistant Routes (secure private uploads & demonstration visual inspection)."""

from __future__ import annotations

import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, send_file
from werkzeug.utils import secure_filename

from database import db
from database.models import CropHealthRecord
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity, allowed_file
from services.crop_engine import get_all_localized_crops
from services.health_service import inspect_leaf_image_demo

health_bp = Blueprint("health", __name__)


@health_bp.route("/crop-health", methods=["GET", "POST"])
@login_required
def crop_health():
    user = get_current_user()
    lang = get_active_lang()

    if request.method == "POST":
        file = request.files.get("leaf_image")
        crop_name = (request.form.get("crop_name") or "").strip()
        symptoms_notes = (request.form.get("symptoms_notes") or "").strip()

        if not file or not file.filename:
            flash("Please select a crop or leaf photograph to upload.", "danger")
            return redirect(url_for("health.crop_health"))

        if not allowed_file(file.filename, current_app.config["ALLOWED_IMAGE_EXTENSIONS"]):
            flash("Invalid image format. Allowed types: PNG, JPG, JPEG, WEBP.", "danger")
            return redirect(url_for("health.crop_health"))

        orig_name = secure_filename(file.filename)
        unique_name = f"user_{user.id}_{uuid.uuid4().hex[:10]}_{orig_name}"
        save_path = os.path.join(current_app.config["HEALTH_UPLOAD_FOLDER"], unique_name)
        file.save(save_path)

        try:
            result = inspect_leaf_image_demo(save_path, crop_name=crop_name, symptoms_notes=symptoms_notes, lang=lang)
        except Exception:
            if os.path.exists(save_path):
                os.remove(save_path)
            flash("Could not read the uploaded image file. Please upload a valid photo.", "danger")
            return redirect(url_for("health.crop_health"))

        record = CropHealthRecord(
            user_id=user.id,
            image_path=save_path,
            original_filename=orig_name,
            crop_name=crop_name or "Unspecified",
            symptoms_notes=symptoms_notes,
            analysis_result=result,
        )
        db.session.add(record)
        db.session.commit()

        log_activity(
            user.id,
            "crop_health",
            f"Submitted Crop Health Photo ({record.crop_name})",
            {"record_id": record.id, "summary": result.get("summary")},
        )
        flash("Photo uploaded and visual demonstration check completed.", "success")
        return redirect(url_for("health.crop_health"))

    records = CropHealthRecord.query.filter_by(user_id=user.id).order_by(CropHealthRecord.submitted_at.desc()).all()
    crops = get_all_localized_crops(lang)
    return render_template("crop_health.html", user=user, lang=lang, records=records, crops=crops)


@health_bp.route("/uploads/health/<int:record_id>")
@login_required
def serve_health_image(record_id: int):
    user = get_current_user()
    record = CropHealthRecord.query.filter_by(id=record_id, user_id=user.id).first_or_404()
    if not os.path.exists(record.image_path):
        return "File not found", 404
    return send_file(record.image_path)


@health_bp.route("/api/crop-health", methods=["GET"])
@login_required
def api_crop_health():
    user = get_current_user()
    records = CropHealthRecord.query.filter_by(user_id=user.id).order_by(CropHealthRecord.submitted_at.desc()).all()
    return jsonify(
        {
            "records": [
                {
                    "id": r.id,
                    "crop_name": r.crop_name,
                    "symptoms_notes": r.symptoms_notes,
                    "analysis_result": r.analysis_result,
                    "submitted_at": r.submitted_at.isoformat(),
                }
                for r in records
            ]
        }
    )
