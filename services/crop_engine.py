"""Smart Crop Recommendation Engine & Multilingual Indian Crop Knowledge Dataset.

Combines transparent rule-based agronomic scoring with an optional scikit-learn
reference classifier trained on documented crop parameter ranges.
Clearly attributes reference costs/yields and never claims unvalidated scientific certainty.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from services.i18n import get_lang

# Curated Indian crop database with localized metadata (EN / KN / HI)
CROPS = [
    {
        "id": "ragi",
        "image": "images/green_farmland.jpg",
        "gallery": ["images/green_farmland.jpg", "images/harvesting.jpg", "images/inspecting_crops.jpg"],
        "seasons": ["Kharif", "Rabi"],
        "soils": ["Red Loam", "Sandy Loam", "Alluvial"],
        "water_need": "Low",
        "ph_range": (5.0, 7.5),
        "n_range": (40, 90),
        "p_range": (25, 60),
        "k_range": (25, 60),
        "temp_range": (20, 34),
        "humidity_range": (45, 80),
        "rainfall_range": (350, 900),
        "duration_days": "100–120 days",
        "budget_per_acre": (10000, 16000),
        "ref_yield_qtl_acre": (8, 12),
        "good_after": ["groundnut", "chickpea", "pigeonpea", "Pulses"],
        "family": "Millet",
        "i18n": {
            "en": {
                "name": "Ragi (Finger Millet)",
                "short_desc": "Nutritious, drought-resilient millet ideal for rain-fed and moderate-irrigation red loam farms.",
                "season_label": "Kharif (June–July) / Irrigated Summer-Rabi",
                "water_label": "Low to Medium (350–500 mm)",
                "soil_label": "Red Loam, Sandy Loam (pH 5.0–7.5)",
                "climate_label": "Warm tropical 20–34°C",
                "advantages": "Drought tolerant, low input cost, strong staple & nutritional demand, good fodder value.",
                "limitations": "Sensitive to waterlogging and heavy clay soils; requires timely weeding in early weeks.",
                "cost_note": "₹10,000 – ₹16,000 per acre (indicative; varies by local labour & seed rates)",
                "yield_note": "8 – 12 quintals/acre rain-fed; up to 14–16 qtl/acre under improved irrigated management (ICAR/UAS reference range).",
                "details": {
                    "intro": "Finger millet (Ragi / Eleusine coracana) is a resilient staple millet widely grown across Karnataka, Tamil Nadu, and dryland India.",
                    "soil": "Performs best in well-drained red loamy and sandy loam soils; tolerates slightly acidic to neutral pH (5.0–7.5).",
                    "climate": "Thrives in warm climates between 20°C and 34°C with moderate rainfall (350–900 mm).",
                    "season": "Mainly sown in Kharif (June–July); also grown as irrigated Rabi/summer crop in southern India.",
                    "seed": "Choose certified region-adapted varieties (e.g., GPU-28, MR-1, ML-365); treat seeds with recommended bio-fertilisers before sowing.",
                    "land_prep": "2–3 ploughings to achieve fine tilth; incorporate 4–5 tonnes/acre well-decomposed FYM/compost before final harrowing.",
                    "sowing": "Line sowing at 22.5–30 cm row spacing or transplanting 21-day nursery seedlings for higher uniform stand.",
                    "irrigation": "Largely rain-fed; 2–3 protective irrigations at tillering and flowering greatly protect yield during dry spells.",
                    "fertiliser": "Apply balanced NPK based on soil test; split nitrogen application at basal and 30 days after sowing.",
                    "stages": "Germination (5–7d) → Tillering (20–35d) → Ear emergence & flowering (55–75d) → Grain filling & maturity (100–120d).",
                    "pests": "Finger millet blast (leaf/neck blast), stem borer, and aphids during prolonged humid or dry spells.",
                    "preventive": "Use blast-tolerant varieties, avoid excess nitrogen, maintain clean bunds, and consult KVK if blast spots appear.",
                    "harvest": "Harvest when 80% of earheads turn brown/straw-coloured; cut earheads and sun-dry before threshing.",
                    "storage": "Dry grains below 12% moisture; store in clean airtight bins or gunny bags on wooden pallets.",
                    "cost_info": "Indicative ₹10,000–₹16,000/acre covering seed, compost/NPK, weeding, and harvesting.",
                    "yield_info": "8–12 qtl/acre rain-fed; 14–16 qtl/acre irrigated (Reference: ICAR-IIMR / State Agri University packages).",
                    "precautions": "Avoid standing water in fields; confirm variety selection and blast management with local Raitha Samparka Kendra / KVK.",
                },
            },
            "kn": {
                "name": "ರಾಗಿ (Finger Millet)",
                "short_desc": "ಮಳೆಯಾಶ್ರಿತ ಮತ್ತು ಕೆಂಪು ಗೋಡು ಮಣ್ಣಿಗೆ ಅತ್ಯಂತ ಸೂಕ್ತವಾದ ಬರ ಸಹಿಷ್ಣು ಪೌಷ್ಟಿಕ ಬೆಳೆ.",
                "season_label": "ಖಾರೀಫ್ (ಜೂನ್–ಜುಲೈ) / ನೀರಾವರಿ ರಬಿ",
                "water_label": "ಕಡಿಮೆ ಯಿಂದ ಮಧ್ಯಮ (350–500 mm)",
                "soil_label": "ಕೆಂಪು ಮಣ್ಣು, ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು (pH 5.0–7.5)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಹವಾಮಾನ 20–34°C",
                "advantages": "ಬರ ಸಹಿಷ್ಣುತೆ, ಕಡಿಮೆ ಖರ್ಚು, ಉತ್ತಮ ಮೇವು ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ.",
                "limitations": "ನೀರು ನಿಲ್ಲುವ ಜೇಡಿ ಮಣ್ಣಿನಲ್ಲಿ ಇಳುವರಿ ಕಡಿಮೆ; ಆರಂಭಿಕ ಕಳೆ ನಿಯಂತ್ರಣ ಅಗತ್ಯ.",
                "cost_note": "ಪ್ರತಿ ಎಕರೆಗೆ ಅಂದಾಜು ₹10,000 – ₹16,000 (ಸ್ಥಳೀಯ ಕೂಲಿ ಮತ್ತು ಬೀಜ ದರದ ಮೇಲೆ ಅವಲಂಬಿತ)",
                "yield_note": "ಮಳೆಯಾಶ್ರಿತ: 8–12 ಕ್ವಿಂಟಾಲ್/ಎಕರೆ; ನೀರಾವರಿ ಸುಧಾರಿತ ವಿಧಾನ: 14–16 ಕ್ವಿಂ/ಎಕರೆ (ICAR/UAS ಉಲ್ಲೇಖ).",
                "details": {
                    "intro": "ರಾಗಿ ಕರ್ನಾಟಕದ ಪ್ರಮುಖ ಪೌಷ್ಟಿಕ ಸಿರಿಧಾನ್ಯ ಬೆಳೆಯಾಗಿದ್ದು ಕಡಿಮೆ ಮಳೆಯ ಪ್ರದೇಶಗಳಲ್ಲೂ ಸ್ಥಿರ ಇಳುವರಿ ನೀಡುತ್ತದೆ.",
                    "soil": "ನೀರು ಚೆನ್ನಾಗಿ ಬಸಿದು ಹೋಗುವ ಕೆಂಪು ಗೋಡು ಮತ್ತು ಮರಳು ಮಿಶ್ರಿತ ಮಣ್ಣು ಉತ್ತಮ (pH 5.0–7.5).",
                    "climate": "20°C–34°C ತಾಪಮಾನ ಮತ್ತು 350–900 mm ಮಳೆಗೆ ಸೂಕ್ತ.",
                    "season": "ಮುಖ್ಯವಾಗಿ ಜೂನ್–ಜುಲೈ (ಖಾರೀಫ್); ನೀರಾವರಿ ಇದ್ದರೆ ಬೇಸಿಗೆ/ರಬಿಯಲ್ಲೂ ಬೆಳೆಯಬಹುದು.",
                    "seed": "GPU-28, MR-1, ML-365 ನಂತಹ ಪ್ರಮಾಣೀಕೃತ ತಳಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
                    "land_prep": "2–3 ಬಾರಿ ಉಳುಮೆ ಮಾಡಿ ಎಕರೆಗೆ 4–5 ಟನ್ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಸೇರಿಸಿ.",
                    "sowing": "22.5–30 ಸೆಂ.ಮೀ ಸಾಲಿನ ಅಂತರದಲ್ಲಿ ಬಿತ್ತನೆ ಅಥವಾ 21 ದಿನದ ಸಸಿ ನಾಟಿ.",
                    "irrigation": "ಮಳೆಯಾಶ್ರಿತಕ್ಕೆ ಸೂಕ್ತ; ಕವಲೊಡೆಯುವ ಮತ್ತು ಹೂವು ಬಿಡುವ ಹಂತದಲ್ಲಿ ತೇವಾಂಶ ಕೊರತೆಯಾದರೆ 2–3 ನೀರಾವರಿ ನೀಡಿ.",
                    "fertiliser": "ಮಣ್ಣು ಪರೀಕ್ಷೆಯ ಆಧಾರದಲ್ಲಿ NPK ಬಳಸಿ; ಸಾರಜನಕವನ್ನು ಎರಡು ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ.",
                    "stages": "ಮೊಳಕೆ (5–7 ದಿನ) → ಕವಲು (20–35 ದಿನ) → ತೆನೆ/ಹೂವು (55–75 ದಿನ) → ಪಕ್ವತೆ (100–120 ದಿನ).",
                    "pests": "ಬೆಂಕಿ ರೋಗ (Blast), ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು ಮತ್ತು ಹೇನು.",
                    "preventive": "ರೋಗ ನಿರೋಧಕ ತಳಿ ಬಳಸಿ, ಅಧಿಕ ಸಾರಜನಕ ತಪ್ಪಿಸಿ, ಲಕ್ಷಣ ಕಂಡರೆ KVK ಸಂಪರ್ಕಿಸಿ.",
                    "harvest": "80% ತೆನೆಗಳು ಕಂದು ಬಣ್ಣಕ್ಕೆ ತಿರುಗಿದಾಗ ಕೊಯ್ಲು ಮಾಡಿ ಒಣಗಿಸಿ ಒಕ್ಕಣೆ ಮಾಡಿ.",
                    "storage": "ತೇವಾಂಶ 12% ಕ್ಕಿಂತ ಕಡಿಮೆ ಇರುವಂತೆ ಒಣಗಿಸಿ ಗಾಳಿಯಾಡದ ಚೀಲ/ಡಬ್ಬಿಗಳಲ್ಲಿ ಸಂಗ್ರಹಿಸಿ.",
                    "cost_info": "ಎಕರೆಗೆ ಅಂದಾಜು ₹10,000–₹16,000 (ಬೀಜ, ಗೊಬ್ಬರ, ಕಳೆ, ಕೊಯ್ಲು).",
                    "yield_info": "8–12 ಕ್ವಿಂ/ಎಕರೆ ಮಳೆಯಾಶ್ರಿತ; 14–16 ಕ್ವಿಂ/ಎಕರೆ ನೀರಾವರಿ (ICAR/UAS ಉಲ್ಲೇಖ).",
                    "precautions": "ಜಮೀನಿನಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ ಮತ್ತು ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಗಳಿಂದ ತಳಿ ಸಲಹೆ ಪಡೆಯಿರಿ.",
                },
            },
            "hi": {
                "name": "रागी (मडुआ / फिंगर मिलेट)",
                "short_desc": "कम पानी और लाल दोमट मिट्टी के लिए अत्यंत उपयुक्त सूखा-सहिष्णु पौष्टिक श्रीअन्न फसल।",
                "season_label": "खरीफ (जून–जुलाई) / सिंचित रबी",
                "water_label": "कम से मध्यम (350–500 mm)",
                "soil_label": "लाल दोमट, बलुई दोमट (pH 5.0–7.5)",
                "climate_label": "गर्म जलवायु 20–34°C",
                "advantages": "सूखा सहनशील, कम लागत, अच्छा चारा और बढ़ती बाजार मांग।",
                "limitations": "जलभराव वाली भारी चिकनी मिट्टी में उपयुक्त नहीं; शुरुआती निराई आवश्यक।",
                "cost_note": "₹10,000 – ₹16,000 प्रति एकड़ (अनुमानित; स्थानीय दरों पर निर्भर)",
                "yield_note": "वर्षा आधारित: 8–12 क्विंटल/एकड़; उन्नत सिंचित खेती: 14–16 क्विंटल/एकड़ (ICAR संदर्भ)।",
                "details": {
                    "intro": "रागी (मडुआ) भारत की प्रमुख पौष्टिक मोटे अनाज की फसल है जो कम वर्षा वाले क्षेत्रों में भी अच्छा उत्पादन देती है।",
                    "soil": "अच्छी जल निकासी वाली लाल दोमट और बलुई दोमट मिट्टी सर्वोत्तम है (pH 5.0–7.5)।",
                    "climate": "20°C–34°C तापमान और 350–900 mm वर्षा उपयुक्त है।",
                    "season": "मुख्यतः खरीफ (जून–जुलाई); सिंचाई सुविधा होने पर रबी/ग्रीष्म में भी संभव।",
                    "seed": "GPU-28, VL Mandua जैसी प्रमाणित किस्में चुनें और बीजोपचार करें।",
                    "land_prep": "2–3 जुताई करके 4–5 टन/एकड़ सड़ी गोबर खाद मिलाएं।",
                    "sowing": "22.5–30 सेमी कतार दूरी पर बुवाई या 21 दिन की नर्सरी से रोपाई।",
                    "irrigation": "मुख्यतः वर्षा आधारित; कल्ले और दाने भरते समय सूखे में 2–3 सिंचाई लाभकारी।",
                    "fertiliser": "मिट्टी जांच के अनुसार संतुलित NPK दें; नाइट्रोजन दो भागों में डालें।",
                    "stages": "अंकुरण (5–7 दिन) → कल्ले (20–35 दिन) → बाली निकलना (55–75 दिन) → पकना (100–120 दिन)।",
                    "pests": "ब्लास्ट रोग, तना छेदक और माहू।",
                    "preventive": "रोगरोधी किस्में लगाएं, अधिक नाइट्रोजन न दें, लक्षण दिखने पर KVK से सलाह लें।",
                    "harvest": "80% बालियाँ भूरी होने पर कटाई कर सुखाएं और गहाई करें।",
                    "storage": "12% से कम नमी तक सुखाकर साफ सूखे बोरों/बिन में रखें।",
                    "cost_info": "अनुमानित ₹10,000–₹16,000 प्रति एकड़ (बीज, खाद, निराई, कटाई)।",
                    "yield_info": "8–12 क्विंटल/एकड़ वर्षा आधारित; 14–16 क्विंटल/एकड़ सिंचित (ICAR संदर्भ)।",
                    "precautions": "खेत में पानी न जमा होने दें और स्थानीय कृषि अधिकारी से किस्म की पुष्टि करें।",
                },
            },
        },
    },
    {
        "id": "rice",
        "image": "images/rice_field.jpg",
        "gallery": ["images/rice_field.jpg", "images/irrigation.jpg", "images/harvesting.jpg"],
        "seasons": ["Kharif", "Rabi"],
        "soils": ["Clay Loam", "Alluvial", "Black Cotton"],
        "water_need": "High",
        "ph_range": (5.5, 7.5),
        "n_range": (80, 140),
        "p_range": (35, 70),
        "k_range": (35, 70),
        "temp_range": (21, 36),
        "humidity_range": (60, 95),
        "rainfall_range": (1000, 2200),
        "duration_days": "120–145 days",
        "budget_per_acre": (18000, 28000),
        "ref_yield_qtl_acre": (20, 28),
        "good_after": ["chickpea", "groundnut", "mustard", "Pulses"],
        "family": "Cereal",
        "i18n": {
            "en": {
                "name": "Rice (Paddy)",
                "short_desc": "High-yielding staple cereal suited for canal/borewell-irrigated clay loam and alluvial plains.",
                "season_label": "Kharif (June–Nov) & Irrigated Rabi",
                "water_label": "High (1,100–1,400 mm / assured irrigation)",
                "soil_label": "Clay Loam, Alluvial (pH 5.5–7.5)",
                "climate_label": "Warm & humid 21–36°C",
                "advantages": "Strong MSP & mandi liquidity, reliable staple output with assured water.",
                "limitations": "High water and transplanting labour requirement; avoid where borewell water is scarce.",
                "cost_note": "₹18,000 – ₹28,000 per acre (indicative; depends on transplanting vs direct seeding)",
                "yield_note": "20 – 28 quintals/acre paddy (ICAR-IIRR / State Dept reference range).",
            },
            "kn": {
                "name": "ಭತ್ತ (Paddy / Rice)",
                "short_desc": "ಸಮೃದ್ಧ ನೀರಾವರಿ ಹಾಗೂ ಜೇಡಿ ಗೋಡು/ಮೆಕ್ಕಲು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಪ್ರಮುಖ ಆಹಾರ ಧಾನ್ಯ.",
                "season_label": "ಖಾರೀಫ್ (ಜೂನ್–ನವೆಂಬರ್) ಮತ್ತು ನೀರಾವರಿ ರಬಿ",
                "water_label": "ಹೆಚ್ಚು (ಕಾಲುವೆ / ನಿರಂತರ ನೀರಾವರಿ ಅಗತ್ಯ)",
                "soil_label": "ಜೇಡಿ ಗೋಡು, ಮೆಕ್ಕಲು ಮಣ್ಣು (pH 5.5–7.5)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಮತ್ತು ತೇವಭರಿತ 21–36°C",
                "advantages": "ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ ಮತ್ತು ಬೆಂಬಲ ಬೆಲೆ ಸೌಲಭ್ಯ.",
                "limitations": "ಹೆಚ್ಚು ನೀರು ಮತ್ತು ನಾಟಿ ಕೂಲಿ ಅಗತ್ಯ; ನೀರಿನ ಕೊರತೆ ಇರುವಲ್ಲಿ ಸೂಕ್ತವಲ್ಲ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹18,000 – ₹28,000",
                "yield_note": "ಎಕರೆಗೆ 20 – 28 ಕ್ವಿಂಟಾಲ್ ಭತ್ತ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "धान (चावल / Paddy)",
                "short_desc": "पर्याप्त नहर/सिंचाई और चिकनी दोमट या जलोढ़ मिट्टी के लिए उच्च उपज वाली मुख्य फसल।",
                "season_label": "खरीफ (जून–नवंबर) एवं सिंचित रबी",
                "water_label": "अधिक (1,100–1,400 mm / सुनिश्चित सिंचाई)",
                "soil_label": "चिकनी दोमट, जलोढ़ मिट्टी (pH 5.5–7.5)",
                "climate_label": "गर्म और आर्द्र 21–36°C",
                "advantages": "मजबूत मंडी मांग और न्यूनतम समर्थन मूल्य (MSP) सुरक्षा।",
                "limitations": "अधिक पानी व रोपाई मजदूरी की आवश्यकता; कम पानी वाले क्षेत्रों के लिए अनुपयुक्त।",
                "cost_note": "₹18,000 – ₹28,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "20 – 28 क्विंटल/एकड़ धान (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "wheat",
        "image": "images/wheat_field.jpg",
        "gallery": ["images/wheat_field.jpg", "images/harvesting.jpg", "images/irrigation.jpg"],
        "seasons": ["Rabi"],
        "soils": ["Alluvial", "Clay Loam", "Black Cotton"],
        "water_need": "Medium",
        "ph_range": (6.0, 7.8),
        "n_range": (80, 130),
        "p_range": (40, 70),
        "k_range": (30, 60),
        "temp_range": (12, 26),
        "humidity_range": (40, 75),
        "rainfall_range": (300, 750),
        "duration_days": "115–135 days",
        "budget_per_acre": (14000, 22000),
        "ref_yield_qtl_acre": (16, 22),
        "good_after": ["rice", "maize", "cotton", "groundnut"],
        "family": "Cereal",
        "i18n": {
            "en": {
                "name": "Wheat",
                "short_desc": "Premier cool-season Rabi cereal thriving in fertile alluvial and clay-loam soils with 4–5 irrigations.",
                "season_label": "Rabi (Nov–March)",
                "water_label": "Medium (4–5 critical irrigations)",
                "soil_label": "Alluvial, Clay Loam (pH 6.0–7.8)",
                "climate_label": "Cool winter 12–26°C",
                "advantages": "Stable storage life, mechanised harvesting support, strong MSP demand.",
                "limitations": "Heat stress during February–March grain filling reduces grain weight if sown late.",
                "cost_note": "₹14,000 – ₹22,000 per acre (indicative)",
                "yield_note": "16 – 22 quintals/acre (ICAR-IIWBR reference range).",
            },
            "kn": {
                "name": "ಗೋಧಿ (Wheat)",
                "short_desc": "ತಂಪಾದ ರಬಿ ಹಂಗಾಮಿಗೆ ಹಾಗೂ ಫಲವತ್ತಾದ ಮೆಕ್ಕಲು/ಕಪ್ಪು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಪ್ರಮುಖ ಧಾನ್ಯ.",
                "season_label": "ರಬಿ (ನವೆಂಬರ್–ಮಾರ್ಚ್)",
                "water_label": "ಮಧ್ಯಮ (4–5 ಹಂತದ ನೀರಾವರಿ)",
                "soil_label": "ಮೆಕ್ಕಲು ಮಣ್ಣು, ಕಪ್ಪು ಮಣ್ಣು (pH 6.0–7.8)",
                "climate_label": "ತಂಪಾದ ಚಳಿಗಾಲ 12–26°C",
                "advantages": "ಸುಲಭ ಸಂಗ್ರಹಣೆ, ಯಾಂತ್ರಿಕ ಕೊಯ್ಲು ಮತ್ತು ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ.",
                "limitations": "ತಡವಾಗಿ ಬಿತ್ತಿದರೆ ಬೇಸಿಗೆಯ ಬಿಸಿ ಕಾಳು ತುಂಬುವಿಕೆಗೆ ತೊಂದರೆ ನೀಡಬಹುದು.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹14,000 – ₹22,000",
                "yield_note": "ಎಕರೆಗೆ 16 – 22 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "गेहूँ (Wheat)",
                "short_desc": "सर्दियों (रबी) की मुख्य फसल जो जलोढ़ और दोमट मिट्टी में 4–5 सिंचाइयों के साथ अच्छी उपज देती है।",
                "season_label": "रबी (नवंबर–मार्च)",
                "water_label": "मध्यम (4–5 प्रमुख सिंचाइयाँ)",
                "soil_label": "जलोढ़, दोमट, काली मिट्टी (pH 6.0–7.8)",
                "climate_label": "ठंडी जलवायु 12–26°C",
                "advantages": "लंबा भंडारण जीवन, मशीनीकृत कटाई और मजबूत MSP मांग।",
                "limitations": "देरी से बुवाई करने पर मार्च की गर्मी से दाने हल्के पड़ सकते हैं।",
                "cost_note": "₹14,000 – ₹22,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "16 – 22 क्विंटल/एकड़ (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "maize",
        "image": "images/green_farmland.jpg",
        "gallery": ["images/green_farmland.jpg", "images/inspecting_crops.jpg", "images/harvesting.jpg"],
        "seasons": ["Kharif", "Rabi", "Zaid"],
        "soils": ["Red Loam", "Alluvial", "Sandy Loam", "Black Cotton"],
        "water_need": "Medium",
        "ph_range": (5.8, 7.5),
        "n_range": (75, 130),
        "p_range": (40, 70),
        "k_range": (35, 65),
        "temp_range": (18, 34),
        "humidity_range": (50, 82),
        "rainfall_range": (500, 1000),
        "duration_days": "95–115 days",
        "budget_per_acre": (13000, 20000),
        "ref_yield_qtl_acre": (20, 28),
        "good_after": ["groundnut", "chickpea", "pigeonpea", "Pulses"],
        "family": "Cereal",
        "i18n": {
            "en": {
                "name": "Maize (Corn)",
                "short_desc": "Fast-growing versatile cereal suited across Kharif and irrigated Rabi on well-drained loams.",
                "season_label": "Kharif / Rabi / Irrigated Summer",
                "water_label": "Medium (critical at knee-high & tasseling)",
                "soil_label": "Well-drained Loam / Red / Alluvial (pH 5.8–7.5)",
                "climate_label": "Warm 18–34°C",
                "advantages": "High yield potential, short 100-day cycle, strong poultry & industrial feed demand.",
                "limitations": "Very sensitive to waterlogging and Fall Armyworm if left unmonitored.",
                "cost_note": "₹13,000 – ₹20,000 per acre (indicative)",
                "yield_note": "20 – 28 quintals/acre hybrid grain (ICAR-IIMR reference range).",
            },
            "kn": {
                "name": "ಮೆಕ್ಕೆಜೋಳ (Maize)",
                "short_desc": "ವೇಗವಾಗಿ ಬೆಳೆಯುವ ಮತ್ತು ಖಾರೀಫ್ ಹಾಗೂ ನೀರಾವರಿ ರಬಿಗೆ ಸೂಕ್ತವಾದ ಹೆಚ್ಚು ಇಳುವರಿ ನೀಡುವ ಬೆಳೆ.",
                "season_label": "ಖಾರೀಫ್ / ರಬಿ / ನೀರಾವರಿ ಬೇಸಿಗೆ",
                "water_label": "ಮಧ್ಯಮ (ಹೂವು ಮತ್ತು ಕಾಳು ಕಟ್ಟುವ ಹಂತ ಪ್ರಮುಖ)",
                "soil_label": "ಕೆಂಪು ಗೋಡು, ಮೆಕ್ಕಲು ಮಣ್ಣು (pH 5.8–7.5)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಹವಾಮಾನ 18–34°C",
                "advantages": "ಕಡಿಮೆ ಅವಧಿ (100 ದಿನ), ಹೆಚ್ಚಿನ ಇಳುವರಿ ಮತ್ತು ಪಶು ಆಹಾರ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ.",
                "limitations": "ನೀರು ನಿಲ್ಲುವಿಕೆ ಮತ್ತು ಸೈನಿಕ ಹುಳು (Fall Armyworm) ನಿಗಾ ಅಗತ್ಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹13,000 – ₹20,000",
                "yield_note": "ಎಕರೆಗೆ 20 – 28 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "मक्का (Maize)",
                "short_desc": "तेजी से बढ़ने वाली बहु-मौसमी फसल जो अच्छी जल निकासी वाली दोमट मिट्टी में उच्च उपज देती है।",
                "season_label": "खरीफ / रबी / सिंचित जायद",
                "water_label": "मध्यम (घुटने की ऊँचाई और भुट्टे बनते समय सिंचाई जरूरी)",
                "soil_label": "अच्छी जल निकासी वाली दोमट/लाल/जलोढ़ मिट्टी (pH 5.8–7.5)",
                "climate_label": "गर्म जलवायु 18–34°C",
                "advantages": "100 दिन की छोटी अवधि, उच्च उपज और पोल्ट्री/स्टार्च उद्योग की मांग।",
                "limitations": "जलभराव के प्रति संवेदनशील; फॉल आर्मीवर्म कीट की निगरानी आवश्यक।",
                "cost_note": "₹13,000 – ₹20,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "20 – 28 क्विंटल/एकड़ संकर दाना (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "groundnut",
        "image": "images/inspecting_crops.jpg",
        "gallery": ["images/inspecting_crops.jpg", "images/green_farmland.jpg", "images/harvesting.jpg"],
        "seasons": ["Kharif", "Zaid"],
        "soils": ["Sandy Loam", "Red Loam"],
        "water_need": "Low",
        "ph_range": (6.0, 7.2),
        "n_range": (20, 50),
        "p_range": (40, 70),
        "k_range": (35, 65),
        "temp_range": (22, 35),
        "humidity_range": (50, 80),
        "rainfall_range": (450, 850),
        "duration_days": "105–125 days",
        "budget_per_acre": (14000, 21000),
        "ref_yield_qtl_acre": (7, 11),
        "good_after": ["ragi", "maize", "rice", "jowar", "Cereals"],
        "family": "Legume",
        "i18n": {
            "en": {
                "name": "Groundnut (Peanut)",
                "short_desc": "Nitrogen-fixing oilseed crop ideal for sandy loam and red soils with light-to-medium moisture.",
                "season_label": "Kharif (June–July) & Summer",
                "water_label": "Low to Medium (pegging stage critical)",
                "soil_label": "Friable Sandy Loam, Red Loam (pH 6.0–7.2)",
                "climate_label": "Warm sunny 22–35°C",
                "advantages": "Fixes soil nitrogen for next cereal crop; strong oilseed market value.",
                "limitations": "Heavy clay hardens on drying and prevents pod digging; avoid aflatoxin by proper drying.",
                "cost_note": "₹14,000 – ₹21,000 per acre (seed kernel cost is notable)",
                "yield_note": "7 – 11 quintals/acre dry pods (ICAR-DGR reference range).",
            },
            "kn": {
                "name": "ಶೇಂಗಾ / ನೆಲಗಡಲೆ (Groundnut)",
                "short_desc": "ಮರಳು ಮಿಶ್ರಿತ ಮತ್ತು ಕೆಂಪು ಗೋಡು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಹಾಗೂ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಹೆಚ್ಚಿಸುವ ಎಣ್ಣೆಕಾಳು ಬೆಳೆ.",
                "season_label": "ಖಾರೀಫ್ ಮತ್ತು ಬೇಸಿಗೆ",
                "water_label": "ಕಡಿಮೆ ಯಿಂದ ಮಧ್ಯಮ",
                "soil_label": "ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು, ಕೆಂಪು ಮಣ್ಣು (pH 6.0–7.2)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಬಿಸಿಲು 22–35°C",
                "advantages": "ಮಣ್ಣಿನಲ್ಲಿ ಸಾರಜನಕ ಸ್ಥಿರೀಕರಿಸುತ್ತದೆ ಮತ್ತು ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಸಿಗುತ್ತದೆ.",
                "limitations": "ಗಟ್ಟಿ ಜೇಡಿ ಮಣ್ಣು ಕಾಯಿ ಕಟ್ಟಲು ಅಡ್ಡಿಯಾಗುತ್ತದೆ; ಕೀಳುವಾಗ ಹಾನಿ ತಪ್ಪಿಸಿ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹14,000 – ₹21,000",
                "yield_note": "ಎಕರೆಗೆ 7 – 11 ಕ್ವಿಂಟಾಲ್ ಒಣ ಶೇಂಗಾ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "मूंगफली (Groundnut)",
                "short_desc": "बलुई दोमट और लाल मिट्टी के लिए उपयुक्त, मिट्टी की उर्वरता बढ़ाने वाली प्रमुख तिलहन फसल।",
                "season_label": "खरीफ (जून–जुलाई) व जायद",
                "water_label": "कम से मध्यम (सूइयाँ बनते समय नमी जरूरी)",
                "soil_label": "भुरभुरी बलुई दोमट, लाल दोमट (pH 6.0–7.2)",
                "climate_label": "गर्म धूप वाली जलवायु 22–35°C",
                "advantages": "मिट्टी में नाइट्रोजन बढ़ाती है; अगली अनाज फसल के लिए लाभकारी।",
                "limitations": "कड़ी चिकनी मिट्टी में फलियां निकालना कठिन होता है; अच्छी सुखाई जरूरी।",
                "cost_note": "₹14,000 – ₹21,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "7 – 11 क्विंटल/एकड़ सूखी फली (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "chickpea",
        "image": "images/harvesting.jpg",
        "gallery": ["images/harvesting.jpg", "images/green_farmland.jpg", "images/inspecting_crops.jpg"],
        "seasons": ["Rabi"],
        "soils": ["Black Cotton", "Clay Loam", "Alluvial"],
        "water_need": "Low",
        "ph_range": (6.0, 8.0),
        "n_range": (15, 45),
        "p_range": (35, 65),
        "k_range": (25, 55),
        "temp_range": (15, 28),
        "humidity_range": (35, 70),
        "rainfall_range": (250, 600),
        "duration_days": "95–115 days",
        "budget_per_acre": (10000, 15000),
        "ref_yield_qtl_acre": (6, 9),
        "good_after": ["rice", "maize", "cotton", "jowar"],
        "family": "Legume",
        "i18n": {
            "en": {
                "name": "Chickpea (Bengal Gram)",
                "short_desc": "Low-water winter pulse ideal for residual soil moisture in black and loamy soils.",
                "season_label": "Rabi (Oct–Feb)",
                "water_label": "Low (1–2 light irrigations if dry)",
                "soil_label": "Black Cotton, Loam (pH 6.0–8.0)",
                "climate_label": "Cool dry winter 15–28°C",
                "advantages": "Very low water demand, enriches soil fertility, strong pulse price support.",
                "limitations": "Over-irrigation causes wilt and excessive vegetative growth; monitor pod borer.",
                "cost_note": "₹10,000 – ₹15,000 per acre (indicative)",
                "yield_note": "6 – 9 quintals/acre (ICAR-IIPR reference range).",
            },
            "kn": {
                "name": "ಕಡಲೆ (Bengal Gram / Chickpea)",
                "short_desc": "ಕಪ್ಪು ಮಣ್ಣಿನ ತೇವಾಂಶದಲ್ಲೇ ಕಡಿಮೆ ನೀರಿನಿಂದ ಬೆಳೆಯುವ ಲಾಭದಾಯಕ ರಬಿ ದ್ವಿದಳ ಧಾನ್ಯ.",
                "season_label": "ರಬಿ (ಅಕ್ಟೋಬರ್–ಫೆಬ್ರವರಿ)",
                "water_label": "ಕಡಿಮೆ (1–2 ಲಘು ನೀರಾವರಿ ಸಾಕು)",
                "soil_label": "ಕಪ್ಪು ಹತ್ತಿ ಮಣ್ಣು, ಗೋಡು ಮಣ್ಣು (pH 6.0–8.0)",
                "climate_label": "ತಂಪಾದ ಒಣ ಹವಾಮಾನ 15–28°C",
                "advantages": "ಅತ್ಯಂತ ಕಡಿಮೆ ನೀರಿನ ಬಳಕೆ ಮತ್ತು ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ವೃದ್ಧಿ.",
                "limitations": "ಹೆಚ್ಚು ನೀರು ನೀಡಿದರೆ ಸೊರಗು ರೋಗ ಬರಬಹುದು; ಕಾಯಿ ಕೊರೆಯುವ ಹುಳು ಗಮನಿಸಿ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹10,000 – ₹15,000",
                "yield_note": "ಎಕರೆಗೆ 6 – 9 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "चना (Bengal Gram)",
                "short_desc": "कम सिंचाई में काली और दोमट मिट्टी की बची नमी पर उगने वाली लाभकारी रबी दलहन फसल।",
                "season_label": "रबी (अक्टूबर–फरवरी)",
                "water_label": "कम (1–2 हल्की सिंचाई पर्याप्त)",
                "soil_label": "काली मिट्टी, दोमट मिट्टी (pH 6.0–8.0)",
                "climate_label": "ठंडी शुष्क जलवायु 15–28°C",
                "advantages": "बहुत कम पानी की जरूरत, मिट्टी की उर्वरता बढ़ाता है, अच्छा दलहन भाव।",
                "limitations": "अधिक सिंचाई से उकठा रोग लग सकता है; फली छेदक कीट से बचाव जरूरी।",
                "cost_note": "₹10,000 – ₹15,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "6 – 9 क्विंटल/एकड़ (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "pigeonpea",
        "image": "images/green_farmland.jpg",
        "gallery": ["images/green_farmland.jpg", "images/inspecting_crops.jpg", "images/harvesting.jpg"],
        "seasons": ["Kharif"],
        "soils": ["Red Loam", "Black Cotton", "Sandy Loam"],
        "water_need": "Low",
        "ph_range": (5.5, 7.8),
        "n_range": (20, 45),
        "p_range": (35, 65),
        "k_range": (25, 55),
        "temp_range": (20, 36),
        "humidity_range": (45, 80),
        "rainfall_range": (500, 950),
        "duration_days": "150–180 days",
        "budget_per_acre": (11000, 17000),
        "ref_yield_qtl_acre": (6, 9),
        "good_after": ["ragi", "jowar", "maize", "cotton"],
        "family": "Legume",
        "i18n": {
            "en": {
                "name": "Pigeon Pea (Tur / Red Gram)",
                "short_desc": "Deep-rooted drought-hardy Kharif pulse suitable for intercropping and dryland black/red soils.",
                "season_label": "Kharif (June–Dec)",
                "water_label": "Low to Medium",
                "soil_label": "Red Loam, Black Cotton (pH 5.5–7.8)",
                "climate_label": "Warm tropical 20–36°C",
                "advantages": "Deep taproot survives dry spells; enriches topsoil; great intercrop with millets/groundnut.",
                "limitations": "Longer crop duration (5–6 months); pod borer management at flowering is essential.",
                "cost_note": "₹11,000 – ₹17,000 per acre (indicative)",
                "yield_note": "6 – 9 quintals/acre sole crop (ICAR-IIPR reference range).",
            },
            "kn": {
                "name": "ತೊಗರಿ (Tur / Pigeon Pea)",
                "short_desc": "ಒಣಭೂಮಿ ಕೆಂಪು ಮತ್ತು ಕಪ್ಪು ಮಣ್ಣಿಗೆ ಹಾಗೂ ಮಿಶ್ರ ಬೆಳೆಗೆ ಅತ್ಯುತ್ತಮ ಬರ ಸಹಿಷ್ಣು ದ್ವಿದಳ ಧಾನ್ಯ.",
                "season_label": "ಖಾರೀಫ್ (ಜೂನ್–ಡಿಸೆಂಬರ್)",
                "water_label": "ಕಡಿಮೆ ಯಿಂದ ಮಧ್ಯಮ",
                "soil_label": "ಕೆಂಪು ಮಣ್ಣು, ಕಪ್ಪು ಮಣ್ಣು (pH 5.5–7.8)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಹವಾಮಾನ 20–36°C",
                "advantages": "ಆಳವಾದ ಬೇರು ಬರ ತಡೆದುಕೊಳ್ಳುತ್ತದೆ ಮತ್ತು ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಹೆಚ್ಚಿಸುತ್ತದೆ.",
                "limitations": "ಬೆಳೆ ಅವಧಿ ಹೆಚ್ಚು (5–6 ತಿಂಗಳು); ಹೂವಿನ ಹಂತದಲ್ಲಿ ಕಾಯಿ ಕೊರೆಯುವ ಹುಳು ನಿಯಂತ್ರಣ ಮುಖ್ಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹11,000 – ₹17,000",
                "yield_note": "ಎಕರೆಗೆ 6 – 9 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "अरहर / तूर (Pigeon Pea)",
                "short_desc": "गहरी जड़ वाली सूखा-सहिष्णु खरीफ दलहन फसल, अंतरफसली खेती के लिए बेहतरीन।",
                "season_label": "खरीफ (जून–दिसंबर)",
                "water_label": "कम से मध्यम",
                "soil_label": "लाल दोमट, काली मिट्टी (pH 5.5–7.8)",
                "climate_label": "गर्म जलवायु 20–36°C",
                "advantages": "सूखे में भी टिकी रहती है, मिट्टी सुधारती है, ज्वार/मूंगफली के साथ सह-फसल संभव।",
                "limitations": "लंबी अवधि (5–6 महीने); फूल आने पर फली छेदक कीट से सुरक्षा आवश्यक।",
                "cost_note": "₹11,000 – ₹17,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "6 – 9 क्विंटल/एकड़ (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "cotton",
        "image": "images/harvesting.jpg",
        "gallery": ["images/harvesting.jpg", "images/inspecting_crops.jpg", "images/irrigation.jpg"],
        "seasons": ["Kharif"],
        "soils": ["Black Cotton", "Alluvial", "Clay Loam"],
        "water_need": "Medium",
        "ph_range": (6.0, 8.2),
        "n_range": (70, 120),
        "p_range": (35, 65),
        "k_range": (40, 75),
        "temp_range": (21, 37),
        "humidity_range": (45, 75),
        "rainfall_range": (550, 1000),
        "duration_days": "150–175 days",
        "budget_per_acre": (18000, 27000),
        "ref_yield_qtl_acre": (8, 13),
        "good_after": ["chickpea", "groundnut", "jowar"],
        "family": "Fibre",
        "i18n": {
            "en": {
                "name": "Cotton",
                "short_desc": "Major commercial fibre crop suited to deep moisture-retentive black cotton soils.",
                "season_label": "Kharif (May–Nov)",
                "water_label": "Medium (critical at flowering & boll formation)",
                "soil_label": "Black Cotton Soil, Deep Loam (pH 6.0–8.2)",
                "climate_label": "Warm sunny 21–37°C",
                "advantages": "Strong commercial cash crop in black soil belts; drought-tolerant once established.",
                "limitations": "High picking labour cost and pink bollworm monitoring requirements.",
                "cost_note": "₹18,000 – ₹27,000 per acre (indicative)",
                "yield_note": "8 – 13 quintals/acre seed cotton (ICAR-CICR reference range).",
            },
            "kn": {
                "name": "ಹತ್ತಿ (Cotton)",
                "short_desc": "ತೇವಾಂಶ ಹಿಡಿದಿಡುವ ಕಪ್ಪು ಎರೆ ಮಣ್ಣಿಗೆ ಅತ್ಯಂತ ಸೂಕ್ತವಾದ ಪ್ರಮುಖ ವಾಣಿಜ್ಯ ಬೆಳೆ.",
                "season_label": "ಖಾರೀಫ್ (ಮೇ–ನವೆಂಬರ್)",
                "water_label": "ಮಧ್ಯಮ (ಹೂವು ಮತ್ತು ಕಾಯಿ ಹಂತದಲ್ಲಿ ನೀರು ಅಗತ್ಯ)",
                "soil_label": "ಕಪ್ಪು ಹತ್ತಿ ಮಣ್ಣು (pH 6.0–8.2)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಮತ್ತು ಬಿಸಿಲಿನ 21–37°C",
                "advantages": "ಕಪ್ಪು ಮಣ್ಣು ಪ್ರದೇಶದಲ್ಲಿ ಉತ್ತಮ ವಾಣಿಜ್ಯ ಆದಾಯ.",
                "limitations": "ಹತ್ತಿ ಬಿಡಿಸುವ ಕೂಲಿ ಖರ್ಚು ಹೆಚ್ಚು ಹಾಗೂ ಗುಲಾಬಿ ಕಾಯಿಕೊರಕ ಹುಳು ನಿಗಾ ಅಗತ್ಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹18,000 – ₹27,000",
                "yield_note": "ಎಕರೆಗೆ 8 – 13 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "कपास (Cotton)",
                "short_desc": "गहरी नमी धारण करने वाली काली मिट्टी (रेगुर) के लिए प्रमुख व्यावसायिक रेशा फसल।",
                "season_label": "खरीफ (मई–नवंबर)",
                "water_label": "मध्यम (फूल व टिंडे बनते समय सिंचाई महत्वपूर्ण)",
                "soil_label": "काली मिट्टी, गहरी दोमट (pH 6.0–8.2)",
                "climate_label": "गर्म और धूप वाली जलवायु 21–37°C",
                "advantages": "काली मिट्टी क्षेत्रों में मजबूत नकदी फसल।",
                "limitations": "चुगाई मजदूरी अधिक और गुलाबी सुंडी (Pink Bollworm) प्रबंधन आवश्यक।",
                "cost_note": "₹18,000 – ₹27,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "8 – 13 क्विंटल/एकड़ कपास (ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "sugarcane",
        "image": "images/irrigation.jpg",
        "gallery": ["images/irrigation.jpg", "images/green_farmland.jpg", "images/harvesting.jpg"],
        "seasons": ["Annual", "Kharif", "Rabi"],
        "soils": ["Alluvial", "Clay Loam", "Black Cotton", "Red Loam"],
        "water_need": "High",
        "ph_range": (6.0, 7.8),
        "n_range": (110, 180),
        "p_range": (50, 85),
        "k_range": (50, 90),
        "temp_range": (20, 36),
        "humidity_range": (55, 85),
        "rainfall_range": (1000, 1800),
        "duration_days": "300–365 days",
        "budget_per_acre": (35000, 55000),
        "ref_yield_qtl_acre": (350, 480),
        "good_after": ["groundnut", "chickpea", "rice"],
        "family": "Cash Crop",
        "i18n": {
            "en": {
                "name": "Sugarcane",
                "short_desc": "Annual high-biomass cash crop for farmers with assured canal/drip irrigation and higher investment capacity.",
                "season_label": "Annual (10–12 months; Adsali / Eksali)",
                "water_label": "High (assured irrigation or drip strongly recommended)",
                "soil_label": "Deep Alluvial, Clay Loam, Black Soil (pH 6.0–7.8)",
                "climate_label": "Warm tropical 20–36°C",
                "advantages": "Assured sugar-mill procurement in factory belts; ratoon crop saves next-year planting cost.",
                "limitations": "12-month land lock-in, high water & capital requirement.",
                "cost_note": "₹35,000 – ₹55,000 per acre (indicative)",
                "yield_note": "35 – 48 tonnes/acre (350–480 qtl/acre, ICAR-SBI reference range).",
            },
            "kn": {
                "name": "ಕಬ್ಬು (Sugarcane)",
                "short_desc": "ಖಚಿತ ನೀರಾವರಿ ಮತ್ತು ಹೆಚ್ಚಿನ ಬಂಡವಾಳ ಸಾಮರ್ಥ್ಯವಿರುವ ರೈತರಿಗೆ ಸೂಕ್ತವಾದ ವಾರ್ಷಿಕ ವಾಣಿಜ್ಯ ಬೆಳೆ.",
                "season_label": "ವಾರ್ಷಿಕ (10–12 ತಿಂಗಳು)",
                "water_label": "ಹೆಚ್ಚು (ಕಾಲುವೆ ಅಥವಾ ಹನಿ ನೀರಾವರಿ ಸೂಕ್ತ)",
                "soil_label": "ಆಳವಾದ ಮೆಕ್ಕಲು, ಕಪ್ಪು ಮತ್ತು ಕೆಂಪು ಗೋಡು ಮಣ್ಣು (pH 6.0–7.8)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಹವಾಮಾನ 20–36°C",
                "advantages": "ಸಕ್ಕರೆ ಕಾರ್ಖಾನೆ ಖರೀದಿ ಸೌಲಭ್ಯ ಮತ್ತು ಕುಳೆ ಬೆಳೆಯಿಂದ ಮುಂದಿನ ವರ್ಷ ಖರ್ಚು ಕಡಿಮೆ.",
                "limitations": "ಒಂದು ವರ್ಷ ಜಮೀನು ಒಂದೇ ಬೆಳೆಗೆ ಮೀಸಲು ಮತ್ತು ಹೆಚ್ಚು ನೀರು/ಬಂಡವಾಳ ಬೇಕು.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹35,000 – ₹55,000",
                "yield_note": "ಎಕರೆಗೆ 35 – 48 ಟನ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "गन्ना (Sugarcane)",
                "short_desc": "सुनिश्चित सिंचाई और अधिक निवेश क्षमता वाले किसानों के लिए प्रमुख वार्षिक नकदी फसल।",
                "season_label": "वार्षिक (10–12 महीने)",
                "water_label": "अधिक (नहर या ड्रिप सिंचाई अनुशंसित)",
                "soil_label": "गहरी जलोढ़, दोमट और काली मिट्टी (pH 6.0–7.8)",
                "climate_label": "गर्म जलवायु 20–36°C",
                "advantages": "चीनी मिलों में बिक्री की सुविधा; पेड़ी फसल से अगले वर्ष लागत बचती है।",
                "limitations": "12 महीने की लंबी अवधि तथा अधिक पानी व पूंजी की आवश्यकता।",
                "cost_note": "₹35,000 – ₹55,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "35 – 48 टन/एकड़ (350–480 क्विंटल, ICAR संदर्भ)।",
            },
        },
    },
    {
        "id": "tomato",
        "image": "images/vegetable_farming.jpg",
        "gallery": ["images/vegetable_farming.jpg", "images/irrigation.jpg", "images/inspecting_crops.jpg"],
        "seasons": ["Kharif", "Rabi", "Zaid"],
        "soils": ["Red Loam", "Sandy Loam", "Alluvial"],
        "water_need": "Medium",
        "ph_range": (6.0, 7.2),
        "n_range": (80, 130),
        "p_range": (50, 85),
        "k_range": (60, 100),
        "temp_range": (18, 30),
        "humidity_range": (50, 78),
        "rainfall_range": (450, 850),
        "duration_days": "90–115 days",
        "budget_per_acre": (28000, 48000),
        "ref_yield_qtl_acre": (120, 200),
        "good_after": ["ragi", "maize", "wheat", "groundnut"],
        "family": "Vegetable",
        "i18n": {
            "en": {
                "name": "Tomato",
                "short_desc": "High-value vegetable crop suitable for borewell/drip-irrigated loamy farms near market connectivity.",
                "season_label": "All 3 seasons (best in mild temperatures)",
                "water_label": "Medium (drip irrigation + mulching ideal)",
                "soil_label": "Well-drained Red Loam, Sandy Loam (pH 6.0–7.2)",
                "climate_label": "Mild 18–30°C",
                "advantages": "High revenue potential per acre and quick cash returns within 75–110 days.",
                "limitations": "Price volatility in mandis, perishable harvest, and high pest/blight sensitivity.",
                "cost_note": "₹28,000 – ₹48,000 per acre (higher with staking & mulch)",
                "yield_note": "120 – 200 quintals/acre hybrid (ICAR-IIHR reference range).",
            },
            "kn": {
                "name": "ಟೊಮ್ಯಾಟೋ (Tomato)",
                "short_desc": "ಹನಿ ನೀರಾವರಿ ಮತ್ತು ಹತ್ತಿರದ ಮಾರುಕಟ್ಟೆ ಸಂಪರ್ಕವಿರುವ ಗೋಡು ಮಣ್ಣು ಜಮೀನುಗಳಿಗೆ ಅಧಿಕ ಆದಾಯದ ತರಕಾರಿ ಬೆಳೆ.",
                "season_label": "ಮೂರು ಹಂಗಾಮುಗಳು (ಹಿತವಾದ ತಾಪಮಾನದಲ್ಲಿ ಉತ್ತಮ)",
                "water_label": "ಮಧ್ಯಮ (ಹನಿ ನೀರಾವರಿ ಮತ್ತು ಮಲ್ಚಿಂಗ್ ಉತ್ತಮ)",
                "soil_label": "ಕೆಂಪು ಗೋಡು, ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು (pH 6.0–7.2)",
                "climate_label": "ಹಿತವಾದ 18–30°C",
                "advantages": "ಕಡಿಮೆ ಅವಧಿಯಲ್ಲಿ ಹೆಚ್ಚಿನ ಆದಾಯದ ಸಾಧ್ಯತೆ.",
                "limitations": "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಏರಿಳಿತ, ಬೇಗ ಹಾಳಾಗುವ ಗುಣ ಮತ್ತು ಅಂಗಮಾರಿ ರೋಗದ ಅಪಾಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹28,000 – ₹48,000",
                "yield_note": "ಎಕರೆಗೆ 120 – 200 ಕ್ವಿಂಟಾಲ್ ಹೈಬ್ರಿಡ್ (IIHR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "टमाटर (Tomato)",
                "short_desc": "बोरवेल/ड्रिप सिंचाई और अच्छी मंडी पहुंच वाली दोमट भूमि के लिए उच्च आय वाली सब्जी फसल।",
                "season_label": "तीनों मौसम (हल्के तापमान में सर्वोत्तम)",
                "water_label": "मध्यम (ड्रिप सिंचाई व मल्चिंग सर्वोत्तम)",
                "soil_label": "जल निकासी वाली लाल/बलुई दोमट (pH 6.0–7.2)",
                "climate_label": "हल्की जलवायु 18–30°C",
                "advantages": "75–110 दिनों में त्वरित नकद आमदनी और उच्च प्रति-एकड़ आय क्षमता।",
                "limitations": "मंडी भाव में उतार-चढ़ाव, जल्दी खराब होने वाली उपज और झुलसा रोग की संवेदनशीलता।",
                "cost_note": "₹28,000 – ₹48,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "120 – 200 क्विंटल/एकड़ संकर (ICAR-IIHR संदर्भ)।",
            },
        },
    },
    {
        "id": "onion",
        "image": "images/vegetable_farming.jpg",
        "gallery": ["images/vegetable_farming.jpg", "images/green_farmland.jpg", "images/harvesting.jpg"],
        "seasons": ["Rabi", "Kharif"],
        "soils": ["Alluvial", "Red Loam", "Sandy Loam"],
        "water_need": "Medium",
        "ph_range": (6.0, 7.5),
        "n_range": (70, 110),
        "p_range": (45, 75),
        "k_range": (55, 90),
        "temp_range": (15, 30),
        "humidity_range": (45, 75),
        "rainfall_range": (400, 750),
        "duration_days": "110–130 days",
        "budget_per_acre": (22000, 34000),
        "ref_yield_qtl_acre": (80, 120),
        "good_after": ["ragi", "maize", "groundnut"],
        "family": "Vegetable",
        "i18n": {
            "en": {
                "name": "Onion",
                "short_desc": "Commercial bulb vegetable suited to well-drained friable loams with controlled frequent light irrigation.",
                "season_label": "Rabi (best storage) & Kharif",
                "water_label": "Medium (light frequent irrigation; stop 15 days before harvest)",
                "soil_label": "Friable Alluvial, Red Loam (pH 6.0–7.5)",
                "climate_label": "Mild 15–30°C",
                "advantages": "Rabi bulbs store well for 4–5 months allowing better price timing.",
                "limitations": "Heavy rain near maturity causes bulb rot; sensitive to thrips and purple blotch.",
                "cost_note": "₹22,000 – ₹34,000 per acre (indicative)",
                "yield_note": "80 – 120 quintals/acre (ICAR-DOGR reference range).",
            },
            "kn": {
                "name": "ಈರುಳ್ಳಿ (Onion)",
                "short_desc": "ಚೆನ್ನಾಗಿ ನೀರು ಬಸಿದು ಹೋಗುವ ಗೋಡು ಮಣ್ಣು ಮತ್ತು ನಿಯಂತ್ರಿತ ನೀರಾವರಿಗೆ ಸೂಕ್ತವಾದ ವಾಣಿಜ್ಯ ಬೆಳೆ.",
                "season_label": "ರಬಿ (ಉತ್ತಮ ಸಂಗ್ರಹಣೆ) ಮತ್ತು ಖಾರೀಫ್",
                "water_label": "ಮಧ್ಯಮ (ಲಘು ಮತ್ತು ನಿಯಮಿತ ನೀರಾವರಿ)",
                "soil_label": "ಮೆಕ್ಕಲು ಮಣ್ಣು, ಕೆಂಪು ಗೋಡು (pH 6.0–7.5)",
                "climate_label": "ಹಿತವಾದ 15–30°C",
                "advantages": "ರಬಿ ಈರುಳ್ಳಿಯನ್ನು 4–5 ತಿಂಗಳು ಸಂಗ್ರಹಿಸಿ ಉತ್ತಮ ಬೆಲೆಗೆ ಮಾರಾಟ ಮಾಡಬಹುದು.",
                "limitations": "ಕೊಯ್ಲು ಸಮಯದಲ್ಲಿ ಹೆಚ್ಚು ಮಳೆಯಾದರೆ ಕೊಳೆಯುವ ಅಪಾಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹22,000 – ₹34,000",
                "yield_note": "ಎಕರೆಗೆ 80 – 120 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "प्याज (Onion)",
                "short_desc": "भुरभुरी दोमट मिट्टी और हल्की नियमित सिंचाई में उगने वाली प्रमुख व्यावसायिक कंद फसल।",
                "season_label": "रबी (बेहतर भंडारण) व खरीफ",
                "water_label": "मध्यम (हल्की सिंचाई; कटाई से 15 दिन पहले बंद)",
                "soil_label": "भुरभुरी जलोढ़, लाल दोमट (pH 6.0–7.5)",
                "climate_label": "हल्की जलवायु 15–30°C",
                "advantages": "रबी प्याज 4–5 महीने तक सुरक्षित भंडारित किया जा सकता है।",
                "limitations": "कटाई के समय भारी बारिश से सड़न की समस्या; थ्रिप्स व बैंगनी धब्बा रोग का ध्यान रखें।",
                "cost_note": "₹22,000 – ₹34,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "80 – 120 क्विंटल/एकड़ (ICAR-DOGR संदर्भ)।",
            },
        },
    },
    {
        "id": "mustard",
        "image": "images/wheat_field.jpg",
        "gallery": ["images/wheat_field.jpg", "images/green_farmland.jpg", "images/harvesting.jpg"],
        "seasons": ["Rabi"],
        "soils": ["Alluvial", "Sandy Loam", "Clay Loam"],
        "water_need": "Low",
        "ph_range": (6.0, 7.8),
        "n_range": (50, 90),
        "p_range": (30, 55),
        "k_range": (25, 50),
        "temp_range": (12, 26),
        "humidity_range": (40, 75),
        "rainfall_range": (250, 550),
        "duration_days": "110–130 days",
        "budget_per_acre": (9000, 14000),
        "ref_yield_qtl_acre": (6, 9),
        "good_after": ["rice", "maize", "groundnut"],
        "family": "Oilseed",
        "i18n": {
            "en": {
                "name": "Mustard (Rapeseed)",
                "short_desc": "Low-input cool-season oilseed ideal for limited irrigation farms in Rabi.",
                "season_label": "Rabi (Oct–Feb)",
                "water_label": "Low (2 irrigations at branching & pod filling)",
                "soil_label": "Alluvial, Sandy Loam (pH 6.0–7.8)",
                "climate_label": "Cool dry winter 12–26°C",
                "advantages": "Low cultivation cost, minimal irrigation, strong edible-oil market.",
                "limitations": "Aphid attack during cloudy winter weather requires timely monitoring.",
                "cost_note": "₹9,000 – ₹14,000 per acre (indicative)",
                "yield_note": "6 – 9 quintals/acre (ICAR-DRMR reference range).",
            },
            "kn": {
                "name": "ಸಾಸಿವೆ (Mustard)",
                "short_desc": "ಕಡಿಮೆ ನೀರು ಮತ್ತು ಕಡಿಮೆ ಖರ್ಚಿನಲ್ಲಿ ಬೆಳೆಯಬಹುದಾದ ಚಳಿಗಾಲದ ಎಣ್ಣೆಕಾಳು ಬೆಳೆ.",
                "season_label": "ರಬಿ (ಅಕ್ಟೋಬರ್–ಫೆಬ್ರವರಿ)",
                "water_label": "ಕಡಿಮೆ (2 ನೀರಾವರಿ ಸಾಕು)",
                "soil_label": "ಮೆಕ್ಕಲು ಮಣ್ಣು, ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು (pH 6.0–7.8)",
                "climate_label": "ತಂಪಾದ ಚಳಿಗಾಲ 12–26°C",
                "advantages": "ಕಡಿಮೆ ಖರ್ಚು ಮತ್ತು ಖಾದ್ಯ ತೈಲ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಸ್ಥಿರ ಬೇಡಿಕೆ.",
                "limitations": "ಮೋಡ ಕವಿದ ಚಳಿಗಾಲದಲ್ಲಿ ಹೇನು ಬಾಧೆ ಕಾಣಿಸಬಹುದು.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹9,000 – ₹14,000",
                "yield_note": "ಎಕರೆಗೆ 6 – 9 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "सरसों (Mustard)",
                "short_desc": "सीमित सिंचाई वाले किसानों के लिए कम लागत वाली रबी की प्रमुख तिलहन फसल।",
                "season_label": "रबी (अक्टूबर–फरवरी)",
                "water_label": "कम (शाखाएं और फलियां बनते समय 2 सिंचाई)",
                "soil_label": "जलोढ़, बलुई दोमट (pH 6.0–7.8)",
                "climate_label": "ठंडी शुष्क जलवायु 12–26°C",
                "advantages": "कम खेती लागत, कम पानी और खाद्य तेल की मजबूत मांग।",
                "limitations": "बादल भरे मौसम में माहू (चेपा) कीट की निगरानी जरूरी।",
                "cost_note": "₹9,000 – ₹14,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "6 – 9 क्विंटल/एकड़ (ICAR-DRMR संदर्भ)।",
            },
        },
    },
    {
        "id": "jowar",
        "image": "images/green_farmland.jpg",
        "gallery": ["images/green_farmland.jpg", "images/harvesting.jpg", "images/inspecting_crops.jpg"],
        "seasons": ["Kharif", "Rabi"],
        "soils": ["Black Cotton", "Red Loam", "Sandy Loam"],
        "water_need": "Low",
        "ph_range": (5.5, 8.2),
        "n_range": (45, 90),
        "p_range": (25, 55),
        "k_range": (25, 55),
        "temp_range": (20, 36),
        "humidity_range": (40, 78),
        "rainfall_range": (350, 800),
        "duration_days": "105–125 days",
        "budget_per_acre": (9500, 15000),
        "ref_yield_qtl_acre": (8, 13),
        "good_after": ["chickpea", "groundnut", "pigeonpea", "cotton"],
        "family": "Millet",
        "i18n": {
            "en": {
                "name": "Jowar (Sorghum)",
                "short_desc": "Hardy dryland cereal/millet valued for both grain and nutritious cattle fodder.",
                "season_label": "Kharif & Rabi (rain-fed black soil belt)",
                "water_label": "Low",
                "soil_label": "Black Cotton, Red Loam (pH 5.5–8.2)",
                "climate_label": "Warm dry-to-moderate 20–36°C",
                "advantages": "High drought resilience, dual grain + fodder income, low fertiliser demand.",
                "limitations": "Shoot fly if sown late and grain mould in late Kharif rains.",
                "cost_note": "₹9,500 – ₹15,000 per acre (indicative)",
                "yield_note": "8 – 13 quintals/acre grain + dry fodder (ICAR-IIMR reference range).",
            },
            "kn": {
                "name": "ಜೋಳ (Jowar / Sorghum)",
                "short_desc": "ಒಣಭೂಮಿ ಕಪ್ಪು ಮತ್ತು ಕೆಂಪು ಮಣ್ಣಿಗೆ ಹಾಗೂ ಧಾನ್ಯ ಮತ್ತು ಮೇವು ಎರಡಕ್ಕೂ ಉಪಯುಕ್ತವಾದ ಬರ ಸಹಿಷ್ಣು ಬೆಳೆ.",
                "season_label": "ಖಾರೀಫ್ ಮತ್ತು ರಬಿ",
                "water_label": "ಕಡಿಮೆ",
                "soil_label": "ಕಪ್ಪು ಮಣ್ಣು, ಕೆಂಪು ಗೋಡು (pH 5.5–8.2)",
                "climate_label": "ಬೆಚ್ಚಗಿನ ಹವಾಮಾನ 20–36°C",
                "advantages": "ಬರ ಸಹಿಷ್ಣುತೆ, ಧಾನ್ಯದೊಂದಿಗೆ ಉತ್ತಮ ಮೇವು ಮತ್ತು ಕಡಿಮೆ ಖರ್ಚು.",
                "limitations": "ತಡವಾಗಿ ಬಿತ್ತಿದರೆ ಸುಳಿ ನೊಣ ಬಾಧೆ ಕಾಣಿಸಬಹುದು.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹9,500 – ₹15,000",
                "yield_note": "ಎಕರೆಗೆ 8 – 13 ಕ್ವಿಂಟಾಲ್ (ICAR ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "ज्वार (Sorghum)",
                "short_desc": "दाने और पौष्टिक पशु चारे दोनों के लिए उपयुक्त सूखा-सहिष्णु शुष्क भूमि फसल।",
                "season_label": "खरीफ और रबी",
                "water_label": "कम",
                "soil_label": "काली मिट्टी, लाल दोमट (pH 5.5–8.2)",
                "climate_label": "गर्म शुष्क जलवायु 20–36°C",
                "advantages": "कम पानी में टिकाऊ, अनाज व चारे से दोहरा लाभ, कम लागत।",
                "limitations": "देरी से बुवाई पर शूट फ्लाई कीट का खतरा।",
                "cost_note": "₹9,500 – ₹15,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "8 – 13 क्विंटल/एकड़ (ICAR-IIMR संदर्भ)।",
            },
        },
    },
    {
        "id": "potato",
        "image": "images/vegetable_farming.jpg",
        "gallery": ["images/vegetable_farming.jpg", "images/irrigation.jpg", "images/harvesting.jpg"],
        "seasons": ["Rabi"],
        "soils": ["Sandy Loam", "Alluvial"],
        "water_need": "Medium",
        "ph_range": (5.5, 6.8),
        "n_range": (90, 140),
        "p_range": (55, 85),
        "k_range": (80, 130),
        "temp_range": (14, 24),
        "humidity_range": (55, 85),
        "rainfall_range": (300, 650),
        "duration_days": "90–110 days",
        "budget_per_acre": (30000, 45000),
        "ref_yield_qtl_acre": (90, 130),
        "good_after": ["maize", "rice", "groundnut"],
        "family": "Vegetable",
        "i18n": {
            "en": {
                "name": "Potato",
                "short_desc": "High-yielding cool-season tuber crop for loose, well-drained sandy loam soils with assured irrigation.",
                "season_label": "Rabi (Oct–Feb)",
                "water_label": "Medium (regular light irrigation; no waterlogging)",
                "soil_label": "Loose Sandy Loam, Alluvial (pH 5.5–6.8)",
                "climate_label": "Cool 14–24°C",
                "advantages": "High tonnage yield in 90–100 days; good cold-storage marketability.",
                "limitations": "High seed-tuber cost and late-blight vigilance needed in humid winters.",
                "cost_note": "₹30,000 – ₹45,000 per acre (indicative)",
                "yield_note": "90 – 130 quintals/acre (ICAR-CPRI reference range).",
            },
            "kn": {
                "name": "ಆಲೂಗಡ್ಡೆ (Potato)",
                "short_desc": "ತಂಪಾದ ರಬಿ ಹಂಗಾಮು ಮತ್ತು ಸಡಿಲವಾದ ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು ಮಣ್ಣಿಗೆ ಸೂಕ್ತವಾದ ಅಧಿಕ ಇಳುವರಿ ಬೆಳೆ.",
                "season_label": "ರಬಿ (ಅಕ್ಟೋಬರ್–ಫೆಬ್ರವರಿ)",
                "water_label": "ಮಧ್ಯಮ (ನಿಯಮಿತ ಲಘು ನೀರಾವರಿ)",
                "soil_label": "ಸಡಿಲ ಮರಳು ಮಿಶ್ರಿತ ಗೋಡು, ಮೆಕ್ಕಲು (pH 5.5–6.8)",
                "climate_label": "ತಂಪಾದ 14–24°C",
                "advantages": "90–100 ದಿನಗಳಲ್ಲಿ ಅಧಿಕ ಇಳುವರಿ ಮತ್ತು ಶೀತಲ ಗೃಹ ಸಂಗ್ರಹಣೆ ಸೌಲಭ್ಯ.",
                "limitations": "ಬಿತ್ತನೆ ಆಲೂಗಡ್ಡೆ ವೆಚ್ಚ ಹೆಚ್ಚು ಮತ್ತು ಅಂಗಮಾರಿ ರೋಗ ನಿಗಾ ಅಗತ್ಯ.",
                "cost_note": "ಎಕರೆಗೆ ಅಂದಾಜು ₹30,000 – ₹45,000",
                "yield_note": "ಎಕರೆಗೆ 90 – 130 ಕ್ವಿಂಟಾಲ್ (CPRI ಉಲ್ಲೇಖ).",
            },
            "hi": {
                "name": "आलू (Potato)",
                "short_desc": "भुरभुरी बलुई दोमट मिट्टी और ठंडे मौसम के लिए उच्च उत्पादन देने वाली कंद फसल।",
                "season_label": "रबी (अक्टूबर–फरवरी)",
                "water_label": "मध्यम (नियमित हल्की सिंचाई; जलभराव न हो)",
                "soil_label": "भुरभुरी बलुई दोमट, जलोढ़ (pH 5.5–6.8)",
                "climate_label": "ठंडी जलवायु 14–24°C",
                "advantages": "90–100 दिन में उच्च पैदावार और कोल्ड स्टोरेज की सुविधा।",
                "limitations": "बीज कंद की लागत अधिक और पछेती झुलसा रोग की निगरानी जरूरी।",
                "cost_note": "₹30,000 – ₹45,000 प्रति एकड़ (अनुमानित)",
                "yield_note": "90 – 130 क्विंटल/एकड़ (ICAR-CPRI संदर्भ)।",
            },
        },
    },
]

CROP_BY_ID = {c["id"]: c for c in CROPS}


def _default_crop_details(crop: dict, lang: str) -> dict:
    """Generate complete 17-section crop details for crops using localized fields + structured agronomy."""
    info = crop["i18n"].get(lang, crop["i18n"]["en"])
    if "details" in info:
        return info["details"]

    ph_lo, ph_hi = crop["ph_range"]
    t_lo, t_hi = crop["temp_range"]
    if lang == "kn":
        return {
            "intro": f"{info['name']} — {info['short_desc']}",
            "soil": f"{info['soil_label']} (ಸೂಕ್ತ pH: {ph_lo}–{ph_hi}). ಮಣ್ಣು ಪರೀಕ್ಷೆಯ ಪ್ರಕಾರ ಸಾವಯವ ಗೊಬ್ಬರ ಸೇರಿಸಿ.",
            "climate": f"{info['climate_label']}; ತಾಪಮಾನ {t_lo}°C – {t_hi}°C ನಡುವೆ ಉತ್ತಮ ಬೆಳವಣಿಗೆ.",
            "season": info["season_label"],
            "seed": "ಪ್ರಮಾಣೀಕೃತ ಹಾಗೂ ರೋಗ ನಿರೋಧಕ ತಳಿಗಳ ಬೀಜಗಳನ್ನು Raitha Samparka Kendra ಅಥವಾ ಅಧಿಕೃತ ಕೇಂದ್ರಗಳಿಂದ ಪಡೆಯಿರಿ.",
            "land_prep": "2–3 ಬಾರಿ ಆಳವಾಗಿ ಉಳುಮೆ ಮಾಡಿ ಕಳೆಗಳನ್ನು ತೆಗೆದು ಎಕರೆಗೆ 4–5 ಟನ್ ಕಾಂಪೋಸ್ಟ್ / ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಮಿಶ್ರಣ ಮಾಡಿ.",
            "sowing": "ಶಿಫಾರಸು ಮಾಡಿದ ಸಾಲು ಮತ್ತು ಗಿಡದ ಅಂತರದಲ್ಲಿ ಸಮಾನವಾಗಿ ಬಿತ್ತನೆ/ನಾಟಿ ಮಾಡಿ.",
            "irrigation": f"ನೀರಿನ ಅಗತ್ಯ: {info['water_label']}. ಹೂವು ಮತ್ತು ಕಾಳು/ಫಲ ತುಂಬುವ ಹಂತಗಳಲ್ಲಿ ತೇವಾಂಶ ಕಾಪಾಡಿ.",
            "fertiliser": "ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಆಧಾರದಲ್ಲಿ ಸಾರಜನಕ, ರಂಜಕ ಮತ್ತು ಪೊಟ್ಯಾಶ್ ಸಮತೋಲನದಿಂದ ನೀಡಿ.",
            "stages": f"ಬೆಳವಣಿಗೆ ಅವಧಿ: {crop['duration_days']} — ಮೊಳಕೆ, ಸಸ್ಯಾಂಗ ಬೆಳವಣಿಗೆ, ಹೂವು ಬಿಡುವಿಕೆ, ಕಾಳು/ಫಲ ತುಂಬುವಿಕೆ ಮತ್ತು ಪಕ್ವತೆ.",
            "pests": "ಎಲೆ ಚುಕ್ಕೆ, ರಸ ಹೀರುವ ಕೀಟಗಳು ಮತ್ತು ಕಾಯಿ ಕೊರೆಯುವ ಹುಳುಗಳು ಹವಾಮಾನದ ಬದಲಾವಣೆಯಲ್ಲಿ ಕಾಣಿಸಬಹುದು.",
            "preventive": "ಬೆಳೆ ಪರಿಭ್ರಮಣೆ, ಸ್ವಚ್ಛ ಬದುಗಳು, ಹಳದಿ ಅಂಟು ಬಲೆಗಳು ಮತ್ತು ಅಗತ್ಯವಿದ್ದರೆ KVK ಸಲಹೆಯಂತೆ ಸುರಕ್ಷಿತ ಕ್ರಮ ಅನುಸರಿಸಿ.",
            "harvest": f"ಸರಾಸರಿ {crop['duration_days']} ಅವಧಿಯಲ್ಲಿ ಪಕ್ವ ಲಕ್ಷಣ ಕಂಡಾಗ ಕೊಯ್ಲು ಮಾಡಿ.",
            "storage": "ಉತ್ಪನ್ನವನ್ನು ಚೆನ್ನಾಗಿ ಒಣಗಿಸಿ, ತೇವಾಂಶರಹಿತ ಸ್ವಚ್ಛ ಗೋದಾಮು ಅಥವಾ ಗಾಳಿಯಾಡದ ಚೀಲಗಳಲ್ಲಿ ಸಂಗ್ರಹಿಸಿ.",
            "cost_info": info["cost_note"],
            "yield_info": info["yield_note"],
            "precautions": "ರಾಸಾಯನಿಕ ಸಿಂಪಡಣೆಗೆ ಮುನ್ನ ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿ ಅಥವಾ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (KVK) ಸಲಹೆಯನ್ನು ದೃಢೀಕರಿಸಿ.",
        }
    if lang == "hi":
        return {
            "intro": f"{info['name']} — {info['short_desc']}",
            "soil": f"{info['soil_label']} (उपयुक्त pH: {ph_lo}–{ph_hi}). जैविक खाद मिलाने से जल धारण क्षमता बढ़ती है।",
            "climate": f"{info['climate_label']}; {t_lo}°C – {t_hi}°C के बीच सर्वोत्तम वृद्धि।",
            "season": info["season_label"],
            "seed": "प्रमाणित एवं क्षेत्र-अनुकूल किस्मों के स्वस्थ बीज नजदीकी कृषि केंद्र से प्राप्त करें।",
            "land_prep": "2–3 बार गहरी जुताई कर खरपतवार साफ करें और 4–5 टन/एकड़ सड़ी गोबर खाद मिलाएं।",
            "sowing": "अनुशंसित कतार एवं पौधे की दूरी पर समतल या मेड़ विधि से बुवाई/रोपाई करें।",
            "irrigation": f"सिंचाई आवश्यकता: {info['water_label']}। फूल व दाना/फल बनते समय नमी बनाए रखें।",
            "fertiliser": "मृदा स्वास्थ्य कार्ड के अनुसार संतुलित N, P, K तथा सूक्ष्म पोषक तत्व दें।",
            "stages": f"फसल अवधि: {crop['duration_days']} — अंकुरण, वानस्पतिक वृद्धि, पुष्पन, फलन/दाना भराव और पकना।",
            "pests": "मौसम के अनुसार रस चूसक कीट, पत्ती धब्बा और फल/तना छेदक की समस्या हो सकती है।",
            "preventive": "फसल चक्र अपनाएं, खेत की मेड़ साफ रखें, और रोग दिखने पर KVK की सलाह अनुसार सुरक्षित उपाय करें।",
            "harvest": f"लगभग {crop['duration_days']} में परिपक्वता के लक्षण दिखने पर कटाई करें।",
            "storage": "अनाज/उपज को सुरक्षित नमी स्तर तक सुखाकर सूखे और हवादार स्थान पर रखें।",
            "cost_info": info["cost_note"],
            "yield_info": info["yield_note"],
            "precautions": "किसी भी कीटनाशक या रसायन की खुराक के लिए स्थानीय कृषि अधिकारी / KVK से पुष्टि अवश्य करें।",
        }
    return {
        "intro": f"{info['name']} — {info['short_desc']}",
        "soil": f"Thrives in {info['soil_label']} with optimal pH {ph_lo}–{ph_hi}. Adding organic compost improves moisture balance.",
        "climate": f"{info['climate_label']} (optimal range {t_lo}°C–{t_hi}°C).",
        "season": info["season_label"],
        "seed": "Procure certified, region-recommended varieties from authorised agricultural centres; test germination and treat seeds safely before sowing.",
        "land_prep": "Plough 2–3 times to remove weeds and prepare a fine seedbed; incorporate 4–5 tonnes/acre well-decomposed compost/FYM.",
        "sowing": "Sow or transplant at recommended row spacing and depth for healthy root establishment and weed management.",
        "irrigation": f"Water requirement: {info['water_label']}. Avoid waterlogging and prioritise critical flowering/pod-filling stages.",
        "fertiliser": "Apply Nitrogen, Phosphorus, and Potassium based on Soil Health Card test results; split nitrogen doses rather than applying all at once.",
        "stages": f"Total duration {crop['duration_days']}: Germination → Vegetative growth → Flowering → Yield formation → Physiological maturity.",
        "pests": "Watch for sucking pests, leaf spots/blights, or borers during humid or stressed periods.",
        "preventive": "Practise crop rotation, remove infected plant debris, use pheromone/sticky traps where suitable, and consult KVK before any chemical spray.",
        "harvest": f"Harvest at full maturity (around {crop['duration_days']}) during clear dry weather.",
        "storage": "Clean, grade, and dry produce to safe moisture before storing on elevated pallets in cool, dry storage.",
        "cost_info": info["cost_note"],
        "yield_info": info["yield_note"],
        "precautions": "Local soil conditions, micro-climate, and seed quality strongly influence final yield. Always verify fertiliser & plant-protection decisions with a local Agricultural Officer or KVK.",
    }


def get_localized_crop(crop_id: str, lang: str = "en") -> dict | None:
    crop = CROP_BY_ID.get(crop_id)
    if not crop:
        return None
    lang = get_lang(lang)
    info = crop["i18n"].get(lang, crop["i18n"]["en"])
    return {
        "id": crop["id"],
        "image": crop["image"],
        "gallery": crop["gallery"],
        "duration_days": crop["duration_days"],
        "water_need": crop["water_need"],
        "seasons": crop["seasons"],
        "soils": crop["soils"],
        "ph_range": crop["ph_range"],
        "budget_per_acre": crop["budget_per_acre"],
        "ref_yield_qtl_acre": crop["ref_yield_qtl_acre"],
        "name": info["name"],
        "short_desc": info["short_desc"],
        "season_label": info["season_label"],
        "water_label": info["water_label"],
        "soil_label": info["soil_label"],
        "climate_label": info["climate_label"],
        "advantages": info["advantages"],
        "limitations": info["limitations"],
        "cost_note": info["cost_note"],
        "yield_note": info["yield_note"],
        "details": _default_crop_details(crop, lang),
    }


def get_all_localized_crops(lang: str = "en") -> list[dict]:
    return [get_localized_crop(c["id"], lang) for c in CROPS]


# Lazy-trained reference ML classifier using scikit-learn + pandas
_ML_MODEL = None


def _get_reference_ml_model() -> RandomForestClassifier:
    global _ML_MODEL
    if _ML_MODEL is not None:
        return _ML_MODEL

    rng = np.random.default_rng(42)
    rows = []
    for crop in CROPS:
        for _ in range(30):
            rows.append(
                {
                    "ph": rng.uniform(*crop["ph_range"]),
                    "n": rng.uniform(*crop["n_range"]),
                    "p": rng.uniform(*crop["p_range"]),
                    "k": rng.uniform(*crop["k_range"]),
                    "temp": rng.uniform(*crop["temp_range"]),
                    "humidity": rng.uniform(*crop["humidity_range"]),
                    "rainfall": rng.uniform(*crop["rainfall_range"]),
                    "label": crop["id"],
                }
            )
    df = pd.DataFrame(rows)
    X = df[["ph", "n", "p", "k", "temp", "humidity", "rainfall"]]
    y = df["label"]
    clf = RandomForestClassifier(n_estimators=60, random_state=42)
    clf.fit(X, y)
    _ML_MODEL = clf
    return _ML_MODEL


def _score_category(score: int, lang: str) -> str:
    if score >= 80:
        return {"en": "Highly Suitable", "kn": "ಅತ್ಯಂತ ಸೂಕ್ತ", "hi": "अत्यधिक उपयुक्त"}.get(lang, "Highly Suitable")
    if score >= 62:
        return {"en": "Suitable", "kn": "ಸೂಕ್ತ", "hi": "उपयुक्त"}.get(lang, "Suitable")
    return {"en": "Moderately Suitable", "kn": "ಮಧ್ಯಮ ಸೂಕ್ತ", "hi": "मध्यम उपयुक्त"}.get(lang, "Moderately Suitable")


def _in_range_score(val: float | None, rng: tuple[float, float], max_pts: float, spread: float) -> float:
    if val is None:
        return max_pts * 0.65
    lo, hi = rng
    if lo <= val <= hi:
        return max_pts
    dist = min(abs(val - lo), abs(val - hi))
    ratio = max(0.0, 1.0 - (dist / spread))
    return max_pts * ratio


def recommend_crops_simple(params: dict, lang: str = "en") -> tuple[list[dict], dict]:
    """Rule-based multi-factor scoring for Simple Mode (supports skipped/unknown inputs)."""
    lang = get_lang(lang)
    season = (params.get("season") or "").strip()
    soil = (params.get("soil_type") or "").strip()
    irrigation = (params.get("irrigation_type") or "").strip()
    water = (params.get("water_availability") or "").strip()
    prev_crop = (params.get("previous_crop") or "").strip().lower()
    land_area = float(params.get("land_area") or 1.0)
    land_unit = (params.get("land_unit") or "acres").lower()
    area_acres = land_area * 2.471 if land_unit == "hectares" else land_area
    budget = params.get("budget")
    budget_val = float(budget) if budget not in (None, "", 0, "0") else None

    # Infer effective water level if user selected "Not sure" but gave irrigation type
    eff_water = water
    if eff_water in ("", "Not sure"):
        if irrigation in ("Canal", "Borewell"):
            eff_water = "Medium"
        elif irrigation == "Rain-fed":
            eff_water = "Low"

    scored = []
    for crop in CROPS:
        pts = 0.0
        reasons = []

        # 1. Season match (30 pts)
        if not season or season == "Not sure":
            pts += 22
        elif season in crop["seasons"]:
            pts += 30
            reasons.append({"en": "Season match", "kn": "ಋತು ಹೊಂದಾಣಿಕೆ", "hi": "मौसम अनुकूल"}[lang])
        else:
            pts += 6

        # 2. Soil match (25 pts)
        if not soil or soil == "Not sure":
            pts += 17
        elif soil in crop["soils"]:
            pts += 25
            reasons.append({"en": "Soil fit", "kn": "ಮಣ್ಣು ಸೂಕ್ತತೆ", "hi": "मिट्टी अनुकूल"}[lang])
        else:
            pts += 8

        # 3. Water & Irrigation suitability (25 pts)
        need = crop["water_need"]
        if not eff_water or eff_water == "Not sure":
            pts += 17
        elif eff_water == need:
            pts += 25
            reasons.append({"en": "Water match", "kn": "ನೀರಿನ ಹೊಂದಾಣಿಕೆ", "hi": "पानी अनुकूल"}[lang])
        elif (eff_water == "High" and need == "Medium") or (eff_water == "Medium" and need == "Low"):
            pts += 21
            reasons.append({"en": "Adequate water", "kn": "ಸಾಕಷ್ಟು ನೀರು", "hi": "पर्याप्त पानी"}[lang])
        elif eff_water == "Low" and need == "High":
            pts += 3
        else:
            pts += 13

        # 4. Budget suitability (12 pts)
        if budget_val is None or area_acres <= 0:
            pts += 8
        else:
            per_acre_budget = budget_val / area_acres
            b_lo, b_hi = crop["budget_per_acre"]
            if per_acre_budget >= b_lo:
                pts += 12
                reasons.append({"en": "Within budget", "kn": "ಬಜೆಟ್ ಒಳಗೆ", "hi": "बजट के अंदर"}[lang])
            elif per_acre_budget >= b_lo * 0.75:
                pts += 7
            else:
                pts += 2

        # 5. Crop rotation bonus (8 pts)
        if prev_crop and any(prev_crop in g.lower() or g.lower() in prev_crop for g in crop["good_after"]):
            pts += 8
            reasons.append({"en": "Good crop rotation", "kn": "ಉತ್ತಮ ಬೆಳೆ ಪರಿಭ್ರಮಣೆ", "hi": "अच्छा फसल चक्र"}[lang])
        elif prev_crop and prev_crop == crop["id"]:
            pts += 1
        else:
            pts += 4

        final_score = int(round(min(98, max(25, pts))))
        loc = get_localized_crop(crop["id"], lang)
        scored.append(
            {
                **loc,
                "score": final_score,
                "category": _score_category(final_score, lang),
                "match_reasons": reasons,
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)
    explanation = {
        "mode": "simple",
        "summary": {
            "en": f"Evaluated 11 Indian crops across season ({season or 'Any'}), soil ({soil or 'Unspecified'}), water ({water or 'Unspecified'}), and budget.",
            "kn": f"ಋತು ({season or 'ಯಾವುದಾದರೂ'}), ಮಣ್ಣು ({soil or 'ತಿಳಿಸಿಲ್ಲ'}), ನೀರು ({water or 'ತಿಳಿಸಿಲ್ಲ'}) ಮತ್ತು ಬಜೆಟ್ ಆಧರಿಸಿ 11 ಬೆಳೆಗಳನ್ನು ಮೌಲ್ಯಮಾಪನ ಮಾಡಲಾಗಿದೆ.",
            "hi": f"मौसम ({season or 'कोई भी'}), मिट्टी ({soil or 'अनिर्दिष्ट'}), पानी ({water or 'अनिर्दिष्ट'}) और बजट के आधार पर 11 फसलों का मूल्यांकन किया गया।",
        }[lang],
    }
    return scored[:5], explanation


def recommend_crops_advanced(params: dict, lang: str = "en") -> tuple[list[dict], dict]:
    """Combines agronomic NPK/pH/climate rule scoring (75%) + reference RandomForest pattern score (25%)."""
    lang = get_lang(lang)

    def _f(key):
        v = params.get(key)
        try:
            return float(v) if v not in (None, "") else None
        except (ValueError, TypeError):
            return None

    ph = _f("soil_ph")
    n = _f("nitrogen")
    p = _f("phosphorus")
    k = _f("potassium")
    temp = _f("temperature")
    humidity = _f("humidity")
    rainfall = _f("rainfall")
    soil = (params.get("soil_type") or "").strip()
    irrigation = (params.get("irrigation_type") or "").strip()

    # ML probability vector if core features exist (fill missing with neutral medians only for ML vector)
    ml_probs = {}
    if any(v is not None for v in (ph, n, p, k, temp, humidity, rainfall)):
        clf = _get_reference_ml_model()
        vec = pd.DataFrame(
            [
                {
                    "ph": ph if ph is not None else 6.5,
                    "n": n if n is not None else 70.0,
                    "p": p if p is not None else 45.0,
                    "k": k if k is not None else 45.0,
                    "temp": temp if temp is not None else 25.0,
                    "humidity": humidity if humidity is not None else 65.0,
                    "rainfall": rainfall if rainfall is not None else 650.0,
                }
            ]
        )
        probs = clf.predict_proba(vec)[0]
        ml_probs = dict(zip(clf.classes_, probs))

    scored = []
    for crop in CROPS:
        rule_pts = 0.0
        rule_pts += _in_range_score(ph, crop["ph_range"], 16, 1.5)
        rule_pts += _in_range_score(n, crop["n_range"], 14, 50)
        rule_pts += _in_range_score(p, crop["p_range"], 12, 35)
        rule_pts += _in_range_score(k, crop["k_range"], 12, 35)
        rule_pts += _in_range_score(temp, crop["temp_range"], 16, 10)
        rule_pts += _in_range_score(humidity, crop["humidity_range"], 10, 25)
        rule_pts += _in_range_score(rainfall, crop["rainfall_range"], 12, 450)

        if soil and soil != "Not sure":
            rule_pts += 8 if soil in crop["soils"] else 2
        else:
            rule_pts += 5

        if irrigation == "Rain-fed" and crop["water_need"] == "High":
            rule_pts -= 15

        ml_bonus = ml_probs.get(crop["id"], 0.08) * 25.0
        combined = int(round(min(98, max(25, rule_pts * 0.78 + ml_bonus))))

        reasons = []
        if ph is not None and crop["ph_range"][0] <= ph <= crop["ph_range"][1]:
            reasons.append({"en": "Ideal pH", "kn": "ಸೂಕ್ತ pH", "hi": "उपयुक्त pH"}[lang])
        if temp is not None and crop["temp_range"][0] <= temp <= crop["temp_range"][1]:
            reasons.append({"en": "Climate match", "kn": "ಹವಾಮಾನ ಹೊಂದಾಣಿಕೆ", "hi": "जलवायु अनुकूल"}[lang])
        if soil and soil in crop["soils"]:
            reasons.append({"en": "Soil fit", "kn": "ಮಣ್ಣು ಸೂಕ್ತತೆ", "hi": "मिट्टी अनुकूल"}[lang])

        loc = get_localized_crop(crop["id"], lang)
        scored.append(
            {
                **loc,
                "score": combined,
                "category": _score_category(combined, lang),
                "match_reasons": reasons,
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)
    explanation = {
        "mode": "advanced",
        "summary": {
            "en": "Scored using Soil pH, NPK ranges, Temperature, Humidity, Rainfall, and reference RandomForest similarity (educational reference only).",
            "kn": "ಮಣ್ಣಿನ pH, NPK, ತಾಪಮಾನ, ಆರ್ದ್ರತೆ, ಮಳೆ ಮತ್ತು ಉಲ್ಲೇಖ RandomForest ಮಾದರಿಯ ಆಧಾರದ ಮೇಲೆ ಮೌಲ್ಯಮಾಪನ ಮಾಡಲಾಗಿದೆ.",
            "hi": "मिट्टी pH, NPK, तापमान, आर्द्रता, वर्षा और संदर्भ RandomForest मॉडल के आधार पर मूल्यांकन किया गया।",
        }[lang],
    }
    return scored[:5], explanation
