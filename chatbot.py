"""Multilingual (English / Marathi / Hindi, Devanagari + Romanized) rule-based assistant. Answers come from the database."""
import re

DEV = re.compile(r"[\u0900-\u097f]")
MR_MARK = ["aahe", "aahet", "kothe", "kay", "dukhtay", "dukhat", "aala", "aalay", "karaychi", "karaychay", "pahije", "tumhi", "majha",
           "आहे", "आहेत", "काय", "कुठे", "मला", "दुखतंय", "दुखत", "तुम्ही", "पाहिजे", "करायची", "माझ", "करा", "वेळा", "उपलब्धता"]
HI_MARK = ["hai", "hain", "kahan", "kya", "mujhe", "mera", "meri", "karna", "karni", "chahiye", "dard", "bukhar", "nahi", "aap", "bataiye",
           "है", "हैं", "कहाँ", "कहां", "क्या", "मुझे", "मेरा", "चाहिए", "आप", "करना", "दर्द", "नहीं", "करें", "समय"]

EMERGENCY = ["emergency", "ambulance", "unconscious", "not breathing", "can't breathe", "cannot breathe", "heart attack", "chest pain",
             "stroke", "seizure", "heavy bleeding", "poison", "accident", "overdose", "chhati dukh", "chhatit dukh", "saans nahi", "behosh",
             "apghat", "apaghat", "आपत्कालीन", "आपातकालीन", "इमरजेंसी", "एम्बुलेंस", "रुग्णवाहिका", "अॅम्ब्युलन्स", "छातीत", "छाती में",
             "बेशुद्ध", "बेहोश", "सांस नहीं", "अपघात", "दुर्घटना", "दौरा", "विष"]
SYMPTOMS = {
    "Cardiology": ["heart", "palpitation", "blood pressure", "bp", "hriday", "cardiology", "हृदय", "हार्ट", "धडधड"],
    "General Medicine": ["fever", "cough", "cold", "flu", "diabetes", "sugar", "vomit", "weakness", "tap", "taap", "bukhar", "khokla", "khansi",
                         "ulti", "general", "ताप", "बुखार", "खोकला", "खांसी", "सर्दी", "उलटी", "अशक्तपणा", "कमजोरी"],
    "Pediatrics": ["child", "baby", "infant", "kid", "newborn", "toddler", "mul", "mulga", "baccha", "bacha", "bachcha", "pediatric", "pediatrics",
                   "बच्चा", "बच्चे", "मूल", "मुलगा", "लहान"],
    "Orthopedics": ["bone", "fracture", "joint", "knee", "back pain", "sprain", "haad", "hadd", "gudgha", "kamar", "ortho", "orthopedics",
                    "पाठ", "हाड", "हड्डी", "गुडघा", "कमर"],
    "Neurology": ["headache", "migraine", "numb", "dizzy", "memory", "dok", "sardard", "chakkar", "neurology", "सिरदर्द", "डोकेदुखी", "डोके", "चक्कर"],
    "Dermatology": ["skin", "rash", "acne", "itch", "hair", "allergy", "twacha", "tvacha", "khaj", "khujli", "pimple", "dermatology",
                    "त्वचा", "खाज", "खुजली"],
}
ALIASES = {"ravi shekhar sir": ["ravi", "shekhar", "रवि", "शेखर"], "killare sir": ["killare", "kille", "किल्लारे", "किलारे"],
           "mohod sir": ["mohod", "मोहोड", "मोहड"], "tupkari sir": ["tupkari", "तुपकरी", "टुपकरी"],
           "gube sir": ["gube", "गुबे", "गुब्बे"], "aryan deshmukh": ["aryan", "deshmukh", "आर्यन", "देशमुख"]}
K_VISIT = ["visit", "bhet", "भेटीच्या", "भेटीची", "भेटी", "मिलने", "मुलाकात"]
K_BEDS = ["bed", "ward", "icu", "admit", "attendant", "बेड", "वॉर्ड", "वार्ड", "खाट", "भरती", "आईसीयू", "आयसीयू"]
K_BOOK = ["appointment", "book", "schedule", "slot", "consult", "karaychi", "karaychay", "अपॉइंटमेंट", "अपॉईंटमेंट", "बुक", "बुकिंग"]
K_CONTACT = ["contact", "phone", "number", "call", "reception", "blood", "संपर्क", "नंबर", "क्रमांक", "फोन", "फ़ोन"]
K_DOC = ["doctor", "teacher", "specialist", "dr", "sir", "shikshak", "शिक्षक", "डॉक्टर", "डाक्टर"]
K_DEPT = ["department", "service", "specialt", "vibhag", "विभाग"]
K_HI = ["hello", "hi", "hey", "hii", "namaste", "namaskar", "salam", "good morning", "good evening", "नमस्कार", "नमस्ते"]
K_THANKS = ["thank", "thanks", "dhanyavad", "shukriya", "धन्यवाद", "शुक्रिया", "आभारी"]

CHIPS = {
    "en": ["Departments", "Bed availability", "Visiting hours", "Book appointment", "Emergency numbers"],
    "mr": ["विभाग", "बेड उपलब्धता", "भेटीच्या वेळा", "अपॉइंटमेंट बुक करा", "आपत्कालीन क्रमांक"],
    "hi": ["विभाग", "बेड उपलब्धता", "मिलने का समय", "अपॉइंटमेंट बुक करें", "आपातकालीन नंबर"],
}
DN = {"mr": {"Cardiology": "हृदयरोग विभाग", "General Medicine": "सामान्य औषधोपचार", "Pediatrics": "बालरोग विभाग",
             "Orthopedics": "अस्थिरोग विभाग", "Neurology": "मज्जासंस्था विभाग", "Dermatology": "त्वचारोग विभाग"},
      "hi": {"Cardiology": "हृदय रोग विभाग", "General Medicine": "सामान्य चिकित्सा", "Pediatrics": "बाल रोग विभाग",
             "Orthopedics": "हड्डी रोग विभाग", "Neurology": "न्यूरोलॉजी विभाग", "Dermatology": "त्वचा रोग विभाग"}}

T = {
    "en": dict(
        greet="Hello! I'm the hospital assistant. Ask about teachers, departments, beds, visiting hours or emergency numbers.",
        emerg="This may be an emergency. Call now, do not wait for chat.", tail="Stay with the patient and keep them calm until help arrives.",
        teacher="{name}, {dept}.\nDays: {days}, {start}-{end}\nRoom: {room}\nPhone: {phone}",
        dept="{name} is on the {floor}. Phone: {phone}.\nServices: {services}.\nTeachers:\n{docs}",
        beds="Current bed availability:\n{lines}\nCounts are updated by ward staff. Call the nurse station to confirm.",
        bed="• {name} ({floor}): {a} of {b} beds free", visit="Visiting hours:",
        book="To book: open the Book tab, pick a teacher and date, choose a free time slot, then enter your name and phone.",
        doc="Tell me a teacher's name, a department or your symptom (for example 'skin rash') and I will help.",
        depts="Our departments: {names}.\nAsk about any one for floor, phone and teachers.",
        thanks="You're welcome. Get well soon.",
        fallback="I'm not sure about that. I can help with teachers, departments, appointments, beds, visiting hours and emergency numbers. For medical advice, please speak to a doctor.",
        empty="Please type your question."),
    "mr": dict(
        greet="नमस्कार! मी रुग्णालय सहाय्यक आहे. शिक्षक, विभाग, बेड, भेटीच्या वेळा किंवा आपत्कालीन क्रमांकाबद्दल विचारा.",
        emerg="ही आपत्कालीन स्थिती असू शकते. आत्ताच फोन करा, चॅटची वाट पाहू नका.", tail="मदत येईपर्यंत रुग्णाजवळ थांबा आणि त्यांना शांत ठेवा.",
        teacher="{name}, {dept}.\nदिवस: {days}, {start}-{end}\nखोली: {room}\nफोन: {phone}",
        dept="{name} {floor} येथे आहे. फोन: {phone}.\nसेवा: {services}.\nशिक्षक:\n{docs}",
        beds="सध्याची बेड उपलब्धता:\n{lines}\nआकडे वॉर्ड कर्मचारी अद्ययावत करतात. खात्रीसाठी नर्स स्टेशनला फोन करा.",
        bed="• {name} ({floor}): {b} पैकी {a} बेड रिकामे", visit="भेटीच्या वेळा:",
        book="बुक करण्यासाठी: 'बुकिंग' टॅब उघडा, शिक्षक आणि तारीख निवडा, रिकामी वेळ निवडा, मग नाव आणि फोन नंबर टाका.",
        doc="शिक्षकाचे नाव, विभाग किंवा तुमचा त्रास सांगा (उदा. 'dok dukhtay'), मी मदत करतो.",
        depts="आमचे विभाग: {names}.\nमजला, फोन आणि शिक्षकांसाठी कोणत्याही विभागाबद्दल विचारा.",
        thanks="धन्यवाद! लवकर बरे व्हा.",
        fallback="मला हे समजले नाही. मी शिक्षक, विभाग, अपॉइंटमेंट, बेड, भेटीच्या वेळा आणि आपत्कालीन क्रमांकात मदत करू शकतो. वैद्यकीय सल्ल्यासाठी कृपया डॉक्टरांना भेटा.",
        empty="कृपया तुमचा प्रश्न लिहा."),
    "hi": dict(
        greet="नमस्ते! मैं अस्पताल सहायक हूँ। शिक्षक, विभाग, बेड, मिलने का समय या आपातकालीन नंबर के बारे में पूछें।",
        emerg="यह आपातकालीन स्थिति हो सकती है। अभी कॉल करें, चैट का इंतज़ार न करें।", tail="मदद आने तक मरीज़ के पास रहें और उन्हें शांत रखें।",
        teacher="{name}, {dept}।\nदिन: {days}, {start}-{end}\nकमरा: {room}\nफ़ोन: {phone}",
        dept="{name} {floor} पर है। फ़ोन: {phone}।\nसेवाएँ: {services}।\nशिक्षक:\n{docs}",
        beds="अभी बेड की उपलब्धता:\n{lines}\nआँकड़े वार्ड स्टाफ़ अपडेट करता है। पक्का करने के लिए नर्स स्टेशन को कॉल करें।",
        bed="• {name} ({floor}): {b} में से {a} बेड खाली", visit="मिलने का समय:",
        book="बुक करने के लिए: 'बुकिंग' टैब खोलें, शिक्षक और तारीख चुनें, खाली समय चुनें, फिर नाम और फ़ोन नंबर डालें।",
        doc="शिक्षक का नाम, विभाग या अपनी तकलीफ़ बताइए (जैसे 'सिरदर्द'), मैं मदद करूँगा।",
        depts="हमारे विभाग: {names}।\nमंज़िल, फ़ोन और शिक्षकों के लिए किसी भी विभाग के बारे में पूछें।",
        thanks="धन्यवाद! जल्दी स्वस्थ हों।",
        fallback="मुझे यह समझ नहीं आया। मैं शिक्षक, विभाग, अपॉइंटमेंट, बेड, मिलने के समय और आपातकालीन नंबर में मदद कर सकता हूँ। चिकित्सीय सलाह के लिए कृपया डॉक्टर से मिलें।",
        empty="कृपया अपना प्रश्न लिखें।"),
}


def _has(t, words):
    """Latin words <=3 chars and Devanagari words <=3 chars must match whole words; longer ones may match inside a word."""
    tk = set(re.findall(r"[a-z\u0900-\u097f']+", t))
    return any((w in tk) if len(w) <= 3 else (w in t) for w in words)


def detect(t, ui):
    mr = sum(_has(t, [w]) for w in MR_MARK)
    hi = sum(_has(t, [w]) for w in HI_MARK)
    pref = ui if ui in ("mr", "hi") else None
    if mr or hi:
        return pref or "hi" if mr == hi else ("mr" if mr > hi else "hi")
    return (pref or "hi") if DEV.search(t) else "en"


def reply(message, db, ui="en"):
    t = re.sub(r"\s+", " ", message.lower().strip())
    lang = detect(t, ui)
    s, chips = T[lang], CHIPS[lang]
    dn = lambda n: DN.get(lang, {}).get(n, n)
    out = lambda text, c=None: {"reply": text, "suggestions": c or chips, "lang": lang}
    if not t:
        return out(s["empty"])

    if _has(t, EMERGENCY):                                       # 1. emergencies always win
        rows = db.execute("SELECT label, phone FROM emergency_contacts ORDER BY priority LIMIT 3").fetchall()
        return out(s["emerg"] + "\n" + "\n".join(f"• {r['label']}: {r['phone']}" for r in rows) + "\n" + s["tail"], chips[:1] + chips[3:4])

    for d in db.execute("SELECT d.*, p.name AS dept FROM doctors d JOIN departments p ON p.id = d.department_id"):   # 2. teacher lookup
        if _has(t, ALIASES.get(d["name"].lower(), [])):
            return out(s["teacher"].format(name=d["name"], dept=dn(d["dept"]), days=d["days"], start=d["start_time"],
                                           end=d["end_time"], room=d["room"], phone=d["phone"]))

    wants_ward = _has(t, K_VISIT) or _has(t, K_BEDS)
    depts = db.execute("SELECT * FROM departments").fetchall()
    matched = [d for d in depts if d["name"].lower() in t]
    if not matched:
        for name, words in SYMPTOMS.items():
            if _has(t, words):
                matched = [d for d in depts if d["name"] == name]
                break
    if matched and not wants_ward:                               # 3. department / symptom
        d = matched[0]
        docs = db.execute("SELECT name, days, start_time, end_time, phone FROM doctors WHERE department_id=?", (d["id"],)).fetchall()
        lines = "\n".join(f"• {x['name']}: {x['days']}, {x['start_time']}-{x['end_time']}, {x['phone']}" for x in docs)
        return out(s["dept"].format(name=dn(d["name"]), floor=d["floor"], phone=d["phone"], services=d["services"], docs=lines))

    if _has(t, K_VISIT):
        w = db.execute("SELECT name, visiting_hours FROM wards").fetchall()
        return out(s["visit"] + "\n" + "\n".join(f"• {x['name']}: {x['visiting_hours']}" for x in w))
    if _has(t, K_BEDS):
        w = db.execute("SELECT * FROM wards").fetchall()
        lines = "\n".join(s["bed"].format(name=x["name"], floor=x["floor"], a=x["available_beds"], b=x["total_beds"]) for x in w)
        return out(s["beds"].format(lines=lines))
    if _has(t, K_BOOK):
        return out(s["book"])
    if _has(t, K_CONTACT):
        r = db.execute("SELECT label, phone FROM emergency_contacts ORDER BY priority").fetchall()
        return out("\n".join(f"• {x['label']}: {x['phone']}" for x in r))
    if _has(t, K_DOC):
        return out(s["doc"])
    if _has(t, K_DEPT):
        return out(s["depts"].format(names=", ".join(dn(d["name"]) for d in depts)))
    if _has(t, K_HI):
        return out(s["greet"])
    if _has(t, K_THANKS):
        return out(s["thanks"])
    return out(s["fallback"])


def triage(name, bpm, fall, lat, lng, reasons, doctor, amb, eta):
    """Rule-based triage note for the doctor dashboard. Not a diagnosis."""
    cardiac = bpm > 140 or bpm < 45
    sev = "CRITICAL" if (cardiac and (fall or bpm > 160 or bpm < 40)) else "HIGH"
    if bpm > 140:
        sus, prep = "possible tachyarrhythmia / cardiac event", "ECG, IV access, oxygen and defibrillator on standby"
    elif bpm < 45:
        sus, prep = "possible bradycardia / fainting (syncope)", "ECG, IV access, oxygen, check blood glucose"
    else:
        sus, prep = "fall with possible injury", "airway-breathing-circulation check, head/spine and fracture assessment"
    where = f"https://maps.google.com/?q={lat},{lng}" if lat is not None and lng is not None else "not available"
    ambulance = f"{amb} dispatched (ETA ~{eta} min, simulated)" if amb else "none free - call the national emergency number now"
    text = "\n".join([f"[{sev}] Auto-SOS from {name}.", f"Trigger: {'; '.join(reasons)}.", f"Suspected: {sus}.",
                      f"Location: {where}", f"Ambulance: {ambulance}", f"Assigned doctor: {doctor}.", f"Prepare: {prep}.",
                      "Generated by rule-based triage from watch data. Not a diagnosis; a clinician must verify."])
    return sev, text
