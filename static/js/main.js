"use strict";
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const tel = (p) => "tel:" + String(p).replace(/[^\d+]/g, "");
const waLink = (phone, text) => `https://wa.me/91${String(phone).replace(/\D/g, "").slice(-10)}?text=${encodeURIComponent(text)}`;

/* ---------- Translations (UI text). Names of departments/wards/contacts are mapped in NAMES. ---------- */
const I18N = {
  en: { sub: "Smart patient assistant", sos: "Emergency help", tab_departments: "Departments", tab_doctors: "Teachers", tab_wards: "Wards", tab_book: "Book", tab_emergency: "Emergency",
    h_departments: "Find the right department", search_ph: "Search by name or service, e.g. ECG", h_doctors: "Our teachers", lbl_dept: "Department", all_depts: "All departments",
    h_wards: "Ward information", wards_note: "Bed counts are updated by ward staff. Call the nurse station to confirm before you travel.", h_book: "Book an appointment",
    lbl_doctor: "Teacher", choose_doctor: "Choose a teacher", lbl_date: "Date", lbl_slot: "Time slot", slot_hint: "Choose a teacher and date first.", lbl_name: "Student name",
    lbl_phone: "Phone number", lbl_reason: "Message / reason (optional)", btn_confirm: "Confirm appointment", h_emergency: "Emergency contacts",
    emergency_note: "If someone is not breathing, is unconscious or is bleeding heavily, call now.", chat_open: "Ask assistant", chat_title: "Patient assistant", chat_ph: "Type your question",
    chat_send: "Send", chat_disc: "General information only. Not medical advice.", chat_hello: "Hello! Ask me about teachers, departments, beds, visiting hours or emergency numbers.",
    call: "Call", nurse: "Nurse station", visiting: "Visiting", beds_free: "{a} of {b} beds free", st_ok: "Beds available", st_low: "Few beds left", st_full: "Ward full",
    book_btn: "Book appointment", exp: "{n} years experience", room: "Room", services: "Services", no_dept: "No department matches \"{q}\". Try a shorter word.",
    no_slots: "No free slots on this date. This teacher works on {d}.", pick_slot: "Pick a time slot.", confirmed: "Confirmed: {doc}, {date} at {time}, {room}. Booking number {id}.",
    wa_btn: "Send direct WhatsApp alert to Sir", err: "Something went wrong. Try again." },
  mr: { sub: "स्मार्ट रुग्ण सहाय्यक", sos: "आपत्कालीन मदत", tab_departments: "विभाग", tab_doctors: "शिक्षक", tab_wards: "वॉर्ड", tab_book: "बुकिंग", tab_emergency: "आपत्कालीन",
    h_departments: "योग्य विभाग शोधा", search_ph: "नाव किंवा सेवा शोधा, उदा. ECG", h_doctors: "आमचे शिक्षक", lbl_dept: "विभाग", all_depts: "सर्व विभाग",
    h_wards: "वॉर्ड माहिती", wards_note: "बेडची संख्या वॉर्ड कर्मचारी अद्ययावत करतात. येण्यापूर्वी नर्स स्टेशनला फोन करून खात्री करा.", h_book: "अपॉइंटमेंट बुक करा",
    lbl_doctor: "शिक्षक", choose_doctor: "शिक्षक निवडा", lbl_date: "तारीख", lbl_slot: "वेळ", slot_hint: "आधी शिक्षक आणि तारीख निवडा.", lbl_name: "विद्यार्थ्याचे नाव",
    lbl_phone: "फोन नंबर", lbl_reason: "संदेश / कारण (ऐच्छिक)", btn_confirm: "अपॉइंटमेंट निश्चित करा", h_emergency: "आपत्कालीन संपर्क",
    emergency_note: "कोणी श्वास घेत नसेल, बेशुद्ध असेल किंवा खूप रक्तस्राव होत असेल तर लगेच फोन करा.", chat_open: "सहाय्यकाला विचारा", chat_title: "रुग्ण सहाय्यक", chat_ph: "तुमचा प्रश्न लिहा",
    chat_send: "पाठवा", chat_disc: "फक्त सामान्य माहिती. वैद्यकीय सल्ला नाही.", chat_hello: "नमस्कार! शिक्षक, विभाग, बेड, भेटीच्या वेळा किंवा आपत्कालीन क्रमांकाबद्दल विचारा.",
    call: "फोन करा", nurse: "नर्स स्टेशन", visiting: "भेटीची वेळ", beds_free: "{b} पैकी {a} बेड रिकामे", st_ok: "बेड उपलब्ध", st_low: "थोडेच बेड शिल्लक", st_full: "वॉर्ड भरलेला",
    book_btn: "अपॉइंटमेंट बुक करा", exp: "{n} वर्षांचा अनुभव", room: "खोली", services: "सेवा", no_dept: "\"{q}\" शी जुळणारा विभाग नाही. लहान शब्द वापरून पहा.",
    no_slots: "या तारखेला वेळ उपलब्ध नाही. हे शिक्षक {d} रोजी उपलब्ध असतात.", pick_slot: "वेळ निवडा.", confirmed: "निश्चित: {doc}, {date} रोजी {time}, {room}. बुकिंग क्रमांक {id}.",
    wa_btn: "सरांना थेट WhatsApp अलर्ट पाठवा", err: "काहीतरी चुकले. पुन्हा प्रयत्न करा." },
  hi: { sub: "स्मार्ट रोगी सहायक", sos: "आपातकालीन मदद", tab_departments: "विभाग", tab_doctors: "शिक्षक", tab_wards: "वार्ड", tab_book: "बुकिंग", tab_emergency: "आपातकालीन",
    h_departments: "सही विभाग खोजें", search_ph: "नाम या सेवा खोजें, जैसे ECG", h_doctors: "हमारे शिक्षक", lbl_dept: "विभाग", all_depts: "सभी विभाग",
    h_wards: "वार्ड जानकारी", wards_note: "बेड की संख्या वार्ड स्टाफ़ अपडेट करता है। आने से पहले नर्स स्टेशन को कॉल करके पक्का करें।", h_book: "अपॉइंटमेंट बुक करें",
    lbl_doctor: "शिक्षक", choose_doctor: "शिक्षक चुनें", lbl_date: "तारीख", lbl_slot: "समय", slot_hint: "पहले शिक्षक और तारीख चुनें।", lbl_name: "विद्यार्थी का नाम",
    lbl_phone: "फ़ोन नंबर", lbl_reason: "संदेश / कारण (वैकल्पिक)", btn_confirm: "अपॉइंटमेंट पक्का करें", h_emergency: "आपातकालीन संपर्क",
    emergency_note: "अगर कोई साँस नहीं ले रहा, बेहोश है या बहुत खून बह रहा है, तो तुरंत कॉल करें।", chat_open: "सहायक से पूछें", chat_title: "रोगी सहायक", chat_ph: "अपना प्रश्न लिखें",
    chat_send: "भेजें", chat_disc: "केवल सामान्य जानकारी। चिकित्सीय सलाह नहीं।", chat_hello: "नमस्ते! शिक्षक, विभाग, बेड, मिलने के समय या आपातकालीन नंबर के बारे में पूछें।",
    call: "कॉल करें", nurse: "नर्स स्टेशन", visiting: "मिलने का समय", beds_free: "{b} में से {a} बेड खाली", st_ok: "बेड उपलब्ध", st_low: "कुछ ही बेड बचे", st_full: "वार्ड भरा हुआ",
    book_btn: "अपॉइंटमेंट बुक करें", exp: "{n} वर्ष का अनुभव", room: "कमरा", services: "सेवाएँ", no_dept: "\"{q}\" से मेल खाता कोई विभाग नहीं। छोटा शब्द आज़माएँ।",
    no_slots: "इस तारीख को कोई समय खाली नहीं। ये शिक्षक {d} को उपलब्ध रहते हैं।", pick_slot: "समय चुनें।", confirmed: "पक्का: {doc}, {date} को {time}, {room}। बुकिंग नंबर {id}।",
    wa_btn: "सर को सीधा WhatsApp अलर्ट भेजें", err: "कुछ गलत हो गया। फिर कोशिश करें।" },
};
const NAMES = {
  mr: { "Cardiology": "हृदयरोग विभाग", "General Medicine": "सामान्य औषधोपचार", "Pediatrics": "बालरोग विभाग", "Orthopedics": "अस्थिरोग विभाग", "Neurology": "मज्जासंस्था विभाग", "Dermatology": "त्वचारोग विभाग",
    "General Ward (Male)": "सामान्य वॉर्ड (पुरुष)", "General Ward (Female)": "सामान्य वॉर्ड (महिला)", "Pediatric Ward": "बाल वॉर्ड", "Maternity Ward": "प्रसूती वॉर्ड", "ICU": "आयसीयू",
    "Hospital Emergency Room (24/7)": "रुग्णालय आपत्कालीन कक्ष (२४/७)", "Ambulance": "रुग्णवाहिका", "National Emergency Number": "राष्ट्रीय आपत्कालीन क्रमांक",
    "Blood Bank (24/7)": "रक्तपेढी (२४/७)", "Poison Control": "विष नियंत्रण केंद्र", "Hospital Reception": "रुग्णालय स्वागत कक्ष" },
  hi: { "Cardiology": "हृदय रोग विभाग", "General Medicine": "सामान्य चिकित्सा", "Pediatrics": "बाल रोग विभाग", "Orthopedics": "हड्डी रोग विभाग", "Neurology": "न्यूरोलॉजी विभाग", "Dermatology": "त्वचा रोग विभाग",
    "General Ward (Male)": "सामान्य वार्ड (पुरुष)", "General Ward (Female)": "सामान्य वार्ड (महिला)", "Pediatric Ward": "बाल वार्ड", "Maternity Ward": "प्रसूति वार्ड", "ICU": "आईसीयू",
    "Hospital Emergency Room (24/7)": "अस्पताल आपातकालीन कक्ष (24/7)", "Ambulance": "एम्बुलेंस", "National Emergency Number": "राष्ट्रीय आपातकालीन नंबर",
    "Blood Bank (24/7)": "ब्लड बैंक (24/7)", "Poison Control": "विष नियंत्रण केंद्र", "Hospital Reception": "अस्पताल स्वागत कक्ष" },
};
const DAYN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const DAYS = { mr: ["सोम", "मंगळ", "बुध", "गुरु", "शुक्र", "शनि", "रवि"], hi: ["सोम", "मंगल", "बुध", "गुरु", "शुक्र", "शनि", "रवि"] };
const CHIPS = {
  en: ["Departments", "Bed availability", "Visiting hours", "Book appointment", "Emergency numbers"],
  mr: ["विभाग", "बेड उपलब्धता", "भेटीच्या वेळा", "अपॉइंटमेंट बुक करा", "आपत्कालीन क्रमांक"],
  hi: ["विभाग", "बेड उपलब्धता", "मिलने का समय", "अपॉइंटमेंट बुक करें", "आपातकालीन नंबर"],
};

const X = {
  en: { tab_resources: "Blood & Beds", tab_explain: "Explain Rx", watch_link: "Smartwatch SOS demo", q_now: "Now serving", q_wait: "{n} waiting, about {m} min",
    h_resources: "Live beds & blood bank", g_icu: "ICU beds", g_general: "General beds", g_maternity: "Maternity beds", h_blood: "Blood bank stock", units: "{n} units", call_blood: "Call blood bank",
    h_explain: "Prescription explainer", explain_note: "Simple explanation only. Always follow your doctor's instructions.", explain_ph: "Paste prescription text, e.g. Tab Paracetamol 500mg 1-0-1 x 3 days after food",
    explain_file: "Or upload a photo (needs OCR on the server)", explain_btn: "Explain", pass_title: "Digital appointment pass", pass_token: "Token", pass_print: "Print / save as PDF",
    pass_scan: "Show this QR at reception", pass_wait: "Estimated wait: about {m} min", pass_patient: "Patient", pass_doctor: "Teacher", pass_slot: "Slot" },
  mr: { tab_resources: "रक्त आणि बेड", tab_explain: "औषध माहिती", watch_link: "स्मार्टवॉच SOS डेमो", q_now: "आता सुरू", q_wait: "{n} प्रतीक्षेत, सुमारे {m} मिनिटे",
    h_resources: "बेड आणि रक्तपेढी (लाइव्ह)", g_icu: "आयसीयू बेड", g_general: "सामान्य बेड", g_maternity: "प्रसूती बेड", h_blood: "रक्तपेढी साठा", units: "{n} युनिट", call_blood: "रक्तपेढीला फोन करा",
    h_explain: "औषध चिठ्ठी समजावणी", explain_note: "फक्त सोपे स्पष्टीकरण. नेहमी डॉक्टरांच्या सूचना पाळा.", explain_ph: "चिठ्ठीतील मजकूर पेस्ट करा, उदा. Tab Paracetamol 500mg 1-0-1 x 3 days after food",
    explain_file: "किंवा फोटो अपलोड करा (सर्व्हरवर OCR आवश्यक)", explain_btn: "समजावून सांगा", pass_title: "डिजिटल अपॉइंटमेंट पास", pass_token: "टोकन", pass_print: "प्रिंट / PDF म्हणून सेव्ह करा",
    pass_scan: "रिसेप्शनवर हा QR दाखवा", pass_wait: "अंदाजे प्रतीक्षा: सुमारे {m} मिनिटे", pass_patient: "रुग्ण", pass_doctor: "शिक्षक", pass_slot: "वेळ" },
  hi: { tab_resources: "रक्त और बेड", tab_explain: "दवा समझें", watch_link: "स्मार्टवॉच SOS डेमो", q_now: "अभी चल रहा", q_wait: "{n} प्रतीक्षा में, लगभग {m} मिनट",
    h_resources: "बेड और ब्लड बैंक (लाइव)", g_icu: "आईसीयू बेड", g_general: "सामान्य बेड", g_maternity: "प्रसूति बेड", h_blood: "ब्लड बैंक स्टॉक", units: "{n} यूनिट", call_blood: "ब्लड बैंक को कॉल करें",
    h_explain: "दवा की पर्ची समझें", explain_note: "केवल सरल व्याख्या। हमेशा डॉक्टर की सलाह मानें।", explain_ph: "पर्ची का टेक्स्ट पेस्ट करें, जैसे Tab Paracetamol 500mg 1-0-1 x 3 days after food",
    explain_file: "या फोटो अपलोड करें (सर्वर पर OCR ज़रूरी)", explain_btn: "समझाएँ", pass_title: "डिजिटल अपॉइंटमेंट पास", pass_token: "टोकन", pass_print: "प्रिंट / PDF के रूप में सेव करें",
    pass_scan: "रिसेप्शन पर यह QR दिखाएँ", pass_wait: "अनुमानित प्रतीक्षा: लगभग {m} मिनट", pass_patient: "मरीज़", pass_doctor: "शिक्षक", pass_slot: "समय" },
};
Object.keys(X).forEach((k) => Object.assign(I18N[k], X[k]));

let lang = "en";
try { lang = localStorage.getItem("lang") || "en"; } catch (e) { /* storage blocked */ }
if (!I18N[lang]) lang = "en";
const t = (k, v = {}) => Object.keys(v).reduce((s, x) => s.replaceAll("{" + x + "}", v[x]), I18N[lang][k] ?? I18N.en[k] ?? k);
const tr = (n) => (NAMES[lang] && NAMES[lang][n]) || n;
const dayTxt = (csv) => csv.split(",").map((d) => (lang === "en" ? d : DAYS[lang][DAYN.indexOf(d)])).join(", ");

async function api(url, opts) {
  let res;
  try { res = await fetch(url, opts); } catch (e) { throw new Error(t("err")); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || t("err"));
  return data;
}

let departments = [], doctors = [], wards = [], emergency = [], lastBooking = null, chosenSlot = "", blood = [], queue = null;

/* ---------- Tabs ---------- */
function showTab(name) {
  if (!document.getElementById(name)) name = "departments";
  document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === name));
  document.querySelectorAll(".tabs button").forEach((b) => { const on = b.dataset.tab === name; b.classList.toggle("active", on); b.setAttribute("aria-selected", on); });
  history.replaceState(null, "", "#" + name);
  window.scrollTo(0, 0);
}
document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.tab)));
$("#sos").addEventListener("click", (e) => { e.preventDefault(); showTab("emergency"); });

/* ---------- Renderers (all use cached data, so switching language makes no network request) ---------- */
function fillSelects() {
  const f = $("#doctorFilter"), fv = f.value, b = $("#bookDoctor"), bv = b.value;
  f.innerHTML = `<option value="">${esc(t("all_depts"))}</option>` + departments.map((d) => `<option value="${d.id}">${esc(tr(d.name))}</option>`).join("");
  b.innerHTML = `<option value="">${esc(t("choose_doctor"))}</option>` + doctors.map((d) => `<option value="${d.id}">${esc(d.name)} (${esc(tr(d.department))})</option>`).join("");
  f.value = fv; b.value = bv;
}
function renderDepartments() {
  const q = $("#deptSearch").value.trim().toLowerCase();
  const list = departments.filter((d) => (d.name + " " + tr(d.name) + " " + d.services + " " + d.description).toLowerCase().includes(q));
  $("#deptList").innerHTML = list.length
    ? list.map((d) => `<li><h2>${esc(tr(d.name))}</h2><span>${esc(d.description)}</span><span class="meta">${esc(d.floor)} &middot; ${esc(d.phone)}</span>
        <span class="meta">${esc(t("services"))}: ${esc(d.services)}</span></li>`).join("")
    : `<li class="empty">${esc(t("no_dept", { q }))}</li>`;
}
function renderDoctors() {
  const id = $("#doctorFilter").value;
  $("#doctorList").innerHTML = doctors.filter((d) => !id || String(d.department_id) === id).map((d) => `<article class="card">
      <h2>${esc(d.name)}</h2><p class="meta">${esc(tr(d.department))}</p>
      ${d.experience_years ? `<p>${esc(t("exp", { n: d.experience_years }))}</p>` : ""}
      <p>${esc(dayTxt(d.days))}, ${esc(d.start_time)}-${esc(d.end_time)}</p><p>${esc(t("room"))}: ${esc(d.room)}</p>
      <a class="call" href="${tel(d.phone)}">${esc(t("call"))} ${esc(d.phone)}</a><br>
      <button class="btn" data-book="${d.id}">${esc(t("book_btn"))}</button></article>`).join("");
}
function renderWards() {
  $("#wardList").innerHTML = wards.map((w) => {
    const pct = Math.round((w.available_beds / w.total_beds) * 100);
    const state = w.available_beds === 0 ? "none" : pct <= 15 ? "low" : "";
    const label = t(state === "none" ? "st_full" : state === "low" ? "st_low" : "st_ok");
    return `<article class="card"><h2>${esc(tr(w.name))}</h2><p class="meta">${esc(w.floor)}</p>
      <div class="meter ${state}" role="img" aria-label="${esc(t("beds_free", { a: w.available_beds, b: w.total_beds }))}"><span style="width:${pct}%"></span></div>
      <p class="free ${state}">${esc(label)}: ${esc(t("beds_free", { a: w.available_beds, b: w.total_beds }))}</p>
      <p>${esc(t("visiting"))}: ${esc(w.visiting_hours)}</p><p>${esc(w.facilities)}</p>
      <a class="call" href="${tel(w.nurse_phone)}">${esc(t("nurse"))} ${esc(w.nurse_phone)}</a></article>`;
  }).join("");
}
function renderEmergency() {
  $("#emergencyList").innerHTML = emergency.map((r) => `<li><h2>${esc(tr(r.label))}</h2><span class="meta">${esc(r.note)}</span>
      <a class="call" href="${tel(r.phone)}">${esc(t("call"))} ${esc(r.phone)}</a></li>`).join("");
}
const waitMin = (r) => (queue && r.date === queue.date ? Math.max(0, r.token_no - queue.now_serving - 1) * queue.avg_minutes : null);
function renderDone() {
  const box = $("#bookDone");
  if (!lastBooking) { box.hidden = true; return; }
  const r = lastBooking, w = waitMin(r);
  const text = `Hello ${r.doctor}, I am ${r.name} (phone ${r.phone}). I booked an appointment on ${r.date} at ${r.time}. Token #${r.token_no}.` + (r.reason ? ` Message: ${r.reason}` : "");
  box.hidden = false;
  box.innerHTML = `<p>${esc(t("confirmed", { doc: r.doctor, date: r.date, time: r.time, room: r.room, id: r.id }))}</p>
    <div id="pass" class="pass"><div class="pass-head"><strong>CareBridge Hospital</strong><span>${esc(t("pass_title"))}</span></div>
      <div class="pass-body"><div><small>${esc(t("pass_token"))}</small><div class="pass-token">#${esc(r.token_no)}</div></div>
        <img class="pass-qr" alt="QR" width="140" height="140" src="/api/qr/${r.id}.svg?s=${esc(r.sig)}"></div>
      <dl><dt>${esc(t("pass_patient"))}</dt><dd>${esc(r.name)}</dd><dt>${esc(t("pass_doctor"))}</dt><dd>${esc(r.doctor)} (${esc(r.room)})</dd>
        <dt>${esc(t("lbl_date"))}</dt><dd>${esc(r.date)}</dd><dt>${esc(t("pass_slot"))}</dt><dd>${esc(r.time)}</dd></dl>
      ${w !== null ? `<p class="pass-wait">${esc(t("pass_wait", { m: w }))}</p>` : ""}<small>${esc(t("pass_scan"))}</small></div>
    <div class="actions"><button type="button" class="btn" id="printPass">${esc(t("pass_print"))}</button>
      <a class="wa" target="_blank" rel="noopener" href="${waLink(r.teacher_phone, text)}">${esc(t("wa_btn"))}</a></div>`;
}
$("#bookDone").addEventListener("click", (e) => { if (e.target.id === "printPass") window.print(); });

function renderQueue() {
  if (!queue) return;
  $("#queueBar").innerHTML = `<b>${esc(t("q_now"))}: #${queue.now_serving || "-"}</b><span>${esc(t("q_wait", { n: queue.waiting, m: queue.waiting * queue.avg_minutes }))}</span>`;
}
async function loadQueue() { try { queue = await api("/api/queue"); renderQueue(); } catch (e) { /* keep old */ } }

function renderResources() {
  const groups = [["g_icu", (w) => w.name === "ICU"], ["g_general", (w) => w.name.startsWith("General")], ["g_maternity", (w) => w.name === "Maternity Ward"]];
  $("#bedSummary").innerHTML = groups.map(([k, f]) => {
    const list = wards.filter(f), a = list.reduce((s, w) => s + w.available_beds, 0), b = list.reduce((s, w) => s + w.total_beds, 0);
    if (!b) return "";
    const pct = Math.round((a / b) * 100), st = a === 0 ? "none" : pct <= 15 ? "low" : "";
    return `<article class="card"><h2>${esc(t(k))}</h2><div class="meter ${st}"><span style="width:${pct}%"></span></div>
      <p class="free ${st}">${esc(t("beds_free", { a, b }))}</p><a class="call" href="${tel(list[0].nurse_phone)}">${esc(t("call"))} ${esc(list[0].nurse_phone)}</a></article>`;
  }).join("");
  $("#bloodGrid").innerHTML = blood.map((b) => `<div class="blood ${b.units <= 3 ? "none" : b.units <= 7 ? "low" : ""}"><strong>${esc(b.grp)}</strong><span>${esc(t("units", { n: b.units }))}</span></div>`).join("");
  const bb = emergency.find((x) => x.label.startsWith("Blood Bank"));
  $("#bloodCall").innerHTML = bb ? `<a class="call" href="${tel(bb.phone)}">${esc(t("call_blood"))} ${esc(bb.phone)}</a>` : "";
}

/* ---------- Language ---------- */
function applyLang(l) {
  lang = l;
  try { localStorage.setItem("lang", l); } catch (e) { /* ignore */ }
  document.documentElement.lang = l;
  document.querySelectorAll("[data-i18n]").forEach((e) => { e.textContent = t(e.dataset.i18n); });
  document.querySelectorAll("[data-i18n-ph]").forEach((e) => { e.placeholder = t(e.dataset.i18nPh); });
  document.querySelectorAll(".lang button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === l));
  fillSelects(); renderDepartments(); renderDoctors(); renderWards(); renderEmergency(); renderResources(); renderQueue(); renderDone();
  if (!$("#bookDoctor").value) $("#slots").innerHTML = `<span class="note">${esc(t("slot_hint"))}</span>`;
  if (log.children.length <= 1) { log.innerHTML = ""; if (!chat.hidden) greet(); }
}
document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => applyLang(b.dataset.lang)));
$("#deptSearch").addEventListener("input", renderDepartments);
$("#doctorFilter").addEventListener("change", renderDoctors);
$("#doctorList").addEventListener("click", (e) => {
  const id = e.target.dataset.book;
  if (!id) return;
  $("#bookDoctor").value = id; showTab("book"); loadSlots();
});

/* ---------- Booking ---------- */
async function loadSlots() {
  const doctor = $("#bookDoctor").value, day = $("#bookDate").value, box = $("#slots");
  chosenSlot = "";
  if (!doctor || !day) { box.innerHTML = `<span class="note">${esc(t("slot_hint"))}</span>`; return; }
  try {
    const { slots, works_on } = await api(`/api/slots?doctor_id=${doctor}&date=${day}`);
    box.innerHTML = slots.length
      ? slots.map((s) => `<button type="button" class="slot" role="radio" aria-checked="false" data-slot="${s}">${s}</button>`).join("")
      : `<span class="note">${esc(t("no_slots", { d: dayTxt(works_on) }))}</span>`;
  } catch (err) { box.innerHTML = `<span class="msg err">${esc(err.message)}</span>`; }
}
$("#bookDoctor").addEventListener("change", loadSlots);
$("#bookDate").addEventListener("change", loadSlots);
$("#slots").addEventListener("click", (e) => {
  const s = e.target.dataset.slot;
  if (!s) return;
  chosenSlot = s;
  document.querySelectorAll(".slot").forEach((b) => b.setAttribute("aria-checked", b === e.target));
});
let booking = false;
$("#bookForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = $("#bookMsg");
  msg.textContent = "";
  if (booking) return;
  if (!chosenSlot) { msg.textContent = t("pick_slot"); return; }
  booking = true;
  const body = { doctor_id: Number($("#bookDoctor").value), date: $("#bookDate").value, time: chosenSlot,
    patient_name: $("#bookName").value, phone: $("#bookPhone").value, reason: $("#bookReason").value };
  try {
    const r = await api("/api/appointments", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    lastBooking = { ...r, name: body.patient_name.trim(), phone: body.phone.trim(), reason: body.reason.trim() };
    renderDone();
    $("#bookReason").value = "";
    loadSlots();
  } catch (err) { msg.textContent = err.message; if (/slot/i.test(err.message)) loadSlots(); }
  booking = false;
});

/* ---------- Chatbot ---------- */
const chat = $("#chat"), log = $("#chatLog");
function bubble(text, who) {
  const b = document.createElement("div");
  b.className = "bubble " + who;
  b.textContent = text;
  log.appendChild(b); log.scrollTop = log.scrollHeight;
}
const chips = (list) => { $("#chatChips").innerHTML = (list || []).map((s) => `<button type="button" class="chip">${esc(s)}</button>`).join(""); };
function greet() { bubble(t("chat_hello"), "bot"); chips(CHIPS[lang]); }
async function ask(text) {
  bubble(text, "me"); chips([]);
  try {
    const r = await api("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text, lang }) });
    bubble(r.reply, "bot"); chips(r.suggestions);
  } catch (err) { bubble(err.message, "bot"); chips(CHIPS[lang]); }
}
function toggleChat(open) {
  chat.hidden = !open;
  $("#chatToggle").setAttribute("aria-expanded", open);
  if (open) { if (!log.children.length) greet(); $("#chatInput").focus(); }
}
$("#chatToggle").addEventListener("click", () => toggleChat(chat.hidden));
$("#chatClose").addEventListener("click", () => toggleChat(false));
$("#chatChips").addEventListener("click", (e) => { if (e.target.classList.contains("chip")) ask(e.target.textContent); });
$("#chatForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const v = $("#chatInput").value.trim();
  if (v) { $("#chatInput").value = ""; ask(v); }
});

/* ---------- Prescription explainer ---------- */
$("#explainForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(), out = $("#explainOut"), f = $("#explainFile").files[0];
  fd.append("text", $("#explainText").value); fd.append("lang", lang);
  if (f) fd.append("image", f);
  out.innerHTML = "";
  try {
    const r = await api("/api/explain", { method: "POST", body: fd }), lb = r.labels;
    out.innerHTML = (r.items.length ? r.items.map((m) => `<article class="card"><h2>${esc(m.name)}</h2><p>${esc(m.purpose)}</p>
        <p class="meta"><b>${esc(lb.how)}:</b> ${m.how.length ? esc(m.how.join(" · ")) : esc(lb.none)}</p><p>&#9888; ${esc(m.tip)}</p></article>`).join("") : `<p class="note">${esc(lb.empty)}</p>`)
      + (r.unknown.length ? `<p class="note">${esc(lb.unknown)} ${r.unknown.map(esc).join("; ")}</p>` : "") + `<p class="note"><b>${esc(lb.disc)}</b></p>`;
  } catch (err) { out.innerHTML = `<p class="msg err">${esc(err.message)}</p>`; }
});

/* ---------- Init: ONE request loads everything; only ward beds refresh (every 30 s, visible tab only) ---------- */
(async function init() {
  applyLang(lang);
  try { ({ departments, doctors, wards, emergency, blood } = await api("/api/bootstrap")); applyLang(lang); }
  catch (err) { $("#deptList").innerHTML = `<li class="empty">${esc(err.message)}</li>`; }
  showTab(location.hash.slice(1) || "departments");
  loadQueue();
  setInterval(() => { if (!document.hidden) loadQueue(); }, 10000);
  setInterval(async () => {
    if (document.hidden || !($("#wards").classList.contains("active") || $("#resources").classList.contains("active"))) return;
    try { ({ wards, blood } = await api("/api/resources")); renderWards(); renderResources(); } catch (e) { /* keep old data */ }
  }, 15000);
})();
