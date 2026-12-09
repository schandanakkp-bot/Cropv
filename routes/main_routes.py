"""Main routes: Home, Dashboard, About Us, Contact & Support, Profile API."""

from __future__ import annotations

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from database import db
from database.models import (
    FarmDetail,
    Recommendation,
    SavedCrop,
    Expense,
    FarmActivity,
    Reminder,
    ContactMessage,
    ActivityLog,
)
from routes.helpers import login_required, get_current_user, get_active_lang, log_activity
from services.crop_engine import get_localized_crop
from services.weather_service import get_weather_for_location

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if get_current_user():
        return redirect(url_for("main.home"))
    return redirect(url_for("auth.login"))


@main_bp.route("/home")
@login_required
def home():
    user = get_current_user()
    lang = get_active_lang()
    slideshow = [
        {
            "file": "images/agri_tractor_prep.jpg",
            "title": {"en": "Modern 2026–27 Precision Land Preparation", "kn": "2026–27 ಆಧುನಿಕ ಭೂಮಿ ಸಿದ್ಧತೆ", "hi": "2026–27 आधुनिक भूमि तैयारी"}[lang],
            "caption": {"en": "Start right with soil testing, organic enrichment, and timely seedbed prep.", "kn": "ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮತ್ತು ಸಾವಯವ ಗೊಬ್ಬರದೊಂದಿಗೆ ಸರಿಯಾದ ಆರಂಭ.", "hi": "मिट्टी जांच और जैविक खाद से सही शुरुआत करें।"}[lang],
        },
        {
            "file": "images/polyhouse_crops.jpg",
            "title": {"en": "High-Profit Drip & Protected Horticulture", "kn": "ಹನಿ ನೀರಾವರಿ ಅಧಿಕ ಲಾಭದ ತೋಟಗಾರಿಕೆ", "hi": "ड्रिप सिंचाई और उच्च मुनाफा बागवानी"}[lang],
            "caption": {"en": "Save water and boost yields with mulching and drip-guided nutrition.", "kn": "ಮಲ್ಚಿಂಗ್ ಮತ್ತು ಹನಿ ನೀರಾವರಿಯಿಂದ ಹೆಚ್ಚು ಇಳುವರಿ ಪಡೆಯಿರಿ.", "hi": "मल्चिंग और ड्रिप सिंचाई से पानी बचाएं और उपज बढ़ाएं।"}[lang],
        },
        {
            "file": "images/millet_harvest.jpg",
            "title": {"en": "Resilient Golden Millet & Grain Harvests", "kn": "ಸಮೃದ್ಧ ಸಿರಿಧಾನ್ಯ ಮತ್ತು ಧಾನ್ಯ ಕೊಯ್ಲು", "hi": "समृद्ध श्रीअन्न और अनाज की कटाई"}[lang],
            "caption": {"en": "Climate-smart dryland millets built for Indian monsoons.", "kn": "ಭಾರತೀಯ ಹವಾಮಾನಕ್ಕೆ ತಕ್ಕ ಬರ ಸಹಿಷ್ಣು ಸಿರಿಧಾನ್ಯಗಳು.", "hi": "भारतीय मानसून के अनुकूल जलवायु-स्मार्ट फसलें।"}[lang],
        },
        {
            "file": "images/market_produce.jpg",
            "title": {"en": "Graded Produce Ready for Peak Mandi Value", "kn": "ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗೆ ಸಿದ್ಧವಾದ ಫಸಲು", "hi": "उत्तम मंडी भाव के लिए तैयार ग्रेड की गई उपज"}[lang],
            "caption": {"en": "Clean grading and moisture control help farmers earn stronger profits.", "kn": "ಶುದ್ಧ ಗ್ರೇಡಿಂಗ್ ಮತ್ತು ತೇವಾಂಶ ನಿಯಂತ್ರಣದಿಂದ ಹೆಚ್ಚು ಲಾಭ.", "hi": "सही ग्रेडिंग और नमी नियंत्रण से किसानों को बेहतर मुनाफा मिलता है।"}[lang],
        },
    ]
    gallery = [
        {"file": "images/hero_farmer.jpg", "caption": {"en": "Indian Farmer in Green Field", "kn": "ಹಸಿರು ಹೊಲದಲ್ಲಿ ಭಾರತೀಯ ರೈತ", "hi": "हरे खेत में भारतीय किसान"}[lang]},
        {"file": "images/agri_tractor_prep.jpg", "caption": {"en": "Modern Tractor Soil Prep", "kn": "ಆಧುನಿಕ ಟ್ರ್ಯಾಕ್ಟರ್ ಉಳುಮೆ", "hi": "आधुनिक ट्रैक्टर से खेत तैयारी"}[lang]},
        {"file": "images/polyhouse_crops.jpg", "caption": {"en": "Drip & Polyhouse Farming", "kn": "ಹನಿ ನೀರಾವರಿ ತೋಟಗಾರಿಕೆ", "hi": "ड्रिप और पॉलीहाउस खेती"}[lang]},
        {"file": "images/millet_harvest.jpg", "caption": {"en": "Golden Ragi & Millet Crops", "kn": "ಬಂಗಾರದ ರಾಗಿ ಬೆಳೆ", "hi": "सुनहरी रागी व श्रीअन्न फसल"}[lang]},
        {"file": "images/market_produce.jpg", "caption": {"en": "Market-Ready Harvests", "kn": "ಮಾರುಕಟ್ಟೆಗೆ ಸಿದ್ಧ ಬೆಳೆ", "hi": "बाजार के लिए तैयार उपज"}[lang]},
        {"file": "images/green_farmland.jpg", "caption": {"en": "Fertile Green Agricultural Lands", "kn": "ಫಲವತ್ತಾದ ಹಸಿರು ಕೃಷಿ ಭೂಮಿ", "hi": "उपजाऊ हरी कृषि भूमि"}[lang]},
        {"file": "images/rice_field.jpg", "caption": {"en": "Lush Paddy Rice Fields", "kn": "ಸಮೃದ್ಧ ಭತ್ತದ ಗದ್ದೆಗಳು", "hi": "लहलहाते धान के खेत"}[lang]},
        {"file": "images/wheat_field.jpg", "caption": {"en": "Golden Ripening Wheat Fields", "kn": "ಬಂಗಾರದ ಗೋಧಿ ಹೊಲಗಳು", "hi": "सुनहरे पकते गेहूँ के खेत"}[lang]},
        {"file": "images/vegetable_farming.jpg", "caption": {"en": "Fresh Vegetable Farming", "kn": "ತಾಜಾ ತರಕಾರಿ ಕೃಷಿ", "hi": "ताजी सब्जी की खेती"}[lang]},
        {"file": "images/irrigation.jpg", "caption": {"en": "Efficient Field Irrigation", "kn": "ಸಮರ್ಥ ನೀರಾವರಿ ಪದ್ಧತಿ", "hi": "कुशल खेत सिंचाई"}[lang]},
        {"file": "images/harvesting.jpg", "caption": {"en": "Community Grain Harvesting", "kn": "ಸಾಮೂಹಿಕ ಬೆಳೆ ಕೊಯ್ಲು", "hi": "सामूहिक फसल कटाई"}[lang]},
        {"file": "images/inspecting_crops.jpg", "caption": {"en": "Inspecting Crop Health", "kn": "ಬೆಳೆ ಆರೋಗ್ಯ ಪರಿಶೀಲನೆ", "hi": "फसल स्वास्थ्य निरीक्षण"}[lang]},
    ]
    return render_template("home.html", user=user, lang=lang, slideshow=slideshow, gallery=gallery)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    lang = get_active_lang()

    farm = FarmDetail.query.filter_by(user_id=user.id).order_by(FarmDetail.updated_at.desc()).first()
    total_recs = Recommendation.query.filter_by(user_id=user.id).count()
    saved_crops = SavedCrop.query.filter_by(user_id=user.id).order_by(SavedCrop.saved_at.desc()).all()
    recent_recs = Recommendation.query.filter_by(user_id=user.id).order_by(Recommendation.created_at.desc()).limit(4).all()
    recent_expenses = Expense.query.filter_by(user_id=user.id).order_by(Expense.created_at.desc()).limit(4).all()
    total_expenses = Expense.query.filter_by(user_id=user.id).count()
    recent_activities = FarmActivity.query.filter_by(user_id=user.id).order_by(FarmActivity.created_at.desc()).limit(5).all()
    pending_reminders = Reminder.query.filter_by(user_id=user.id, status="pending").order_by(Reminder.reminder_date.asc()).all()
    recent_logs = ActivityLog.query.filter_by(user_id=user.id).order_by(ActivityLog.created_at.desc()).limit(6).all()

    # Resolve saved crop display names
    saved_crop_cards = []
    for sc in saved_crops[:6]:
        crop_data = get_localized_crop(sc.crop_id, lang)
        if crop_data:
            saved_crop_cards.append({"saved": sc, "crop": crop_data})

    # Weather summary (live Open-Meteo or dated cache or honest unavailable)
    weather = get_weather_for_location(
        user.district,
        current_app.config["WEATHER_CACHE_FILE"],
        current_app.config["WEATHER_CACHE_TTL_SECONDS"],
        lang=lang,
    )

    return render_template(
        "dashboard.html",
        user=user,
        lang=lang,
        farm=farm,
        total_recs=total_recs,
        saved_crops_count=len(saved_crops),
        saved_crop_cards=saved_crop_cards,
        recent_recs=recent_recs,
        recent_expenses=recent_expenses,
        total_expenses=total_expenses,
        recent_activities=recent_activities,
        pending_reminders=pending_reminders,
        recent_logs=recent_logs,
        weather=weather,
        get_localized_crop=get_localized_crop,
    )


@main_bp.route("/about")
@login_required
def about():
    user = get_current_user()
    lang = get_active_lang()
    return render_template("about.html", user=user, lang=lang)


@main_bp.route("/contact", methods=["GET", "POST"])
@login_required
def contact():
    user = get_current_user()
    lang = get_active_lang()

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        contact_info = (request.form.get("contact") or "").strip()
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()
        msg_type = request.form.get("message_type") or "contact"

        if not name or not contact_info or not subject or not message:
            flash("Please complete all required fields before submitting.", "danger")
        else:
            msg = ContactMessage(
                user_id=user.id,
                name=name,
                contact=contact_info,
                subject=subject,
                message=message,
                message_type=msg_type,
            )
            db.session.add(msg)
            db.session.commit()
            log_activity(user.id, "support", f"Submitted {msg_type}: {subject}", {"message_id": msg.id})
            flash(
                {
                    "en": "Your message has been saved successfully. Thank you for contacting CropVision Support!",
                    "kn": "ನಿಮ್ಮ ಸಂದೇಶವನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಉಳಿಸಲಾಗಿದೆ. CropVision ಬೆಂಬಲವನ್ನು ಸಂಪರ್ಕಿಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು!",
                    "hi": "आपका संदेश सफलतापूर्वक सहेजा गया। CropVision सहायता से संपर्क करने के लिए धन्यवाद!",
                }[lang],
                "success",
            )
            return redirect(url_for("main.contact"))

    my_messages = ContactMessage.query.filter_by(user_id=user.id).order_by(ContactMessage.submitted_at.desc()).limit(5).all()
    return render_template("contact.html", user=user, lang=lang, my_messages=my_messages)


@main_bp.route("/api/profile", methods=["GET", "PUT"])
@login_required
def api_profile():
    user = get_current_user()
    if request.method == "PUT":
        data = request.get_json(silent=True) or {}
        if data.get("district"):
            user.district = data["district"].strip()
        if data.get("village"):
            user.village = data["village"].strip()
        if data.get("full_name"):
            user.full_name = data["full_name"].strip()
        db.session.commit()
    return jsonify({"user": user.to_dict()})


@main_bp.route("/api/dashboard", methods=["GET"])
@login_required
def api_dashboard():
    user = get_current_user()
    return jsonify(
        {
            "user": user.to_dict(),
            "stats": {
                "total_recommendations": Recommendation.query.filter_by(user_id=user.id).count(),
                "saved_crops": SavedCrop.query.filter_by(user_id=user.id).count(),
                "expenses": Expense.query.filter_by(user_id=user.id).count(),
                "pending_reminders": Reminder.query.filter_by(user_id=user.id, status="pending").count(),
            },
        }
    )
