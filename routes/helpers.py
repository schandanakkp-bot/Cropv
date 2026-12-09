"""Shared route helpers: authentication decorator, language resolution, activity logging, file validation."""

from __future__ import annotations

from functools import wraps
from flask import session, redirect, url_for, flash, request, jsonify
from database import db
from database.models import User, ActivityLog
from services.i18n import get_lang


def get_current_user() -> User | None:
    uid = session.get("user_id")
    if not uid:
        return None
    return db.session.get(User, uid)


def get_active_lang() -> str:
    user = get_current_user()
    if user and user.preferred_language:
        return get_lang(user.preferred_language)
    return get_lang(session.get("lang", "en"))


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapper


def log_activity(user_id: int, activity_type: str, title: str, details: dict | None = None) -> None:
    entry = ActivityLog(
        user_id=user_id,
        activity_type=activity_type,
        title=title,
        details=details or {},
    )
    db.session.add(entry)
    db.session.commit()


def allowed_file(filename: str, allowed_exts: set[str]) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_exts
