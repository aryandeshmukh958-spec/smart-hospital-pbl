"""Prescription explainer: a local knowledge base (no external AI service). Explains purpose and how the
prescription says to take each medicine, in English / Hindi / Marathi. It never invents doses."""
import re

L = {"en": 0, "hi": 1, "mr": 2}
FREQ = {"od": ("once a day", "दिन में एक बार", "दिवसातून एकदा"), "bd": ("twice a day", "दिन में दो बार", "दिवसातून दोनदा"),
        "tds": ("three times a day", "दिन में तीन बार", "दिवसातून तीनदा"), "qid": ("four times a day", "दिन में चार बार", "दिवसातून चारदा"),
        "hs": ("at bedtime", "सोते समय", "झोपण्यापूर्वी"), "sos": ("only when needed", "ज़रूरत पड़ने पर ही", "गरज असेल तेव्हाच"),
        "stat": ("immediately, one time", "तुरंत, एक बार", "लगेच, एकदा"), "ac": ("before food", "खाने से पहले", "जेवणापूर्वी"),
        "pc": ("after food", "खाने के बाद", "जेवणानंतर")}
ALIAS = {"bid": "bd", "tid": "tds"}
DOSE = ("dose", "खुराक", "मात्रा")
WHEN = (("in the morning", "in the afternoon", "at night"), ("सुबह", "दोपहर में", "रात को"), ("सकाळी", "दुपारी", "रात्री"))
DUR = ("for {n} {u}", "{n} {u} तक", "{n} {u} साठी")
UNITS = {"day": ("day(s)", "दिन", "दिवस"), "week": ("week(s)", "हफ़्ते", "आठवडे")}
STR = ("strength written", "लिखी ताकत", "लिहिलेली ताकद")
LBL = {"en": dict(how="How to take it (from your prescription)", none="No timing found in the text. Follow your doctor's instructions.",
                  unknown="Not recognised, ask your pharmacist:", empty="No known medicine found. Check the spelling or ask your pharmacist.",
                  disc="Simple explanation only. This is not medical advice; follow your doctor's instructions."),
       "hi": dict(how="कैसे लें (आपकी पर्ची के अनुसार)", none="टेक्स्ट में समय नहीं मिला। डॉक्टर के निर्देश मानें।",
                  unknown="पहचान नहीं हुई, फ़ार्मासिस्ट से पूछें:", empty="कोई ज्ञात दवा नहीं मिली। वर्तनी जाँचें या फ़ार्मासिस्ट से पूछें।",
                  disc="केवल सरल व्याख्या। यह चिकित्सीय सलाह नहीं है; डॉक्टर के निर्देश मानें।"),
       "mr": dict(how="कसे घ्यावे (तुमच्या चिठ्ठीनुसार)", none="मजकुरात वेळ सापडली नाही. डॉक्टरांच्या सूचना पाळा.",
                  unknown="ओळखता आले नाही, फार्मासिस्टला विचारा:", empty="ओळखीचे औषध सापडले नाही. स्पेलिंग तपासा किंवा फार्मासिस्टला विचारा.",
                  disc="फक्त सोपे स्पष्टीकरण. हा वैद्यकीय सल्ला नाही; डॉक्टरांच्या सूचना पाळा.")}

MEDS = [  # (aliases, display name, ((purpose, tip) en), (hi), (mr))
    (("paracetamol", "acetaminophen", "crocin", "dolo", "calpol"), "Paracetamol",
     ("Reduces fever and relieves mild to moderate pain.", "Do not take extra doses, or other medicines that also contain paracetamol, unless your doctor says so."),
     ("बुखार कम करती है और हल्के से मध्यम दर्द में राहत देती है।", "डॉक्टर के कहे बिना अतिरिक्त खुराक या पैरासिटामोल वाली दूसरी दवा न लें।"),
     ("ताप कमी करते आणि सौम्य ते मध्यम वेदनांमध्ये आराम देते.", "डॉक्टरांनी सांगितल्याशिवाय जास्त मात्रा किंवा पॅरासिटामॉल असलेले दुसरे औषध घेऊ नका.")),
    (("ibuprofen", "brufen"), "Ibuprofen",
     ("Relieves pain, swelling and fever.", "Take with or after food. Tell your doctor if you have stomach ulcers, kidney problems or asthma."),
     ("दर्द, सूजन और बुखार में राहत देती है।", "खाने के साथ या बाद में लें। पेट के अल्सर, किडनी की समस्या या अस्थमा हो तो डॉक्टर को बताएँ।"),
     ("वेदना, सूज आणि ताप कमी करते.", "जेवणासोबत किंवा नंतर घ्या. पोटात अल्सर, किडनीचा त्रास किंवा दमा असल्यास डॉक्टरांना सांगा.")),
    (("amoxicillin", "amoxycillin"), "Amoxicillin",
     ("An antibiotic for bacterial infections. It does not work on viral colds or flu.", "Finish the full course your doctor prescribed, even if you feel better."),
     ("बैक्टीरियल संक्रमण के लिए एंटीबायोटिक। वायरल सर्दी-ज़ुकाम में असर नहीं करती।", "डॉक्टर द्वारा बताया गया पूरा कोर्स पूरा करें, चाहे आप बेहतर महसूस करें।"),
     ("जीवाणू संसर्गावरील प्रतिजैविक. व्हायरल सर्दी-तापावर उपयोगी नाही.", "बरे वाटले तरी डॉक्टरांनी सांगितलेला पूर्ण कोर्स पूर्ण करा.")),
    (("azithromycin", "azithral", "azee"), "Azithromycin",
     ("An antibiotic for certain bacterial infections.", "Take exactly as prescribed and complete the course."),
     ("कुछ बैक्टीरियल संक्रमणों के लिए एंटीबायोटिक।", "बताए अनुसार ही लें और कोर्स पूरा करें।"),
     ("काही जीवाणू संसर्गांवरील प्रतिजैविक.", "सांगितल्याप्रमाणेच घ्या आणि कोर्स पूर्ण करा.")),
    (("cetirizine", "levocetirizine"), "Cetirizine",
     ("Relieves allergy symptoms like sneezing, runny nose and itching.", "May cause sleepiness. Avoid driving if you feel drowsy."),
     ("छींक, नाक बहना और खुजली जैसी एलर्जी में राहत देती है।", "नींद आ सकती है। ऊँघ महसूस हो तो गाड़ी न चलाएँ।"),
     ("शिंका, नाक गळणे आणि खाज अशा अॅलर्जीमध्ये आराम देते.", "झोप येऊ शकते. गुंगी वाटल्यास वाहन चालवू नका.")),
    (("pantoprazole", "omeprazole", "rabeprazole", "esomeprazole"), "Pantoprazole / Omeprazole",
     ("Reduces stomach acid. Used for acidity, heartburn and ulcers.", "Usually taken before a meal, often on an empty stomach. Follow the timing your doctor gave."),
     ("पेट में एसिड कम करती है; एसिडिटी, सीने की जलन और अल्सर में दी जाती है।", "आमतौर पर खाने से पहले, अक्सर खाली पेट ली जाती है। डॉक्टर का बताया समय मानें।"),
     ("पोटातील आम्ल कमी करते; आम्लपित्त, छातीत जळजळ आणि अल्सरसाठी दिले जाते.", "सहसा जेवणापूर्वी, अनेकदा रिकाम्या पोटी घेतात. डॉक्टरांनी सांगितलेली वेळ पाळा.")),
    (("metformin", "glycomet"), "Metformin",
     ("Helps control blood sugar in type 2 diabetes.", "Usually taken with or after meals to reduce stomach upset. Do not stop on your own."),
     ("टाइप 2 डायबिटीज़ में ब्लड शुगर को नियंत्रित करने में मदद करती है।", "पेट की गड़बड़ी कम करने के लिए आमतौर पर खाने के साथ या बाद में लें। खुद से बंद न करें।"),
     ("टाइप 2 मधुमेहात रक्तातील साखर नियंत्रित ठेवण्यास मदत करते.", "पोटाचा त्रास कमी करण्यासाठी सहसा जेवणासोबत किंवा नंतर घ्या. स्वतःहून बंद करू नका.")),
    (("amlodipine",), "Amlodipine",
     ("Lowers high blood pressure.", "Take at the same time every day. Do not stop suddenly without asking your doctor."),
     ("हाई ब्लड प्रेशर कम करती है।", "रोज़ एक ही समय पर लें। डॉक्टर से पूछे बिना अचानक बंद न करें।"),
     ("उच्च रक्तदाब कमी करते.", "रोज एकाच वेळी घ्या. डॉक्टरांना विचारल्याशिवाय अचानक बंद करू नका.")),
    (("ors", "oral rehydration"), "ORS",
     ("Replaces water and salts lost in diarrhoea or vomiting.", "Mix one packet in the amount of clean water printed on it. Sip often. Do not add extra sugar or salt."),
     ("दस्त या उल्टी में खोए पानी और नमक की पूर्ति करता है।", "एक पैकेट को उस पर लिखी मात्रा के साफ़ पानी में घोलें। थोड़ा-थोड़ा बार-बार पिएँ। अलग से चीनी या नमक न डालें।"),
     ("जुलाब किंवा उलटीमुळे गेलेले पाणी आणि क्षार भरून काढते.", "एक पाकीट त्यावर लिहिलेल्या प्रमाणात स्वच्छ पाण्यात मिसळा. थोडे थोडे वारंवार प्या. वेगळी साखर किंवा मीठ घालू नका.")),
    (("vitamin d", "cholecalciferol"), "Vitamin D",
     ("A supplement for vitamin D deficiency and bone health.", "Follow the schedule given (daily or weekly). Do not take extra on your own."),
     ("विटामिन D की कमी और हड्डियों की सेहत के लिए सप्लीमेंट।", "बताए गए कार्यक्रम (रोज़ या साप्ताहिक) के अनुसार लें। खुद से ज़्यादा न लें।"),
     ("व्हिटॅमिन D ची कमतरता आणि हाडांच्या आरोग्यासाठी पूरक.", "सांगितलेल्या वेळापत्रकानुसार (रोज किंवा साप्ताहिक) घ्या. स्वतःहून जास्त घेऊ नका.")),
]


def ocr(file_storage):
    """Optional: needs pillow + pytesseract + the Tesseract program. Returns None if unavailable."""
    try:
        from PIL import Image
        import pytesseract
        return pytesseract.image_to_string(Image.open(file_storage.stream))
    except Exception:
        return None


def _how(line, i):
    low, parts = line.lower(), []
    m = re.search(r"\b(\d)\s*-\s*(\d)\s*-\s*(\d)\b", low)
    if m:
        doses = [f"{n} {DOSE[i]} {WHEN[i][k]}" for k, n in enumerate(m.groups()) if n != "0"]
        if doses:
            parts.append(", ".join(doses))
    seen = []
    for tok in re.findall(r"[a-z]+", low):
        code = ALIAS.get(tok, tok)
        if code in FREQ and code not in seen:
            seen.append(code)
    if re.search(r"after (food|meals?|eating)", low) and "pc" not in seen:
        seen.append("pc")
    if re.search(r"before (food|meals?)|empty stomach", low) and "ac" not in seen:
        seen.append("ac")
    parts += [FREQ[c][i] for c in seen]
    d = re.search(r"\b(\d{1,3})\s*(day|week)s?\b", low)
    if d:
        parts.append(DUR[i].format(n=d.group(1), u=UNITS[d.group(2)][i]))
    s = re.search(r"\b(\d+(?:\.\d+)?)\s*(mg|mcg|g|ml|iu)\b", low)
    if s:
        parts.append(f"{STR[i]}: {s.group(1)}{s.group(2)}")
    return parts


def explain(text, lang="en"):
    lang = lang if lang in L else "en"
    i, lb = L[lang], LBL[lang]
    items, unknown = [], []
    for line in re.split(r"[\n;]+", text):
        low = line.lower()
        found = [m for m in MEDS if any(re.search(rf"\b{re.escape(a)}\b", low) for a in m[0])]
        if not found:
            if re.search(r"\b(tab|tablet|cap|capsule|syp|syrup|inj|drops?)\b", low):
                unknown.append(line.strip()[:80])
            continue
        how = _how(line, i) if len(found) == 1 else []
        for m in found:
            items.append({"name": m[1], "purpose": m[2 + i][0], "tip": m[2 + i][1], "how": how})
    return {"items": items, "unknown": unknown, "labels": lb, "lang": lang}
