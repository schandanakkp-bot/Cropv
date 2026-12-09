"""Market Price Information Service.

Provides clearly labelled SAMPLE / DEMONSTRATION mandi reference prices modeled on
AGMARKNET / e-NAM structure, plus historical sample trends and official portal links.
Never claims sample prices are live feeds.
"""

from __future__ import annotations

from services.i18n import get_lang

SAMPLE_MARKET_DATA = [
    {
        "crop_id": "ragi",
        "crop_names": {"en": "Ragi (Finger Millet)", "kn": "ರಾಗಿ", "hi": "रागी"},
        "district": "Mandya",
        "market": "Mandya APMC (Sample)",
        "min_price": 3400,
        "modal_price": 3850,
        "max_price": 4150,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [3650, 3700, 3740, 3800, 3820, 3850],
    },
    {
        "crop_id": "ragi",
        "crop_names": {"en": "Ragi (Finger Millet)", "kn": "ರಾಗಿ", "hi": "रागी"},
        "district": "Tumakuru",
        "market": "Tumakuru APMC (Sample)",
        "min_price": 3350,
        "modal_price": 3780,
        "max_price": 4050,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [3600, 3680, 3710, 3750, 3760, 3780],
    },
    {
        "crop_id": "rice",
        "crop_names": {"en": "Rice (Paddy)", "kn": "ಭತ್ತ", "hi": "धान"},
        "district": "Mandya",
        "market": "Maddur APMC (Sample)",
        "min_price": 2180,
        "modal_price": 2340,
        "max_price": 2520,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2240, 2260, 2290, 2310, 2325, 2340],
    },
    {
        "crop_id": "rice",
        "crop_names": {"en": "Rice (Paddy)", "kn": "ಭತ್ತ", "hi": "धान"},
        "district": "Raichur",
        "market": "Raichur APMC (Sample)",
        "min_price": 2250,
        "modal_price": 2480,
        "max_price": 2710,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2380, 2400, 2420, 2450, 2465, 2480],
    },
    {
        "crop_id": "wheat",
        "crop_names": {"en": "Wheat", "kn": "ಗೋಧಿ", "hi": "गेहूँ"},
        "district": "Ludhiana",
        "market": "Ludhiana Mandi (Sample)",
        "min_price": 2350,
        "modal_price": 2475,
        "max_price": 2620,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2400, 2415, 2430, 2445, 2460, 2475],
    },
    {
        "crop_id": "maize",
        "crop_names": {"en": "Maize", "kn": "ಮೆಕ್ಕೆಜೋಳ", "hi": "मक्का"},
        "district": "Hassan",
        "market": "Hassan APMC (Sample)",
        "min_price": 2050,
        "modal_price": 2240,
        "max_price": 2380,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2120, 2150, 2190, 2200, 2225, 2240],
    },
    {
        "crop_id": "groundnut",
        "crop_names": {"en": "Groundnut", "kn": "ಶೇಂಗಾ", "hi": "मूंगफली"},
        "district": "Raichur",
        "market": "Raichur APMC (Sample)",
        "min_price": 5600,
        "modal_price": 6250,
        "max_price": 6700,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [5950, 6020, 6100, 6180, 6210, 6250],
    },
    {
        "crop_id": "chickpea",
        "crop_names": {"en": "Chickpea (Bengal Gram)", "kn": "ಕಡಲೆ", "hi": "चना"},
        "district": "Indore",
        "market": "Indore Mandi (Sample)",
        "min_price": 5300,
        "modal_price": 5720,
        "max_price": 6050,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [5500, 5580, 5620, 5670, 5700, 5720],
    },
    {
        "crop_id": "pigeonpea",
        "crop_names": {"en": "Pigeon Pea (Tur)", "kn": "ತೊಗರಿ", "hi": "अरहर / तूर"},
        "district": "Dharwad",
        "market": "Hubballi-Dharwad APMC (Sample)",
        "min_price": 7400,
        "modal_price": 8150,
        "max_price": 8600,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [7850, 7920, 8000, 8050, 8100, 8150],
    },
    {
        "crop_id": "cotton",
        "crop_names": {"en": "Cotton", "kn": "ಹತ್ತಿ", "hi": "कपास"},
        "district": "Raichur",
        "market": "Raichur Cotton Market (Sample)",
        "min_price": 6800,
        "modal_price": 7350,
        "max_price": 7750,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [7100, 7180, 7220, 7280, 7310, 7350],
    },
    {
        "crop_id": "tomato",
        "crop_names": {"en": "Tomato", "kn": "ಟೊಮ್ಯಾಟೋ", "hi": "टमाटर"},
        "district": "Mysuru",
        "market": "Mysuru APMC (Sample)",
        "min_price": 1200,
        "modal_price": 1850,
        "max_price": 2400,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2100, 1950, 1750, 1650, 1780, 1850],
    },
    {
        "crop_id": "onion",
        "crop_names": {"en": "Onion", "kn": "ಈರುಳ್ಳಿ", "hi": "प्याज"},
        "district": "Nashik",
        "market": "Lasalgaon APMC (Sample)",
        "min_price": 1800,
        "modal_price": 2450,
        "max_price": 2900,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [2200, 2300, 2380, 2410, 2430, 2450],
    },
    {
        "crop_id": "mustard",
        "crop_names": {"en": "Mustard", "kn": "ಸಾಸಿವೆ", "hi": "सरसों"},
        "district": "Lucknow",
        "market": "Lucknow Mandi (Sample)",
        "min_price": 5100,
        "modal_price": 5480,
        "max_price": 5750,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [5320, 5360, 5400, 5430, 5460, 5480],
    },
    {
        "crop_id": "potato",
        "crop_names": {"en": "Potato", "kn": "ಆಲೂಗಡ್ಡೆ", "hi": "आलू"},
        "district": "Hassan",
        "market": "Hassan APMC (Sample)",
        "min_price": 1450,
        "modal_price": 1820,
        "max_price": 2150,
        "date": "2026-12-01 (2026–27 Sample)",
        "trend": [1680, 1720, 1750, 1790, 1805, 1820],
    },
]

TREND_LABELS = ["Wk -5", "Wk -4", "Wk -3", "Wk -2", "Wk -1", "Latest (Sample)"]


def get_market_filters(lang: str = "en") -> tuple[list[dict], list[str]]:
    lang = get_lang(lang)
    crops_seen = {}
    districts = set()
    for row in SAMPLE_MARKET_DATA:
        crops_seen[row["crop_id"]] = row["crop_names"].get(lang, row["crop_names"]["en"])
        districts.add(row["district"])
    crop_opts = [{"id": cid, "name": cname} for cid, cname in crops_seen.items()]
    return crop_opts, sorted(districts)


def query_market_prices(crop_id: str = "", district: str = "", lang: str = "en") -> list[dict]:
    lang = get_lang(lang)
    results = []
    for row in SAMPLE_MARKET_DATA:
        if crop_id and row["crop_id"] != crop_id:
            continue
        if district and row["district"].lower() != district.lower():
            continue
        results.append(
            {
                "crop_id": row["crop_id"],
                "crop_name": row["crop_names"].get(lang, row["crop_names"]["en"]),
                "district": row["district"],
                "market": row["market"],
                "min_price": row["min_price"],
                "modal_price": row["modal_price"],
                "max_price": row["max_price"],
                "date": row["date"],
                "trend": row["trend"],
                "trend_labels": TREND_LABELS,
                "source": "Sample Demonstration Data (AGMARKNET / e-NAM Format)",
            }
        )
    return results
