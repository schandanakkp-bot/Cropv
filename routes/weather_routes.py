"""Weather Information Routes."""

from __future__ import annotations

from flask import Blueprint, render_template, request, jsonify, current_app
from routes.helpers import login_required, get_current_user, get_active_lang
from services.weather_service import get_weather_for_location, KNOWN_DISTRICT_COORDS

weather_bp = Blueprint("weather", __name__)


@weather_bp.route("/weather")
@login_required
def weather_page():
    user = get_current_user()
    lang = get_active_lang()
    selected_location = (request.args.get("location") or user.district).strip()

    weather_data = get_weather_for_location(
        selected_location,
        current_app.config["WEATHER_CACHE_FILE"],
        current_app.config["WEATHER_CACHE_TTL_SECONDS"],
        lang=lang,
    )
    suggested_locations = sorted({user.district.title(), *(v[2].split(",")[0] for v in KNOWN_DISTRICT_COORDS.values())})

    return render_template(
        "weather.html",
        user=user,
        lang=lang,
        selected_location=selected_location,
        weather=weather_data,
        suggested_locations=suggested_locations,
    )


@weather_bp.route("/api/weather")
@login_required
def api_weather():
    user = get_current_user()
    lang = get_active_lang()
    location = (request.args.get("location") or user.district).strip()
    data = get_weather_for_location(
        location,
        current_app.config["WEATHER_CACHE_FILE"],
        current_app.config["WEATHER_CACHE_TTL_SECONDS"],
        lang=lang,
    )
    return jsonify(data)
