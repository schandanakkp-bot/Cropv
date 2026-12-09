"""Weather Service using Open-Meteo API with honest dated cache & offline handling.

Never invents weather forecasts. Uses Open-Meteo live data when reachable,
and falls back only to dated cached observations if previously stored.
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
import requests

from services.i18n import get_lang

# Common Indian district coordinates to assist Open-Meteo forecast lookup
KNOWN_DISTRICT_COORDS = {
    "mandya": (12.5218, 76.8951, "Mandya, Karnataka"),
    "mysuru": (12.2958, 76.6394, "Mysuru, Karnataka"),
    "mysore": (12.2958, 76.6394, "Mysuru, Karnataka"),
    "bengaluru": (12.9716, 77.5946, "Bengaluru, Karnataka"),
    "hassan": (13.0033, 76.1004, "Hassan, Karnataka"),
    "tumakuru": (13.3379, 77.1173, "Tumakuru, Karnataka"),
    "belagavi": (15.8497, 74.4977, "Belagavi, Karnataka"),
    "dharwad": (15.4589, 75.0078, "Dharwad, Karnataka"),
    "raichur": (16.2120, 77.3439, "Raichur, Karnataka"),
    "shivamogga": (13.9299, 75.5681, "Shivamogga, Karnataka"),
    "pune": (18.5204, 73.8567, "Pune, Maharashtra"),
    "nashik": (19.9975, 73.7898, "Nashik, Maharashtra"),
    "ludhiana": (30.9010, 75.8573, "Ludhiana, Punjab"),
    "lucknow": (26.8467, 80.9462, "Lucknow, Uttar Pradesh"),
    "indore": (22.7196, 75.8577, "Indore, Madhya Pradesh"),
    "coimbatore": (11.0168, 76.9558, "Coimbatore, Tamil Nadu"),
    "guntur": (16.3067, 80.4365, "Guntur, Andhra Pradesh"),
    "patna": (25.5941, 85.1376, "Patna, Bihar"),
}


def _load_cache(cache_file: str) -> dict:
    if not os.path.exists(cache_file):
        return {}
    try:
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_cache(cache_file: str, data: dict) -> None:
    try:
        os.makedirs(os.path.dirname(cache_file), exist_ok=True)
        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def _resolve_coordinates(location_name: str) -> tuple[float, float, str] | None:
    key = location_name.strip().lower()
    if key in KNOWN_DISTRICT_COORDS:
        return KNOWN_DISTRICT_COORDS[key]

    try:
        resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location_name, "count": 1, "language": "en", "format": "json"},
            timeout=6,
        )
        resp.raise_for_status()
        payload = resp.json()
        results = payload.get("results") or []
        if results:
            r = results[0]
            label = f"{r.get('name')}, {r.get('admin1', r.get('country', ''))}".strip(", ")
            return float(r["latitude"]), float(r["longitude"]), label
    except Exception:
        return None
    return None


def _build_advisories(current: dict, daily: list[dict], lang: str) -> list[dict]:
    lang = get_lang(lang)
    advisories = []
    temp = current.get("temperature")
    wind = current.get("wind_speed")
    max_rain = max((d.get("rain_mm") or 0) for d in daily[:3]) if daily else 0
    max_temp = max((d.get("temp_max") or 0) for d in daily[:3]) if daily else (temp or 0)

    if max_rain >= 30:
        advisories.append(
            {
                "level": "danger",
                "text": {
                    "en": f"Heavy rainfall forecast ({max_rain:.1f} mm/day). Clear field drainage channels, postpone fertiliser spraying, and check official IMD advisories.",
                    "kn": f"ಭಾರೀ ಮಳೆ ಮುನ್ಸೂಚನೆ ({max_rain:.1f} mm/ದಿನ). ಹೊಲದ ನೀರು ಬಸಿಯುವ ಕಾಲುವೆಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ ಮತ್ತು ಗೊಬ್ಬರ/ಔಷಧ ಸಿಂಪಡಣೆ ಮುಂದೂಡಿ.",
                    "hi": f"भारी वर्षा का पूर्वानुमान ({max_rain:.1f} mm/दिन)। खेत की जल निकासी नालियाँ साफ करें, छिड़काव टालें और IMD सलाह देखें।",
                }[lang],
            }
        )
    elif max_rain >= 5:
        advisories.append(
            {
                "level": "info",
                "text": {
                    "en": f"Light-to-moderate rain expected ({max_rain:.1f} mm). Check field drainage and avoid unnecessary irrigation.",
                    "kn": f"ಸಾಧಾರಣ ಮಳೆ ನಿರೀಕ್ಷಿತ ({max_rain:.1f} mm). ಜಮೀನಿನ ನೀರು ಹರಿವು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಅನಗತ್ಯ ನೀರಾವರಿ ತಪ್ಪಿಸಿ.",
                    "hi": f"हल्की से मध्यम बारिश की संभावना ({max_rain:.1f} mm)। जल निकासी जांचें और अनावश्यक सिंचाई रोकें।",
                }[lang],
            }
        )

    if max_temp >= 36:
        advisories.append(
            {
                "level": "warning",
                "text": {
                    "en": f"High daytime temperature ({max_temp:.1f}°C). Review irrigation schedules and prefer early-morning or evening watering.",
                    "kn": f"ಹೆಚ್ಚಿನ ತಾಪಮಾನ ({max_temp:.1f}°C). ನೀರಾವರಿ ವೇಳಾಪಟ್ಟಿ ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಬೆಳಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ನೀರು ನೀಡಿ.",
                    "hi": f"उच्च तापमान ({max_temp:.1f}°C)। सिंचाई की समीक्षा करें और सुबह या शाम को ही पानी दें।",
                }[lang],
            }
        )

    if wind is not None and wind >= 25:
        advisories.append(
            {
                "level": "warning",
                "text": {
                    "en": f"Gusty winds ({wind:.1f} km/h). Avoid foliar spraying today and inspect staked vegetable crops.",
                    "kn": f"ಗಾಳಿಯ ವೇಗ ಹೆಚ್ಚು ({wind:.1f} km/h). ಇಂದು ಸಿಂಪಡಣೆ ತಪ್ಪಿಸಿ ಮತ್ತು ಆಧಾರ ನೀಡಿದ ತರಕಾರಿ ಗಿಡಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
                    "hi": f"तेज हवा ({wind:.1f} km/h)। आज पत्तियों पर छिड़काव न करें और सहारे वाली फसलों की जांच करें।",
                }[lang],
            }
        )

    if not advisories:
        advisories.append(
            {
                "level": "success",
                "text": {
                    "en": "Weather conditions appear moderate for routine field preparation, weeding, and planned farm operations.",
                    "kn": "ಸಾಮಾನ್ಯ ಭೂಮಿ ಸಿದ್ಧತೆ, ಕಳೆ ತೆಗೆಯುವಿಕೆ ಮತ್ತು ಕೃಷಿ ಚಟುವಟಿಕೆಗಳಿಗೆ ಹವಾಮಾನ ಅನುಕೂಲಕರವಾಗಿದೆ.",
                    "hi": "सामान्य खेत तैयारी, निराई और नियमित कृषि कार्यों के लिए मौसम अनुकूल प्रतीत होता है।",
                }[lang],
            }
        )

    return advisories


def get_weather_for_location(location: str, cache_file: str, ttl_seconds: int = 1800, lang: str = "en") -> dict:
    """Fetch Open-Meteo weather or dated cache; return unavailable if offline and uncached."""
    location = (location or "Mandya").strip()
    cache = _load_cache(cache_file)
    cache_key = location.lower()
    cached_entry = cache.get(cache_key)

    # Use fresh cache within TTL? Still mark clearly if within TTL vs stale fallback.
    now_ts = time.time()
    coords = _resolve_coordinates(location)

    if coords:
        lat, lon, resolved_label = coords
        try:
            resp = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                    "timezone": "auto",
                    "forecast_days": 7,
                },
                timeout=7,
            )
            resp.raise_for_status()
            raw = resp.json()
            cur = raw.get("current", {})
            d = raw.get("daily", {})

            daily_list = []
            dates = d.get("time", [])
            for i, dt in enumerate(dates):
                daily_list.append(
                    {
                        "date": dt,
                        "temp_max": d.get("temperature_2m_max", [None])[i],
                        "temp_min": d.get("temperature_2m_min", [None])[i],
                        "rain_mm": d.get("precipitation_sum", [0])[i],
                        "wind_max": d.get("wind_speed_10m_max", [None])[i],
                    }
                )

            current_data = {
                "temperature": cur.get("temperature_2m"),
                "humidity": cur.get("relative_humidity_2m"),
                "precipitation": cur.get("precipitation"),
                "wind_speed": cur.get("wind_speed_10m"),
            }
            fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            payload = {
                "status": "live",
                "location_label": resolved_label,
                "fetched_at": fetched_at,
                "cached_ts": now_ts,
                "current": current_data,
                "daily": daily_list,
            }
            cache[cache_key] = payload
            _save_cache(cache_file, cache)

            return {**payload, "advisories": _build_advisories(current_data, daily_list, lang)}
        except Exception:
            pass

    # Fallback ONLY to dated cache if available
    if cached_entry:
        return {
            **cached_entry,
            "status": "cached",
            "advisories": _build_advisories(cached_entry.get("current", {}), cached_entry.get("daily", []), lang),
        }

    return {
        "status": "unavailable",
        "location_label": location,
        "fetched_at": None,
        "current": {},
        "daily": [],
        "advisories": [],
    }
