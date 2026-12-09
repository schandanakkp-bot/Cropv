"""Authentication routes: Login, Registration, Forgot Password (Demo), Logout.

Language selection appears ONLY on these authentication pages.
"""

from __future__ import annotations

import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from database import db
from database.models import User
from services.i18n import get_lang, SUPPORTED_LANGUAGES

auth_bp = Blueprint("auth", __name__)


def _resolve_auth_lang() -> tuple[str, bool]:
    """Return (lang_code, explicitly_selected_by_user)."""
    q_lang = request.args.get("lang")
    if q_lang in SUPPORTED_LANGUAGES:
        session["auth_lang"] = q_lang
        session["auth_lang_explicit"] = True
        return q_lang, True
    if session.get("auth_lang") in SUPPORTED_LANGUAGES:
        return session["auth_lang"], bool(session.get("auth_lang_explicit", False))
    return "en", False


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("main.home"))

    lang, explicit = _resolve_auth_lang()

    if request.method == "POST":
        identifier = (request.form.get("identifier") or "").strip()
        password = request.form.get("password") or ""
        remember = bool(request.form.get("remember_me"))
        chosen_lang = request.form.get("selected_lang")
        lang_changed = request.form.get("lang_explicit") == "1"

        if not identifier or not password:
            flash(
                {
                    "en": "Please enter your email or mobile number and password.",
                    "kn": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಇಮೇಲ್ ಅಥವಾ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಮತ್ತು ಪಾಸ್‌ವರ್ಡ್ ನಮೂದಿಸಿ.",
                    "hi": "कृपया अपना ईमेल या मोबाइल नंबर और पासवर्ड दर्ज करें।",
                }[lang],
                "danger",
            )
            return render_template("auth/login.html", lang=lang, lang_explicit=explicit)

        user = User.query.filter(
            (User.mobile == identifier) | (User.email == identifier.lower())
        ).first()

        if not user or not user.check_password(password):
            flash(
                {
                    "en": "Invalid credentials. Please check your mobile/email and password.",
                    "kn": "ತಪ್ಪಾದ ವಿವರಗಳು. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಮೊಬೈಲ್/ಇಮೇಲ್ ಮತ್ತು ಪಾಸ್‌ವರ್ಡ್ ಪರಿಶೀಲಿಸಿ.",
                    "hi": "गलत विवरण। कृपया अपना मोबाइल/ईमेल और पासवर्ड जांचें।",
                }[lang],
                "danger",
            )
            return render_template("auth/login.html", lang=lang, lang_explicit=explicit)

        # If user explicitly picked a language on the login page, save it to their DB profile.
        # Otherwise automatically apply their saved DB language!
        if lang_changed and chosen_lang in SUPPORTED_LANGUAGES:
            user.preferred_language = chosen_lang
            db.session.commit()
        applied_lang = get_lang(user.preferred_language)

        session.clear()
        session["user_id"] = user.id
        session["lang"] = applied_lang
        session.permanent = remember

        flash(
            {
                "en": f"Welcome back, {user.full_name}!",
                "kn": f"ಮತ್ತೆ ಸ್ವಾಗತ, {user.full_name}!",
                "hi": f"वापसी पर स्वागत है, {user.full_name}!",
            }[applied_lang],
            "success",
        )
        return redirect(url_for("main.home"))

    return render_template("auth/login.html", lang=lang, lang_explicit=explicit)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("main.home"))

    lang, explicit = _resolve_auth_lang()

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        mobile = (request.form.get("mobile") or "").strip()
        email = (request.form.get("email") or "").strip().lower() or None
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        district = (request.form.get("district") or "").strip()
        village = (request.form.get("village") or "").strip()
        pref_lang = get_lang(request.form.get("preferred_language") or lang)

        errors = []
        if len(full_name) < 2:
            errors.append("Full name must be at least 2 characters.")
        if not re.fullmatch(r"\d{10}", mobile):
            errors.append("Mobile number must be exactly 10 digits.")
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            errors.append("Please enter a valid email address.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm_password:
            errors.append("Password and Confirm Password do not match.")
        if not district or not village:
            errors.append("District and Village are required.")

        if User.query.filter_by(mobile=mobile).first():
            errors.append("An account with this mobile number already exists.")
        if email and User.query.filter_by(email=email).first():
            errors.append("An account with this email address already exists.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register.html", lang=pref_lang, form_data=request.form)

        user = User(
            full_name=full_name,
            mobile=mobile,
            email=email,
            district=district,
            village=village,
            preferred_language=pref_lang,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        session.clear()
        session["user_id"] = user.id
        session["lang"] = pref_lang
        flash(
            {
                "en": "Account registered successfully! Welcome to CropVision.",
                "kn": "ಖಾತೆ ಯಶಸ್ವಿಯಾಗಿ ನೋಂದಾಯಿಸಲಾಗಿದೆ! CropVision ಗೆ ಸ್ವಾಗತ.",
                "hi": "खाता सफलतापूर्वक पंजीकृत हो गया! CropVision में आपका स्वागत है।",
            }[pref_lang],
            "success",
        )
        return redirect(url_for("main.home"))

    return render_template("auth/register.html", lang=lang, form_data={})


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    lang, _ = _resolve_auth_lang()
    if request.method == "POST":
        identifier = (request.form.get("identifier") or "").strip()
        district = (request.form.get("district") or "").strip().lower()
        new_password = request.form.get("new_password") or ""
        confirm_password = request.form.get("confirm_password") or ""

        if not identifier or not district or len(new_password) < 6 or new_password != confirm_password:
            flash("Please provide valid account details and matching passwords (min 6 chars).", "danger")
            return render_template("auth/forgot_password.html", lang=lang)

        user = User.query.filter(
            (User.mobile == identifier) | (User.email == identifier.lower())
        ).first()

        if not user or user.district.strip().lower() != district:
            flash("No matching account found for that mobile/email and district.", "danger")
            return render_template("auth/forgot_password.html", lang=lang)

        user.set_password(new_password)
        db.session.commit()
        flash("Password updated successfully. Please login with your new password.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", lang=lang)


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("auth.login"))


# REST API endpoints for auth verification
@auth_bp.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    mobile = (data.get("mobile") or "").strip()
    full_name = (data.get("full_name") or "").strip()
    password = data.get("password") or ""
    district = (data.get("district") or "").strip()
    village = (data.get("village") or "").strip()
    email = (data.get("email") or "").strip().lower() or None
    pref_lang = get_lang(data.get("preferred_language") or "en")

    if not re.fullmatch(r"\d{10}", mobile) or len(full_name) < 2 or len(password) < 6 or not district or not village:
        return jsonify({"error": "Invalid registration fields"}), 400
    if User.query.filter_by(mobile=mobile).first():
        return jsonify({"error": "Mobile already registered"}), 409

    user = User(
        full_name=full_name,
        mobile=mobile,
        email=email,
        district=district,
        village=village,
        preferred_language=pref_lang,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Registered", "user": user.to_dict()}), 201


@auth_bp.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    identifier = (data.get("identifier") or "").strip()
    password = data.get("password") or ""
    user = User.query.filter((User.mobile == identifier) | (User.email == identifier.lower())).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401
    session["user_id"] = user.id
    session["lang"] = get_lang(user.preferred_language)
    return jsonify({"message": "Logged in", "user": user.to_dict()})
