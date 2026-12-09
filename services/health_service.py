"""Crop Health Assistant Service.

IMPORTANT:
- Does NOT pretend visual colour inspection is a confirmed laboratory diagnosis.
- Clearly labels output as Demonstration Visual Inspection & General Guidance.
- Never recommends unsafe pesticides or unverified chemical dosages.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

from services.i18n import get_lang


def inspect_leaf_image_demo(image_path: str, crop_name: str = "", symptoms_notes: str = "", lang: str = "en") -> dict:
    """Inspect basic colour ratios of an uploaded crop/leaf photo and return honest educational guidance."""
    lang = get_lang(lang)

    with Image.open(image_path) as img:
        rgb = img.convert("RGB").resize((160, 160))
        arr = np.asarray(rgb, dtype=np.float32)

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    total_px = float(arr.shape[0] * arr.shape[1])

    # Simple colour-region heuristics (green foliage vs yellowing vs brownish spots)
    green_mask = (g > r * 1.08) & (g > b * 1.1) & (g > 55)
    yellow_mask = (r > 130) & (g > 120) & (b < 110) & (np.abs(r - g) < 55)
    brown_mask = (r > 80) & (g >= 40) & (g < r * 0.92) & (b < g * 0.95) & (~green_mask)

    green_pct = round(float(np.sum(green_mask)) / total_px * 100, 1)
    yellow_pct = round(float(np.sum(yellow_mask)) / total_px * 100, 1)
    brown_pct = round(float(np.sum(brown_mask)) / total_px * 100, 1)

    notes_lower = (symptoms_notes or "").lower()

    if brown_pct >= 18 or "spot" in notes_lower or "blight" in notes_lower or "ಮಚ್ಚೆ" in notes_lower or "धब्ब" in notes_lower:
        status_key = "spots_detected"
    elif yellow_pct >= 18 or "yellow" in notes_lower or "ಹಳದಿ" in notes_lower or "पील" in notes_lower:
        status_key = "yellowing_detected"
    else:
        status_key = "mostly_green"

    messages = {
        "spots_detected": {
            "en": {
                "summary": "Possible Leaf Discolouration / Spotting Observed (Visual Demo Check)",
                "possible_causes": [
                    "Fungal or bacterial leaf spots / blights (often triggered by prolonged humidity or overhead wetting)",
                    "Sun scorch or physical leaf stress",
                ],
                "safe_guidance": [
                    "Remove and safely dispose of severely damaged lower leaves away from the field.",
                    "Avoid overhead irrigation during late evening to reduce leaf wetness duration.",
                    "Ensure proper plant spacing for airflow and inspect neighbouring plants.",
                    "Show this photo or leaf sample to your local Agricultural Officer or Krishi Vigyan Kendra (KVK) before applying any fungicide or spray.",
                ],
            },
            "kn": {
                "summary": "ಎಲೆಗಳಲ್ಲಿ ಕಂದು/ಮಚ್ಚೆ ಬಣ್ಣದ ಬದಲಾವಣೆ ಕಂಡುಬಂದಿದೆ (ಪ್ರದರ್ಶನ ಪರಿಶೀಲನೆ)",
                "possible_causes": [
                    "ಶಿಲೀಂಧ್ರ ಅಥವಾ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಎಲೆ ಚುಕ್ಕೆ / ಅಂಗಮಾರಿ ರೋಗದ ಸಾಧ್ಯತೆ",
                    "ಅಧಿಕ ತೇವಾಂಶ ಅಥವಾ ಬಿಸಿಲಿನ ಒತ್ತಡ",
                ],
                "safe_guidance": [
                    "ತೀವ್ರವಾಗಿ ಬಾಧಿತ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ಜಮೀನಿನಿಂದ ದೂರ ತೆಗೆದುಹಾಕಿ.",
                    "ಸಂಜೆ ಸಮಯದಲ್ಲಿ ಮೇಲ್ಮುಖ ನೀರಾವರಿ (Sprinkler) ತಪ್ಪಿಸಿ.",
                    "ರೋಗನಿರ್ಣಯ ಮತ್ತು ಸುರಕ್ಷಿತ ಚಿಕಿತ್ಸೆಗಾಗಿ ಹತ್ತಿರದ KVK ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
                ],
            },
            "hi": {
                "summary": "पत्तियों पर भूरे धब्बे / रंग परिवर्तन दिखाई दिया (प्रदर्शन जांच)",
                "possible_causes": [
                    "अधिक नमी में फफूंद या जीवाणु जनित पत्ती धब्बा / झुलसा की संभावना",
                    "धूप से झुलसन या पौधे में तनाव",
                ],
                "safe_guidance": [
                    "अधिक प्रभावित निचली पत्तियों को सावधानीपूर्वक हटाकर खेत से दूर नष्ट करें।",
                    "शाम के समय ऊपर से सिंचाई करने से बचें ताकि पत्तियों पर नमी न रुके।",
                    "सटीक पहचान और सुरक्षित उपचार हेतु नजदीकी KVK या कृषि अधिकारी से सलाह लें।",
                ],
            },
        },
        "yellowing_detected": {
            "en": {
                "summary": "Noticeable Yellowing Pattern Observed (Visual Demo Check)",
                "possible_causes": [
                    "Possible Nitrogen, Iron, or Magnesium nutrient deficiency",
                    "Root waterlogging stress or early sucking-pest feeding",
                ],
                "safe_guidance": [
                    "Check soil drainage to ensure roots are not standing in stagnant water.",
                    "Inspect the underside of leaves for tiny aphids, whiteflies, or mites.",
                    "Review recent Soil Health Card recommendations before adding nitrogen or micronutrients.",
                    "Consult your local KVK / Agricultural Officer to confirm nutrient vs pest cause.",
                ],
            },
            "kn": {
                "summary": "ಎಲೆಗಳಲ್ಲಿ ಹಳದಿ ಬಣ್ಣ ಹೆಚ್ಚಾಗಿ ಕಂಡುಬಂದಿದೆ (ಪ್ರದರ್ಶನ ಪರಿಶೀಲನೆ)",
                "possible_causes": [
                    "ಸಾರಜನಕ ಅಥವಾ ಸೂಕ್ಷ್ಮ ಪೋಷಕಾಂಶಗಳ ಕೊರತೆ ಇರಬಹುದು",
                    "ನೀರು ನಿಲ್ಲುವಿಕೆ ಅಥವಾ ರಸ ಹೀರುವ ಕೀಟಗಳ ಬಾಧೆ",
                ],
                "safe_guidance": [
                    "ಬೇರುಗಳ ಬಳಿ ನೀರು ನಿಲ್ಲದಂತೆ ಬಸಿದುಹೋಗುವ ವ್ಯವಸ್ಥೆ ಪರಿಶೀಲಿಸಿ.",
                    "ಎಲೆಗಳ ಕೆಳಭಾಗದಲ್ಲಿ ಹೇನು ಅಥವಾ ಬಿಳಿ ನೊಣ ಇದೆಯೇ ಗಮನಿಸಿ.",
                    "ಪೋಷಕಾಂಶ ದೃಢೀಕರಣಕ್ಕಾಗಿ KVK ಅಥವಾ ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
                ],
            },
            "hi": {
                "summary": "पत्तियों में पीलापन दिखाई दिया (प्रदर्शन जांच)",
                "possible_causes": [
                    "नाइट्रोजन या सूक्ष्म पोषक तत्वों की संभावित कमी",
                    "जड़ों में जलभराव तनाव या रस चूसक कीट का प्रभाव",
                ],
                "safe_guidance": [
                    "खेत में अतिरिक्त पानी जमा न हो, जल निकासी जांचें।",
                    "पत्तियों की निचली सतह पर माहू या सफेद मक्खी की जांच करें।",
                    "पुष्टि और सही मात्रा के लिए KVK / कृषि अधिकारी से परामर्श लें।",
                ],
            },
        },
        "mostly_green": {
            "en": {
                "summary": "Predominantly Green Foliage Observed (Visual Demo Check)",
                "possible_causes": [
                    "No dominant yellowing or brown-spot colour pattern detected in basic visual check",
                    "Early-stage symptoms or underside pests may still not appear in a single photo",
                ],
                "safe_guidance": [
                    "Continue routine field scouting twice a week, checking both sides of leaves.",
                    "Maintain balanced irrigation and clean field bunds.",
                    "If you notice wilting, curling, or insect damage, consult your local Agricultural Officer or KVK.",
                ],
            },
            "kn": {
                "summary": "ಬಹುತೇಕ ಹಸಿರು ಎಲೆಗಳು ಕಂಡುಬಂದಿವೆ (ಪ್ರದರ್ಶನ ಪರಿಶೀಲನೆ)",
                "possible_causes": [
                    "ಪ್ರಾಥಮಿಕ ಬಣ್ಣ ಪರೀಕ್ಷೆಯಲ್ಲಿ ದೊಡ್ಡ ಹಳದಿ ಅಥವಾ ಕಂದು ಮಚ್ಚೆ ಕಂಡುಬಂದಿಲ್ಲ",
                    "ಆರಂಭಿಕ ರೋಗ ಲಕ್ಷಣಗಳು ಒಂದೇ ಫೋಟೋದಲ್ಲಿ ಕಾಣದಿರಬಹುದು",
                ],
                "safe_guidance": [
                    "ವಾರಕ್ಕೆ ಎರಡು ಬಾರಿ ಜಮೀನಿನಲ್ಲಿ ಎಲೆಗಳ ಎರಡೂ ಬದಿ ಪರಿಶೀಲಿಸಿ.",
                    "ಸಮತೋಲಿತ ನೀರಾವರಿ ಮತ್ತು ಸ್ವಚ್ಛ ಬದುಗಳನ್ನು ಕಾಪಾಡಿ.",
                    "ಸಂದೇಹವಿದ್ದರೆ ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
                ],
            },
            "hi": {
                "summary": "मुख्यतः हरी स्वस्थ पत्तियाँ दिखाई दीं (प्रदर्शन जांच)",
                "possible_causes": [
                    "बुनियादी रंग जांच में अधिक पीलापन या भूरे धब्बे नहीं मिले",
                    "शुरुआती लक्षण या पत्तियों के नीचे के कीट एक फोटो में स्पष्ट न दिखें",
                ],
                "safe_guidance": [
                    "सप्ताह में दो बार खेत का निरीक्षण करें और पत्तियों की निचली सतह भी देखें।",
                    "संतुलित सिंचाई और साफ खेत की मेड़ बनाए रखें।",
                    "किसी भी असामान्य लक्षण पर नजदीकी KVK या कृषि अधिकारी से मिलें।",
                ],
            },
        },
    }

    msg = messages[status_key][lang]
    disclaimer = {
        "en": "Demonstration Note: Automated colour analysis is NOT a confirmed disease diagnosis. Do not apply chemicals without expert verification.",
        "kn": "ಪ್ರದರ್ಶನ ಸೂಚನೆ: ಇದು ದೃಢೀಕೃತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ತಜ್ಞರ ಸಲಹೆಯಿಲ್ಲದೆ ರಾಸಾಯನಿಕ ಬಳಸಬೇಡಿ.",
        "hi": "प्रदर्शन सूचना: यह पुष्ट रोग निदान नहीं है। विशेषज्ञ की सलाह के बिना रसायन न डालें।",
    }[lang]

    return {
        "mode": "demonstration_visual_check",
        "crop_name": crop_name or "Unspecified",
        "color_metrics": {
            "green_pct": green_pct,
            "yellow_pct": yellow_pct,
            "brown_pct": brown_pct,
        },
        "summary": msg["summary"],
        "possible_causes": msg["possible_causes"],
        "safe_guidance": msg["safe_guidance"],
        "disclaimer": disclaimer,
    }
