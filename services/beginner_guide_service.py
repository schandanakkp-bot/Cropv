"""Beginner Farmer Land-to-Super-Profit Guided Roadmap Service (2026-27)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from services.i18n import get_lang
from services.crop_engine import get_localized_crop


def build_beginner_profit_plan(params: dict, lang: str = "en") -> dict:
    """Create a complete 6-stage starter-to-profit farming plan for new landholders."""
    lang = get_lang(lang)

    try:
        land_area = max(0.25, float(params.get("land_area") or 1.0))
    except (ValueError, TypeError):
        land_area = 1.0

    land_unit = (params.get("land_unit") or "acres").lower()
    area_acres = round(land_area * 2.471 if land_unit == "hectares" else land_area, 2)
    soil = (params.get("soil_type") or "Not sure").strip()
    water = (params.get("water_availability") or "Medium").strip()
    goal_style = (params.get("goal_style") or "balanced").strip()
    market_access = (params.get("market_access") or "near_town").strip()

    try:
        budget = float(params.get("budget") or (area_acres * 22000))
    except (ValueError, TypeError):
        budget = area_acres * 22000

    budget_per_acre = budget / area_acres

    # Choose best starter crop + intercrop + rotation strategy
    if goal_style == "high_profit" and water in ("Medium", "High") and market_access == "near_town" and budget_per_acre >= 25000:
        primary_id = "tomato"
        secondary_id = "onion"
        intercrop = {
            "en": "Marigold border rows (repels pests + extra festive flower income)",
            "kn": "ಚೆಂಡು ಹೂವು ಬದು ಬೆಳೆ (ಕೀಟ ನಿಯಂತ್ರಣ + ಹೆಚ್ಚುವರಿ ಹೂವಿನ ಆದಾಯ)",
            "hi": "गेंदा सीमा कतारें (कीट नियंत्रण + अतिरिक्त फूल आमदनी)",
        }[lang]
        est_cost_acre = 34000
        est_rev_acre = 95000
        strategy_title = {
            "en": "High-Value Drip Horticulture + Border Cash Crop Plan",
            "kn": "ಹನಿ ನೀರಾವರಿ ಅಧಿಕ ಆದಾಯ ತೋಟಗಾರಿಕೆ ಯೋಜನೆ",
            "hi": "उच्च आय ड्रिप बागवानी + सीमा फसल योजना",
        }[lang]
    elif soil == "Black Cotton" and water in ("Low", "Medium"):
        primary_id = "chickpea" if goal_style == "safe_staple" else "cotton"
        secondary_id = "jowar"
        intercrop = {
            "en": "Pigeon Pea (Tur) 6:2 strip intercrop for extra pulse profit",
            "kn": "ತೊಗರಿ 6:2 ಅಂತರಬೆಳೆ (ಹೆಚ್ಚುವರಿ ದ್ವಿದಳ ಆದಾಯ)",
            "hi": "अरहर 6:2 अंतरफसल (अतिरिक्त दाल आमदनी)",
        }[lang]
        est_cost_acre = 19000
        est_rev_acre = 48000
        strategy_title = {
            "en": "Black Soil Dual-Income Cash + Pulse Strategy",
            "kn": "ಕಪ್ಪು ಮಣ್ಣಿನ ದ್ವಿ-ಆದಾಯ ವಾಣಿಜ್ಯ + ದ್ವಿದಳ ಯೋಜನೆ",
            "hi": "काली मिट्टी दोहरी आय नकदी + दलहन रणनीति",
        }[lang]
    elif water == "Low" or goal_style == "safe_staple":
        primary_id = "ragi"
        secondary_id = "groundnut"
        intercrop = {
            "en": "Red Gram (Tur) / Field Bean intercrop rows every 8th line",
            "kn": "ಪ್ರತಿ 8ನೇ ಸಾಲಿನಲ್ಲಿ ತೊಗರಿ / ಅವರೆ ಅಂತರಬೆಳೆ",
            "hi": "हर 8वीं कतार में अरहर / सेम अंतरफसल",
        }[lang]
        est_cost_acre = 13500
        est_rev_acre = 36000
        strategy_title = {
            "en": "Low-Risk Dryland Millet + Nitrogen-Fixing Intercrop Plan",
            "kn": "ಕಡಿಮೆ ಅಪಾಯದ ಸಿರಿಧಾನ್ಯ + ದ್ವಿದಳ ಅಂತರಬೆಳೆ ಯೋಜನೆ",
            "hi": "कम जोखिम श्रीअन्न + नाइट्रोजन स्थिरीकरण अंतरफसल योजना",
        }[lang]
    else:
        primary_id = "maize"
        secondary_id = "groundnut"
        intercrop = {
            "en": "Short-duration Green Gram / Cowpea intercrop in wide rows",
            "kn": "ಅಗಲ ಸಾಲುಗಳ ನಡುವೆ ಹೆಸರು / ಅಲಸಂದೆ ಅಂತರಬೆಳೆ",
            "hi": "चौड़ी कतारों के बीच मूंग / लोबिया अंतरफसल",
        }[lang]
        est_cost_acre = 18000
        est_rev_acre = 52000
        strategy_title = {
            "en": "Balanced High-Yield Cereal + Short-Cycle Legume Plan",
            "kn": "ಸಮತೋಲಿತ ಹೆಚ್ಚು ಇಳುವರಿ ಧಾನ್ಯ + ಅಲ್ಪಾವಧಿ ದ್ವಿದಳ ಯೋಜನೆ",
            "hi": "संतुलित उच्च उपज अनाज + अल्पकालिक दलहन योजना",
        }[lang]

    primary_crop = get_localized_crop(primary_id, lang)
    secondary_crop = get_localized_crop(secondary_id, lang)

    total_est_cost = round(est_cost_acre * area_acres)
    total_est_rev = round(est_rev_acre * area_acres)
    total_est_profit = total_est_rev - total_est_cost

    # 6 Stages
    stages = {
        "en": [
            {
                "step": "Stage 1: Know Your Land & Soil First (Days 1–7)",
                "desc": "Never sow blindly on new land. Collect 6–8 soil samples in a zig-zag pattern, get a Soil Health Card test at your nearest Raitha Samparka Kendra / KVK, and check water drainage slopes.",
                "action_label": "Open Soil Report Assistant",
                "endpoint": "soil.soil_report",
            },
            {
                "step": "Stage 2: Pick a Main Crop + Profit Intercrop",
                "desc": f"Start with {primary_crop['name']} as your main crop paired with {intercrop}. Follow with {secondary_crop['name']} next season to naturally rebuild soil fertility and break pest cycles.",
                "action_label": f"View Full {primary_crop['name']} Guide",
                "endpoint": "crop.crop_detail",
                "crop_id": primary_crop["id"],
            },
            {
                "step": "Stage 3: Smart Budget & Input Planning",
                "desc": f"For {area_acres} acres, reserve ~15% of budget for certified seeds & compost, ~25% for basal/split nutrients, ~40% for timely weeding & harvesting labour, and ~20% emergency buffer.",
                "action_label": "Plan Exact Costs in Calculator",
                "endpoint": "finance.expenses",
            },
            {
                "step": "Stage 4: Land Prep, Seed Treatment & Timely Sowing",
                "desc": "Plough to fine tilth, mix 4–5 tonnes/acre compost, treat certified seeds, and sow at proper spacing right after good soil moisture or onset of monsoon.",
                "action_label": "Check Local Weather Before Sowing",
                "endpoint": "weather.weather_page",
            },
            {
                "step": "Stage 5: Weekly Field Scouting & Preventive Care",
                "desc": "Walk your field twice weekly, install yellow sticky/pheromone traps early, irrigate at flowering/grain-filling stages, and upload any suspicious leaf photo before spraying.",
                "action_label": "Open Crop Health Assistant",
                "endpoint": "health.crop_health",
            },
            {
                "step": "Stage 6: Grade, Store & Sell at Peak Mandi Price",
                "desc": "Instead of selling wet produce immediately at farm-gate distress rates, dry grains below 12% moisture, grade quality, compare APMC/e-NAM rates, and consider selling via a local FPO.",
                "action_label": "Compare Market Prices",
                "endpoint": "finance.market",
            },
        ],
        "kn": [
            {
                "step": "ಹಂತ 1: ಮೊದಲು ನಿಮ್ಮ ಭೂಮಿ ಮತ್ತು ಮಣ್ಣನ್ನು ಅರಿಯಿರಿ (ದಿನ 1–7)",
                "desc": "ಹೊಸ ಜಮೀನಿನಲ್ಲಿ ಅಂದಾಜಿನಿಂದ ಬಿತ್ತನೆ ಮಾಡಬೇಡಿ. ಜಮೀನಿನ 6–8 ಕಡೆ ಮಣ್ಣಿನ ಮಾದರಿ ಸಂಗ್ರಹಿಸಿ KVK ಅಥವಾ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರದಲ್ಲಿ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
                "action_label": "ಮಣ್ಣು ವರದಿ ಸಹಾಯಕ ತೆರೆಯಿರಿ",
                "endpoint": "soil.soil_report",
            },
            {
                "step": "ಹಂತ 2: ಮುಖ್ಯ ಬೆಳೆ + ಲಾಭದಾಯಕ ಅಂತರಬೆಳೆ ಆಯ್ಕೆ",
                "desc": f"{primary_crop['name']} ಮುಖ್ಯ ಬೆಳೆಯೊಂದಿಗೆ {intercrop} ಬೆಳೆಯಿರಿ. ಮುಂದಿನ ಹಂಗಾಮಿನಲ್ಲಿ {secondary_crop['name']} ಬೆಳೆ ಪರಿಭ್ರಮಣೆ ಮಾಡಿ.",
                "action_label": f"{primary_crop['name']} ಸಂಪೂರ್ಣ ಮಾರ್ಗದರ್ಶಿ",
                "endpoint": "crop.crop_detail",
                "crop_id": primary_crop["id"],
            },
            {
                "step": "ಹಂತ 3: ಬುದ್ಧಿವಂತ ಬಜೆಟ್ ಹಂಚಿಕೆ",
                "desc": f"{area_acres} ಎಕರೆಗೆ: 15% ಪ್ರಮಾಣೀಕೃತ ಬೀಜ ಮತ್ತು ಗೊಬ್ಬರ, 25% ಪೋಷಕಾಂಶ, 40% ಕೂಲಿ ಮತ್ತು ಕೊಯ್ಲು, 20% ತುರ್ತು ನಿಧಿಯಾಗಿ ಮೀಸಲಿಡಿ.",
                "action_label": "ಖರ್ಚು ಕ್ಯಾಲ್ಕುಲೇಟರ್ ಬಳಸಿ",
                "endpoint": "finance.expenses",
            },
            {
                "step": "ಹಂತ 4: ಭೂಮಿ ಸಿದ್ಧತೆ ಮತ್ತು ಸರಿಯಾದ ಬಿತ್ತನೆ",
                "desc": "ಎಕರೆಗೆ 4–5 ಟನ್ ಕಾಂಪೋಸ್ಟ್ ಸೇರಿಸಿ, ಬೀಜೋಪಚಾರ ಮಾಡಿ ಹದವಾದ ತೇವಾಂಶದಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡಿ.",
                "action_label": "ಹವಾಮಾನ ಪರಿಶೀಲಿಸಿ",
                "endpoint": "weather.weather_page",
            },
            {
                "step": "ಹಂತ 5: ವಾರಕ್ಕೊಮ್ಮೆ ಬೆಳೆ ನಿಗಾ ಮತ್ತು ರಕ್ಷಣೆ",
                "desc": "ವಾರಕ್ಕೆರಡು ಬಾರಿ ಹೊಲ ಪರಿಶೀಲಿಸಿ, ಅಂಟು ಬಲೆಗಳನ್ನು ಅಳವಡಿಸಿ ಮತ್ತು ರೋಗ ಲಕ್ಷಣ ಕಂಡರೆ ತಕ್ಷಣ ಫೋಟೋ ಸಲ್ಲಿಸಿ.",
                "action_label": "ಬೆಳೆ ಆರೋಗ್ಯ ಸಹಾಯಕ",
                "endpoint": "health.crop_health",
            },
            {
                "step": "ಹಂತ 6: ಗ್ರೇಡಿಂಗ್, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಉತ್ತಮ ಮಾರಾಟ",
                "desc": "ಕೊಯ್ಲಿನ ತಕ್ಷಣ ಕಡಿಮೆ ಬೆಲೆಗೆ ಮಾರದೆ ಚೆನ್ನಾಗಿ ಒಣಗಿಸಿ, ಗ್ರೇಡ್ ಮಾಡಿ APMC / e-NAM ಅಥವಾ FPO ಮೂಲಕ ಮಾರಾಟ ಮಾಡಿ.",
                "action_label": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ನೋಡಿ",
                "endpoint": "finance.market",
            },
        ],
        "hi": [
            {
                "step": "चरण 1: पहले अपनी जमीन और मिट्टी को जानें (दिन 1–7)",
                "desc": "नई जमीन पर बिना जांच बुवाई न करें। खेत के 6–8 स्थानों से मिट्टी का नमूना लेकर KVK या कृषि केंद्र में परीक्षण कराएं और जल निकासी ढलान जांचें।",
                "action_label": "मिट्टी रिपोर्ट सहायक खोलें",
                "endpoint": "soil.soil_report",
            },
            {
                "step": "चरण 2: मुख्य फसल + अतिरिक्त मुनाफा अंतरफसल चुनें",
                "desc": f"मुख्य फसल के रूप में {primary_crop['name']} और साथ में {intercrop} लगाएं। अगले मौसम में {secondary_crop['name']} के साथ फसल चक्र अपनाएं।",
                "action_label": f"{primary_crop['name']} पूरी मार्गदर्शिका",
                "endpoint": "crop.crop_detail",
                "crop_id": primary_crop["id"],
            },
            {
                "step": "चरण 3: समझदारी से बजट और लागत योजना",
                "desc": f"{area_acres} एकड़ के लिए: 15% प्रमाणित बीज व खाद, 25% पोषक तत्व, 40% निराई-कटाई मजदूरी और 20% आपातकालीन बचत रखें।",
                "action_label": "खर्च कैलकुलेटर खोलें",
                "endpoint": "finance.expenses",
            },
            {
                "step": "चरण 4: खेत तैयारी, बीजोपचार और समय पर बुवाई",
                "desc": "खेत में 4–5 टन/एकड़ सड़ी गोबर खाद मिलाएं, बीजोपचार करें और सही नमी आने पर कतार में बुवाई करें।",
                "action_label": "स्थानीय मौसम जांचें",
                "endpoint": "weather.weather_page",
            },
            {
                "step": "चरण 5: साप्ताहिक निगरानी और सुरक्षा",
                "desc": "सप्ताह में दो बार खेत घूमें, पीले स्टिकी/फेरोमोन ट्रैप लगाएं और रोग दिखने पर पत्ती की फोटो जांच करें।",
                "action_label": "फसल स्वास्थ्य सहायक",
                "endpoint": "health.crop_health",
            },
            {
                "step": "चरण 6: ग्रेडिंग, भंडारण और अधिकतम मंडी लाभ",
                "desc": "कटाई के तुरंत बाद सस्ते में बेचने के बजाय 12% से कम नमी तक सुखाकर, ग्रेडिंग करके APMC / e-NAM या FPO के माध्यम से बेचें।",
                "action_label": "बाजार भाव तुलना करें",
                "endpoint": "finance.market",
            },
        ],
    }[lang]

    today = datetime.now(timezone.utc).date()
    milestones = [
        {"title": f"Day 1–7: Collect soil samples & test ({primary_crop['name']})", "date": (today + timedelta(days=2)).isoformat()},
        {"title": f"Week 2: Apply 4–5t/acre compost & prepare seedbed", "date": (today + timedelta(days=10)).isoformat()},
        {"title": f"Week 3: Sow certified {primary_crop['name']} + intercrop", "date": (today + timedelta(days=18)).isoformat()},
        {"title": f"Week 6: First weeding & top-dress nutrition check", "date": (today + timedelta(days=40)).isoformat()},
        {"title": f"Week 10: Flowering-stage irrigation & pest trap inspection", "date": (today + timedelta(days=70)).isoformat()},
    ]

    return {
        "area_acres": area_acres,
        "strategy_title": strategy_title,
        "primary_crop": primary_crop,
        "secondary_crop": secondary_crop,
        "intercrop": intercrop,
        "stages": stages,
        "milestones": milestones,
        "economics": {
            "est_cost": total_est_cost,
            "est_revenue": total_est_rev,
            "est_profit": total_est_profit,
        },
    }
