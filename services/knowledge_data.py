"""Farming Knowledge Centre Articles (English, Kannada, Hindi) across 10 categories."""

from services.i18n import get_lang

KNOWLEDGE_ARTICLES = [
    {
        "id": "soil_prep",
        "icon": "bi-layers",
        "i18n": {
            "en": {
                "category": "Soil Preparation",
                "title": "Preparing Healthy Seedbeds & Organic Matter",
                "summary": "Good land preparation breaks hard soil pans, removes weeds, and helps roots absorb air and water.",
                "points": [
                    "Do summer deep ploughing once every 2–3 years to expose hidden soil pests to sunlight.",
                    "Incorporate 4–5 tonnes of well-decomposed farmyard manure (FYM) or compost per acre before sowing.",
                    "Level fields gently to prevent waterlogging in low patches.",
                ],
                "source": "ICAR Soil Health & Agronomy Guidelines",
            },
            "kn": {
                "category": "ಮಣ್ಣು ಸಿದ್ಧತೆ",
                "title": "ಆರೋಗ್ಯಕರ ಭೂಮಿ ಸಿದ್ಧತೆ ಮತ್ತು ಸಾವಯವ ಗೊಬ್ಬರ",
                "summary": "ಸರಿಯಾದ ಉಳುಮೆ ಮಣ್ಣನ್ನು ಸಡಿಲಗೊಳಿಸಿ ಕಳೆಗಳನ್ನು ತೆಗೆದು ಬೇರುಗಳ ಬೆಳವಣಿಗೆಗೆ ಸಹಾಯ ಮಾಡುತ್ತದೆ.",
                "points": [
                    "2–3 ವರ್ಷಕ್ಕೊಮ್ಮೆ ಬೇಸಿಗೆ ಆಳ ಉಳುಮೆ ಮಾಡಿ ಮಣ್ಣಿನೊಳಗಿನ ಕೀಟಗಳ ಕೋಶಗಳನ್ನು ನಾಶಪಡಿಸಿ.",
                    "ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಎಕರೆಗೆ 4–5 ಟನ್ ಕಳಿತ ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ ಅಥವಾ ಕಾಂಪೋಸ್ಟ್ ಸೇರಿಸಿ.",
                    "ತಗ್ಗು ಪ್ರದೇಶಗಳಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ಭೂಮಿಯನ್ನು ಸಮತಟ್ಟು ಮಾಡಿ.",
                ],
                "source": "ICAR ಮಣ್ಣು ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶಿ",
            },
            "hi": {
                "category": "मिट्टी की तैयारी",
                "title": "स्वस्थ खेत तैयारी और जैविक खाद का महत्व",
                "summary": "सही जुताई से मिट्टी भुरभुरी होती है, खरपतवार कम होते हैं और जड़ों को हवा व नमी मिलती है।",
                "points": [
                    "हर 2–3 वर्ष में एक बार ग्रीष्मकालीन गहरी जुताई करें ताकि मिट्टी जनित कीट नष्ट हों।",
                    "बुवाई से पहले 4–5 टन प्रति एकड़ सड़ी हुई गोबर खाद या कम्पोस्ट मिलाएं।",
                    "खेत को समतल रखें ताकि किसी हिस्से में पानी न भरे।",
                ],
                "source": "ICAR मृदा स्वास्थ्य दिशानिर्देश",
            },
        },
    },
    {
        "id": "seed_selection",
        "icon": "bi-seed",
        "i18n": {
            "en": {
                "category": "Seed Selection",
                "title": "Choosing Certified Seeds & Germination Testing",
                "summary": "Quality seed alone can improve crop establishment by 15–20% without extra fertiliser.",
                "points": [
                    "Always buy certified seeds with valid tag and expiry date from authorised agricultural depots.",
                    "Do a simple 100-seed wet cloth test before sowing to verify germination percentage.",
                    "Follow recommended seed treatment (e.g., Rhizobium for pulses) to support early root vigour.",
                ],
                "source": "Department of Agriculture & Farmers Welfare",
            },
            "kn": {
                "category": "ಬೀಜ ಆಯ್ಕೆ",
                "title": "ಪ್ರಮಾಣೀಕೃತ ಬೀಜ ಆಯ್ಕೆ ಮತ್ತು ಮೊಳಕೆ ಪರೀಕ್ಷೆ",
                "summary": "ಗುಣಮಟ್ಟದ ಬೀಜವು ಹೆಚ್ಚುವರಿ ಗೊಬ್ಬರವಿಲ್ಲದೆಯೇ 15–20% ಉತ್ತಮ ಸಸಿ ನಿಲ್ಲುವಿಕೆ ನೀಡುತ್ತದೆ.",
                "points": [
                    "ಅಧಿಕೃತ ಕೇಂದ್ರಗಳಿಂದ ಮಾನ್ಯತೆ ಇರುವ ಪ್ರಮಾಣೀಕೃತ ಬೀಜಗಳನ್ನು ಮಾತ್ರ ಖರೀದಿಸಿ.",
                    "ಬಿತ್ತನೆಗೆ ಮೊದಲು ಒದ್ದೆ ಬಟ್ಟೆಯಲ್ಲಿ 100 ಬೀಜಗಳ ಮೊಳಕೆ ಪರೀಕ್ಷೆ ಮಾಡಿ.",
                    "ದ್ವಿದಳ ಧಾನ್ಯಗಳಿಗೆ ರೈಜೋಬಿಯಂ ನಂತಹ ಜೈವಿಕ ಬೀಜೋಪಚಾರ ಅನುಸರಿಸಿ.",
                ],
                "source": "ಕೃಷಿ ಇಲಾಖೆ ಮಾರ್ಗದರ್ಶಿ",
            },
            "hi": {
                "category": "बीज चयन",
                "title": "प्रमाणित बीज चयन और अंकुरण परीक्षण",
                "summary": "अच्छे बीज बिना अतिरिक्त खाद के ही 15–20% बेहतर पौध स्थापना सुनिश्चित करते हैं।",
                "points": [
                    "हमेशा अधिकृत कृषि केंद्र से टैग और वैधता तिथि वाले प्रमाणित बीज खरीदें।",
                    "बुवाई से पहले गीले कपड़े में 100 बीजों का अंकुरण परीक्षण जरूर करें।",
                    "दलहनी फसलों में राइजोबियम से बीजोपचार करने से जड़ें मजबूत होती हैं।",
                ],
                "source": "कृषि एवं किसान कल्याण विभाग",
            },
        },
    },
    {
        "id": "irrigation_methods",
        "icon": "bi-droplet-half",
        "i18n": {
            "en": {
                "category": "Irrigation Methods",
                "title": "Water-Saving Irrigation & Critical Crop Stages",
                "summary": "Applying the right amount of water at critical growth stages saves borewell water and boosts yield.",
                "points": [
                    "Drip irrigation delivers water directly to roots and reduces weed growth and evaporation.",
                    "Avoid flooding fields continuously except where paddy cultivation specifically requires shallow submergence.",
                    "Prioritise irrigation during flowering and grain/pod filling stages when moisture stress hurts yield most.",
                ],
                "source": "PMKSY / ICAR Water Management",
            },
            "kn": {
                "category": "ನೀರಾವರಿ ವಿಧಾನಗಳು",
                "title": "ನೀರು ಉಳಿಸುವ ನೀರಾವರಿ ಮತ್ತು ಪ್ರಮುಖ ಬೆಳೆ ಹಂತಗಳು",
                "summary": "ನಿರ್ಣಾಯಕ ಬೆಳವಣಿಗೆಯ ಹಂತಗಳಲ್ಲಿ ಸರಿಯಾದ ನೀರಾವರಿ ಬೋರ್‌ವೆಲ್ ನೀರನ್ನು ಉಳಿಸಿ ಇಳುವರಿ ಹೆಚ್ಚಿಸುತ್ತದೆ.",
                "points": [
                    "ಹನಿ ನೀರಾವರಿಯು ಬೇರುಗಳಿಗೆ ನೇರವಾಗಿ ನೀರು ನೀಡಿ ಕಳೆ ಮತ್ತು ಆವಿಯಾಗುವಿಕೆಯನ್ನು ಕಡಿಮೆ ಮಾಡುತ್ತದೆ.",
                    "ಹೂವು ಬಿಡುವ ಮತ್ತು ಕಾಳು ತುಂಬುವ ಹಂತಗಳಲ್ಲಿ ತೇವಾಂಶ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
                    "ಬೆಳಗ್ಗೆ ಅಥವಾ ಸಂಜೆ ನೀರಾವರಿ ಮಾಡುವುದರಿಂದ ನೀರಿನ ನಷ್ಟ ಕಡಿಮೆಯಾಗುತ್ತದೆ.",
                ],
                "source": "PMKSY / ICAR ಜಲ ನಿರ್ವಹಣೆ",
            },
            "hi": {
                "category": "सिंचाई के तरीके",
                "title": "पानी बचाने वाली सिंचाई और महत्वपूर्ण अवस्थाएँ",
                "summary": "सही अवस्था में संतुलित सिंचाई करने से भूजल बचता है और उपज बढ़ती है।",
                "points": [
                    "ड्रिप सिंचाई सीधे जड़ों तक पानी पहुंचाती है और खरपतवार व वाष्पीकरण कम करती है।",
                    "फूल आने और दाना/फल भरने की अवस्था में नमी की कमी न होने दें।",
                    "सुबह या शाम को सिंचाई करने से पानी का नुकसान कम होता है।",
                ],
                "source": "PMKSY / ICAR जल प्रबंधन",
            },
        },
    },
    {
        "id": "fertiliser_basics",
        "icon": "bi-flask",
        "i18n": {
            "en": {
                "category": "Fertiliser Basics",
                "title": "Understanding N-P-K & Soil Health Cards",
                "summary": "Balanced nutrient application prevents soil exhaustion and cuts unnecessary fertiliser expense.",
                "points": [
                    "Nitrogen (N) drives leafy growth; Phosphorus (P) supports roots & flowering; Potassium (K) builds disease & drought resilience.",
                    "Test soil every 2–3 years and apply nutrients according to Soil Health Card values instead of guessing.",
                    "Split nitrogen doses into basal and top-dressing stages to reduce leaching loss.",
                ],
                "source": "Soil Health Card Scheme (GoI)",
            },
            "kn": {
                "category": "ಗೊಬ್ಬರದ ಮೂಲಭೂತ ಜ್ಞಾನ",
                "title": "N-P-K ಮತ್ತು ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್ ತಿಳಿಯುವುದು",
                "summary": "ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ಬಳಕೆ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಕಾಪಾಡಿ ಅನಗತ್ಯ ಗೊಬ್ಬರ ವೆಚ್ಚ ತಗ್ಗಿಸುತ್ತದೆ.",
                "points": [
                    "ಸಾರಜನಕ (N) ಎಲೆ ಬೆಳವಣಿಗೆಗೆ, ರಂಜಕ (P) ಬೇರು ಮತ್ತು ಹೂವಿಗೆ, ಪೊಟ್ಯಾಶ್ (K) ರೋಗ ನಿರೋಧಕತೆಗೆ ಸಹಕಾರಿ.",
                    "ಪ್ರತಿ 2–3 ವರ್ಷಕ್ಕೊಮ್ಮೆ ಮಣ್ಣು ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ ಶಿಫಾರಸಿನಂತೆ ಗೊಬ್ಬರ ನೀಡಿ.",
                    "ಸಾರಜನಕವನ್ನು ಒಂದೇ ಬಾರಿ ನೀಡದೆ 2–3 ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ.",
                ],
                "source": "ಮಣ್ಣು ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಯೋಜನೆ",
            },
            "hi": {
                "category": "उर्वरक की मूल बातें",
                "title": "N-P-K और मृदा स्वास्थ्य कार्ड को समझें",
                "summary": "संतुलित उर्वरक उपयोग से मिट्टी की सेहत बनी रहती है और अनावश्यक खर्च घटता है।",
                "points": [
                    "नाइट्रोजन (N) पत्तियों, फास्फोरस (P) जड़ व फूल, और पोटाश (K) रोग व सूखा सहनशक्ति के लिए जरूरी है।",
                    "हर 2–3 वर्ष में मिट्टी परीक्षण करवाकर रिपोर्ट के अनुसार ही खाद डालें।",
                    "नाइट्रोजन को एक साथ न डालकर बुवाई और टॉप ड्रेसिंग में बांटकर दें।",
                ],
                "source": "मृदा स्वास्थ्य कार्ड योजना (भारत सरकार)",
            },
        },
    },
    {
        "id": "organic_farming",
        "icon": "bi-tree",
        "i18n": {
            "en": {
                "category": "Organic Farming",
                "title": "Composting, Vermicompost & Bio-Inputs",
                "summary": "Organic matter feeds beneficial soil microbes and improves moisture retention during dry spells.",
                "points": [
                    "Convert crop residues and cattle dung into compost or vermicompost instead of burning stubble.",
                    "Use green manuring crops (like sunnhemp or dhaincha) before main crops where water allows.",
                    "Bio-fertilisers like Azospirillum and PSB help unlock natural soil nutrients sustainably.",
                ],
                "source": "NCOF / PKVY Organic Guidelines",
            },
            "kn": {
                "category": "ಸಾವಯವ ಕೃಷಿ",
                "title": "ಕಾಂಪೋಸ್ಟ್, ಎರೆಹುಳು ಗೊಬ್ಬರ ಮತ್ತು ಜೈವಿಕ ಒಳಸುರಿಗಳು",
                "summary": "ಸಾವಯವ ಪದಾರ್ಥಗಳು ಮಣ್ಣಿನ ಉಪಯುಕ್ತ ಸೂಕ್ಷ್ಮಜೀವಿಗಳನ್ನು ಹೆಚ್ಚಿಸಿ ತೇವಾಂಶ ಹಿಡಿದಿಡುತ್ತವೆ.",
                "points": [
                    "ಬೆಳೆ ತ್ಯಾಜ್ಯವನ್ನು ಸುಡದೆ ಕಾಂಪೋಸ್ಟ್ ಅಥವಾ ಎರೆಹುಳು ಗೊಬ್ಬರವನ್ನಾಗಿ ಪರಿವರ್ತಿಸಿ.",
                    "ಅವಕಾಶವಿದ್ದಲ್ಲಿ ಹಸಿರೆಲೆ ಗೊಬ್ಬರ ಬೆಳೆಗಳನ್ನು ಮುಖ್ಯ ಬೆಳೆಗೆ ಮುನ್ನ ಬೆಳೆಸಿ.",
                    "ಜೈವಿಕ ಗೊಬ್ಬರಗಳಾದ ಅಜೋಸ್ಪೈರಿಲಮ್ ಮತ್ತು PSB ಬಳಸಿ.",
                ],
                "source": "NCOF / PKVY ಸಾವಯವ ಮಾರ್ಗದರ್ಶಿ",
            },
            "hi": {
                "category": "जैविक खेती",
                "title": "कम्पोस्ट, वर्मीकम्पोस्ट और जैविक आदान",
                "summary": "जैविक खाद मिट्टी के लाभकारी सूक्ष्मजीवों को बढ़ाती है और सूखे में नमी बचाती है।",
                "points": [
                    "फसल अवशेष जलाने के बजाय उनसे कम्पोस्ट या वर्मीकम्पोस्ट तैयार करें।",
                    "संभव हो तो मुख्य फसल से पहले ढैंचा या सनई जैसी हरी खाद उगाएं।",
                    "एजोस्पिरिलम और PSB जैसे जैव-उर्वरक मिट्टी की प्राकृतिक उर्वरता बढ़ाते हैं।",
                ],
                "source": "NCOF / PKVY जैविक दिशानिर्देश",
            },
        },
    },
    {
        "id": "crop_rotation",
        "icon": "bi-arrow-repeat",
        "i18n": {
            "en": {
                "category": "Crop Rotation",
                "title": "Breaking Pest Cycles with Legume Rotation",
                "summary": "Rotating cereals with pulses or oilseeds naturally rebuilds soil fertility and reduces weeds.",
                "points": [
                    "Follow cereal crops (rice, maize, ragi, wheat) with legumes (groundnut, chickpea, pigeon pea) to fix nitrogen.",
                    "Avoid growing the same crop family continuously on the same plot across back-to-back seasons.",
                    "Deep-rooted crops paired after shallow-rooted crops utilise nutrients from different soil layers.",
                ],
                "source": "FAO Sustainable Crop Production",
            },
            "kn": {
                "category": "ಬೆಳೆ ಪರಿಭ್ರಮಣೆ",
                "title": "ದ್ವಿದಳ ಧಾನ್ಯಗಳೊಂದಿಗೆ ಬೆಳೆ ಪರಿಭ್ರಮಣೆ",
                "summary": "ಧಾನ್ಯ ಬೆಳೆಗಳ ನಂತರ ದ್ವಿದಳ ಧಾನ್ಯ ಬೆಳೆಯುವುದರಿಂದ ಮಣ್ಣಿನ ಸಾರಜನಕ ಹೆಚ್ಚಿ ಕೀಟ ಚಕ್ರ ಮುರಿಯುತ್ತದೆ.",
                "points": [
                    "ರಾಗಿ, ಭತ್ತ, ಮೆಕ್ಕೆಜೋಳದ ನಂತರ ಶೇಂಗಾ, ಕಡಲೆ ಅಥವಾ ತೊಗರಿ ಬೆಳೆಯಿರಿ.",
                    "ಒಂದೇ ಜಮೀನಿನಲ್ಲಿ ಸತತವಾಗಿ ಒಂದೇ ಬೆಳೆಯನ್ನು ಬೆಳೆಯಬೇಡಿ.",
                    "ವಿಭಿನ್ನ ಬೇರು ಆಳದ ಬೆಳೆಗಳನ್ನು ಬದಲಾಯಿಸುವುದರಿಂದ ಪೋಷಕಾಂಶಗಳ ಸಮರ್ಥ ಬಳಕೆಯಾಗುತ್ತದೆ.",
                ],
                "source": "FAO ಸುಸ್ಥಿರ ಕೃಷಿ ಮಾರ್ಗದರ್ಶಿ",
            },
            "hi": {
                "category": "फसल चक्र",
                "title": "दलहन फसलों के साथ फसल चक्र अपनाएं",
                "summary": "अनाज के बाद दलहन या तिलहन उगाने से मिट्टी की उर्वरता बढ़ती है और कीटों की श्रृंखला टूटती है।",
                "points": [
                    "धान, मक्का, रागी या गेहूँ के बाद मूंगफली, चना या अरहर लगाकर नाइट्रोजन बढ़ाएं।",
                    "एक ही खेत में लगातार एक ही परिवार की फसल न उगाएं।",
                    "उथली और गहरी जड़ों वाली फसलों को बारी-बारी से उगाना लाभदायक है।",
                ],
                "source": "FAO टिकाऊ फसल उत्पादन",
            },
        },
    },
    {
        "id": "pest_prevention",
        "icon": "bi-shield-check",
        "i18n": {
            "en": {
                "category": "Pest Prevention",
                "title": "Integrated Pest Management (IPM) First",
                "summary": "Prevention and early scouting protect beneficial insects and cut pesticide expenditure.",
                "points": [
                    "Use pheromone traps, yellow sticky traps, and bird perches to monitor pests early.",
                    "Protect natural predators like ladybird beetles and spiders by avoiding unnecessary sprays.",
                    "Consult KVK or an Agricultural Officer for safe, label-approved control only when pest thresholds are crossed.",
                ],
                "source": "ICAR-NCIPM Integrated Pest Management",
            },
            "kn": {
                "category": "ಕೀಟ ತಡೆಗಟ್ಟುವಿಕೆ",
                "title": "ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM) ವಿಧಾನ",
                "summary": "ಮುನ್ನೆಚ್ಚರಿಕೆ ಮತ್ತು ಆರಂಭಿಕ ನಿಗಾ ಮಿತ್ರ ಕೀಟಗಳನ್ನು ಉಳಿಸಿ ರಾಸಾಯನಿಕ ವೆಚ್ಚ ಕಡಿಮೆ ಮಾಡುತ್ತದೆ.",
                "points": [
                    "ಮೋಹಕ ಬಲೆ, ಹಳದಿ ಅಂಟು ಬಲೆ ಮತ್ತು ಪಕ್ಷಿ ಆಸರೆಗಳನ್ನು ಬಳಸಿ ಕೀಟಗಳ ನಿಗಾ ವಹಿಸಿ.",
                    "ಲೇಡಿಬರ್ಡ್ ದುಂಬಿಗಳಂತಹ ಮಿತ್ರ ಕೀಟಗಳನ್ನು ರಕ್ಷಿಸಿ ಅನಗತ್ಯ ಸಿಂಪಡಣೆ ತಪ್ಪಿಸಿ.",
                    "ಅಗತ್ಯವಿದ್ದಾಗ ಮಾತ್ರ KVK ಅಥವಾ ಕೃಷಿ ಅಧಿಕಾರಿ ಶಿಫಾರಸಿನಂತೆ ಸುರಕ್ಷಿತ ಕ್ರಮ ಕೈಗೊಳ್ಳಿ.",
                ],
                "source": "ICAR-NCIPM ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ",
            },
            "hi": {
                "category": "कीट रोकथाम",
                "title": "एकीकृत कीट प्रबंधन (IPM) को प्राथमिकता दें",
                "summary": "नियमित निगरानी और रोकथाम मित्र कीटों को बचाती है और कीटनाशक खर्च कम करती है।",
                "points": [
                    "फेरोमोन ट्रैप, पीले चिपचिपे ट्रैप और पक्षी बैठने के अड्डे लगाकर कीटों की शुरुआती पहचान करें।",
                    "अनावश्यक छिड़काव से बचकर लेडीबर्ड बीटल जैसे मित्र कीटों को बचाएं।",
                    "केवल आवश्यकता पड़ने पर KVK या कृषि अधिकारी की सलाह से सुरक्षित उपाय करें।",
                ],
                "source": "ICAR-NCIPM एकीकृत कीट प्रबंधन",
            },
        },
    },
    {
        "id": "harvesting",
        "icon": "bi-scissors",
        "i18n": {
            "en": {
                "category": "Harvesting",
                "title": "Right Maturity & Clean Harvesting Practices",
                "summary": "Harvesting at physiological maturity maximises grain weight and prevents field shattering losses.",
                "points": [
                    "Check grain hardness, pod colour, and moisture before harvesting rather than going by calendar alone.",
                    "Harvest during dry, clear weather and keep harvested produce off bare wet soil using tarpaulins.",
                    "Adjust thresher speed carefully to avoid cracking grains or pulses.",
                ],
                "source": "ICAR Post-Harvest Technology",
            },
            "kn": {
                "category": "ಕೊಯ್ಲು",
                "title": "ಸರಿಯಾದ ಪಕ್ವತೆ ಮತ್ತು ಸ್ವಚ್ಛ ಕೊಯ್ಲು ವಿಧಾನಗಳು",
                "summary": "ಸರಿಯಾದ ಹಂತದಲ್ಲಿ ಕೊಯ್ಲು ಮಾಡುವುದರಿಂದ ಕಾಳಿನ ತೂಕ ಹೆಚ್ಚಿ ಉದುರುವ ನಷ್ಟ ತಪ್ಪುತ್ತದೆ.",
                "points": [
                    "ದಿನಾಂಕದ ಬದಲು ಕಾಳಿನ ಗಟ್ಟಿತನ ಮತ್ತು ಕಾಯಿ ಬಣ್ಣ ನೋಡಿ ಕೊಯ್ಲು ನಿರ್ಧರಿಸಿ.",
                    "ಶುಭ್ರ ಒಣ ಹವಾಮಾನದಲ್ಲಿ ಕೊಯ್ಲು ಮಾಡಿ ಟಾರ್ಪಾಲಿನ್ ಮೇಲೆ ಒಣಗಿಸಿ.",
                    "ಒಕ್ಕಣೆ ಯಂತ್ರದ ವೇಗವನ್ನು ಸರಿಯಾಗಿ ಹೊಂದಿಸಿ ಕಾಳು ಒಡೆಯದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
                ],
                "source": "ICAR ಕೊಯ್ಲೋತ್ತರ ತಂತ್ರಜ್ಞಾನ",
            },
            "hi": {
                "category": "कटाई",
                "title": "सही परिपक्वता और स्वच्छ कटाई के तरीके",
                "summary": "सही समय पर कटाई करने से दाने का वजन अधिकतम रहता है और झड़ने से नुकसान बचता है।",
                "points": [
                    "केवल दिनों की गिनती के बजाय दानों की कठोरता और रंग देखकर कटाई करें।",
                    "साफ सूखे मौसम में कटाई करें और फसल को सीधी गीली मिट्टी के बजाय तिरपाल पर रखें।",
                    "थ्रेशर की गति सही रखें ताकि दाने न टूटें।",
                ],
                "source": "ICAR फसल कटाई उपरांत तकनीक",
            },
        },
    },
    {
        "id": "storage",
        "icon": "bi-box-seam",
        "i18n": {
            "en": {
                "category": "Storage",
                "title": "Safe Moisture Levels & Hermetic Grain Storage",
                "summary": "Proper drying and clean storage prevent mould, aflatoxin, and weevil losses after harvest.",
                "points": [
                    "Dry cereals below 12% moisture and oilseeds/pulses below 9–10% before long-term storage.",
                    "Clean storage rooms thoroughly, seal wall cracks, and stack bags on wooden pallets away from walls.",
                    "Hermetic double-layered grain bags keep stored grain insect-free without chemical fumigants.",
                ],
                "source": "ICAR-CIPHET / FAO Grain Storage",
            },
            "kn": {
                "category": "ಸಂಗ್ರಹಣೆ",
                "title": "ಸುರಕ್ಷಿತ ತೇವಾಂಶ ಮತ್ತು ಧಾನ್ಯ ಸಂಗ್ರಹಣೆ",
                "summary": "ಸರಿಯಾದ ಒಣಗಿಸುವಿಕೆ ಮತ್ತು ಸ್ವಚ್ಛ ಸಂಗ್ರಹಣೆ ಶಿಲೀಂಧ್ರ ಮತ್ತು ಹುಳು ಹಾನಿಯನ್ನು ತಡೆಯುತ್ತದೆ.",
                "points": [
                    "ಧಾನ್ಯಗಳನ್ನು 12% ಕ್ಕಿಂತ ಕಡಿಮೆ ಮತ್ತು ಎಣ್ಣೆಕಾಳುಗಳನ್ನು 9–10% ತೇವಾಂಶಕ್ಕೆ ಒಣಗಿಸಿ.",
                    "ಚೀಲಗಳನ್ನು ಗೋಡೆಯಿಂದ ದೂರವಿಟ್ಟು ಮರದ ಹಲಗೆಗಳ ಮೇಲೆ ಜೋಡಿಸಿ.",
                    "ಗಾಳಿಯಾಡದ ಹರ್ಮೆಟಿಕ್ ಚೀಲಗಳು ರಾಸಾಯನಿಕವಿಲ್ಲದೆ ಕೀಟಗಳಿಂದ ರಕ್ಷಿಸುತ್ತವೆ.",
                ],
                "source": "ICAR-CIPHET ಸಂಗ್ರಹಣೆ ಮಾರ್ಗದರ್ಶಿ",
            },
            "hi": {
                "category": "भंडारण",
                "title": "सुरक्षित नमी स्तर और अनाज भंडारण",
                "summary": "अच्छी सुखाई और साफ भंडारण से फफूंद और घुन से होने वाले नुकसान को रोका जा सकता है।",
                "points": [
                    "भंडारण से पहले अनाज को 12% से कम और दलहन/तिलहन को 9–10% नमी तक सुखाएं।",
                    "बोरियों को दीवारों से हटाकर लकड़ी के पटियों (पैलेट) पर रखें।",
                    "एयरटाइट हरमेटिक बैग बिना रसायन के अनाज को कीड़ों से सुरक्षित रखते हैं।",
                ],
                "source": "ICAR-CIPHET / FAO भंडारण मार्गदर्शन",
            },
        },
    },
    {
        "id": "sustainable_farming",
        "icon": "bi-globe-asia-australia",
        "i18n": {
            "en": {
                "category": "Sustainable Farming",
                "title": "Climate-Resilient & Diversified Farm Planning",
                "summary": "Diversifying crops and conserving rainwater protects farm income against erratic monsoons.",
                "points": [
                    "Combine main crops with border trees, pulses, or vegetables to spread weather and price risk.",
                    "Harvest rainwater via farm ponds and contour bunding to recharge local groundwater.",
                    "Keep digital farm records of yields and expenses each season to make smarter choices next year.",
                ],
                "source": "NICRA / ICAR Climate Resilient Agriculture",
            },
            "kn": {
                "category": "ಸುಸ್ಥಿರ ಕೃಷಿ",
                "title": "ಹವಾಮಾನ ಸಹಿಷ್ಣು ಮತ್ತು ವೈವಿಧ್ಯಮಯ ಕೃಷಿ ಯೋಜನೆ",
                "summary": "ಬಹುಬೆಳೆ ಮತ್ತು ಮಳೆನೀರು ಕೊಯ್ಲು ಅನಿಶ್ಚಿತ ಮಳೆಯಲ್ಲೂ ರೈತರ ಆದಾಯವನ್ನು ರಕ್ಷಿಸುತ್ತದೆ.",
                "points": [
                    "ಒಂದೇ ಬೆಳೆಯ ಬದಲು ದ್ವಿದಳ ಧಾನ್ಯ, ತರಕಾರಿ ಮತ್ತು ಬದುಗಳ ಮರಗಳೊಂದಿಗೆ ವೈವಿಧ್ಯತೆ ಕಾಪಾಡಿ.",
                    "ಕೃಷಿ ಹೊಂಡಗಳ ಮೂಲಕ ಮಳೆನೀರು ಸಂಗ್ರಹಿಸಿ ಅಂತರ್ಜಲ ಹೆಚ್ಚಿಸಿ.",
                    "ಪ್ರತಿ ಹಂಗಾಮಿನ ಖರ್ಚು ಮತ್ತು ಇಳುವರಿಯ ಡಿಜಿಟಲ್ ದಾಖಲೆ ಇರಿಸಿ.",
                ],
                "source": "NICRA / ICAR ಸುಸ್ಥಿರ ಕೃಷಿ",
            },
            "hi": {
                "category": "टिकाऊ खेती",
                "title": "जलवायु-अनुकूल और विविध कृषि योजना",
                "summary": "फसल विविधीकरण और वर्षा जल संचयन अनियमित मानसून में भी किसान की आय सुरक्षित रखते हैं।",
                "points": [
                    "मौसम व बाजार जोखिम कम करने के लिए मुख्य फसल के साथ दलहन, सब्जी या मेड़ पर पेड़ लगाएं।",
                    "खेत तालाब (फार्म पॉन्ड) बनाकर वर्षा जल संचयन करें।",
                    "हर मौसम के खर्च और उपज का डिजिटल रिकॉर्ड रखें ताकि अगले वर्ष बेहतर निर्णय ले सकें।",
                ],
                "source": "NICRA / ICAR जलवायु अनुकूल कृषि",
            },
        },
    },
]


def get_knowledge_articles(lang: str = "en", category: str = "") -> list[dict]:
    lang = get_lang(lang)
    articles = []
    for item in KNOWLEDGE_ARTICLES:
        data = item["i18n"].get(lang, item["i18n"]["en"])
        if category and item["id"] != category:
            continue
        articles.append(
            {
                "id": item["id"],
                "icon": item["icon"],
                **data,
            }
        )
    return articles
