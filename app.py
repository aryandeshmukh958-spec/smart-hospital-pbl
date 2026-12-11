"""Smart Healthcare Ecosystem - Flask backend. Served by waitress; SQLite in WAL mode."""
import csv
import hashlib
import hmac
import io
import os
import re
import socket
import sqlite3
import time
from datetime import date, datetime, timedelta

import segno
from flask import Flask, Response, g, jsonify, render_template, render_template_string, request

import chatbot
import explainer
from database import connect, init_db

app = Flask(__name__)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 3600
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
init_db()

DAY_ABBR = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
PHONE_RE = re.compile(r"^\+?[0-9 \-]{7,18}$")
PIN = os.environ.get("DASHBOARD_PIN", "1234")
SECRET = os.environ.get("APP_SECRET", "carebridge-demo-secret")   # signs QR passes

DEPT_SQL = "SELECT * FROM departments ORDER BY name"
DOC_SQL = ("SELECT d.*, p.name AS department FROM doctors d "
           "JOIN departments p ON p.id = d.department_id ORDER BY d.name")
WARD_SQL = "SELECT * FROM wards ORDER BY id"
EMG_SQL = "SELECT * FROM emergency_contacts ORDER BY priority"
BLOOD_SQL = "SELECT grp, units, updated_at FROM blood_stock ORDER BY grp"
_cache = {}


# ---------------------------------------------------------------- helpers
def db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_):
    conn = g.pop("db", None)
    if conn:
        conn.close()


def rows(sql, args=()):
    return [dict(r) for r in db().execute(sql, args).fetchall()]


def cached(key, ttl, sql):
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < ttl:
        return hit[1]
    data = rows(sql)
    _cache[key] = (time.monotonic(), data)
    return data


def jcache(data, secs):
    r = jsonify(data)
    r.headers["Cache-Control"] = f"public, max-age={secs}"
    return r


def need_pin():
    if not hmac.compare_digest(request.headers.get("X-Pin", ""), PIN):
        return jsonify(error="Wrong PIN."), 401
    return None


def sig(appt_id):
    return hmac.new(SECRET.encode(), str(appt_id).encode(), hashlib.sha256).hexdigest()[:12]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def slots_for(doctor, day):
    if DAY_ABBR[day.weekday()] not in doctor["days"].split(","):
        return []
    t = datetime.strptime(doctor["start_time"], "%H:%M")
    end = datetime.strptime(doctor["end_time"], "%H:%M")
    booked = {r["time"] for r in db().execute(
        "SELECT time FROM appointments WHERE doctor_id=? AND date=? AND status='confirmed'",
        (doctor["id"], day.isoformat()))}
    out = []
    while t < end:
        s = t.strftime("%H:%M")
        if s not in booked:
            out.append(s)
        t += timedelta(minutes=30)
    return out


def next_token(conn, day):
    return conn.execute("SELECT COALESCE(MAX(token_no),0)+1 FROM appointments WHERE date=?", (day,)).fetchone()[0]


def queue_info():
    day = date.today().isoformat()
    row = db().execute("SELECT now_serving, avg_minutes FROM queue_state WHERE date=?", (day,)).fetchone()
    now, avg = (row["now_serving"], row["avg_minutes"]) if row else (0, 10)
    waiting, mx = db().execute(
        "SELECT COUNT(CASE WHEN token_no>? THEN 1 END), COALESCE(MAX(token_no),0) FROM appointments WHERE date=? AND status='confirmed'",
        (now, day)).fetchone()
    return dict(date=day, now_serving=now, avg_minutes=avg, waiting=waiting, max_token=mx)


# ---------------------------------------------------------------- pages
@app.route("/")
def index():
    return render_template("index.html", today=date.today().isoformat())


@app.route("/teacher-dashboard")
@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


@app.route("/watch")
def watch_page():
    return render_template("watch.html")


VERIFY = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Pass check</title>
<body style="font-family:system-ui;max-width:26rem;margin:2rem auto;padding:0 1rem">
{% if a %}<h1 style="color:#1b7a4b">&#10004; Valid pass</h1>
<p><b>Token #{{ a.token_no }}</b> {% if a.priority %}<span style="color:#c8312b">EMERGENCY</span>{% endif %}</p>
<p>Patient: {{ a.patient_name }}<br>Teacher: {{ a.teacher }} ({{ a.room }})<br>Date: {{ a.date }} at {{ a.time }}<br>Status: {{ a.status }}</p>
{% else %}<h1 style="color:#c8312b">&#10008; Invalid pass</h1>{% endif %}"""


@app.get("/verify/<int:aid>")
def verify(aid):
    a = None
    if hmac.compare_digest(request.args.get("s", ""), sig(aid)):
        a = db().execute("SELECT a.*, d.name AS teacher, d.room FROM appointments a JOIN doctors d ON d.id=a.doctor_id WHERE a.id=?", (aid,)).fetchone()
    return render_template_string(VERIFY, a=a)


@app.get("/api/qr/<int:aid>.svg")
def qr(aid):
    if not hmac.compare_digest(request.args.get("s", ""), sig(aid)):
        return jsonify(error="Bad signature."), 403
    buf = io.BytesIO()
    segno.make(f"{request.host_url}verify/{aid}?s={sig(aid)}", error="m").save(buf, kind="svg", scale=5, border=1)
    return Response(buf.getvalue(), mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=3600"})


# ---------------------------------------------------------------- public data
@app.get("/api/bootstrap")
def bootstrap():
    return jcache({"departments": cached("d", 300, DEPT_SQL), "doctors": cached("doc", 300, DOC_SQL),
                   "wards": cached("w", 10, WARD_SQL), "emergency": cached("e", 300, EMG_SQL),
                   "blood": cached("b", 10, BLOOD_SQL)}, 15)


@app.get("/api/resources")
def resources():
    return jcache({"wards": cached("w", 5, WARD_SQL), "blood": cached("b", 5, BLOOD_SQL)}, 5)


@app.get("/api/queue")
def queue_get():
    return jcache(queue_info(), 3)


@app.get("/api/slots")
def slots():
    doctor = db().execute("SELECT * FROM doctors WHERE id=?", (request.args.get("doctor_id", type=int),)).fetchone()
    try:
        day = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        return jsonify(error="Choose a valid date."), 400
    if not doctor:
        return jsonify(error="Teacher not found."), 404
    if day < date.today():
        return jsonify(error="Choose today or a later date."), 400
    return jsonify(slots=slots_for(dict(doctor), day), works_on=doctor["days"])


@app.post("/api/appointments")
def book():
    data = request.get_json(silent=True) or {}
    name = str(data.get("patient_name", "")).strip()[:80]
    phone = str(data.get("phone", "")).strip()
    reason = str(data.get("reason", "")).strip()[:300]
    slot = str(data.get("time", ""))
    try:
        day = date.fromisoformat(str(data.get("date", "")))
    except ValueError:
        return jsonify(error="Choose a valid date."), 400
    conn = db()
    doctor = conn.execute("SELECT * FROM doctors WHERE id=?", (data.get("doctor_id"),)).fetchone()
    if len(name) < 2:
        return jsonify(error="Enter the student's full name."), 400
    if not PHONE_RE.match(phone):
        return jsonify(error="Enter a valid phone number."), 400
    if not doctor:
        return jsonify(error="Choose a teacher."), 400
    if day < date.today():
        return jsonify(error="Choose today or a later date."), 400
    try:
        conn.execute("BEGIN IMMEDIATE")            # one writer at a time -> unique, gap-free token numbers
        if slot not in slots_for(dict(doctor), day):
            conn.rollback()
            return jsonify(error="That slot is not available. Pick another time."), 409
        token = next_token(conn, day.isoformat())
        cur = conn.execute("INSERT INTO appointments (patient_name, phone, doctor_id, date, time, reason, token_no) VALUES (?,?,?,?,?,?,?)",
                           (name, phone, doctor["id"], day.isoformat(), slot, reason, token))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify(error="That slot was just taken. Pick another time."), 409
    except Exception:
        conn.rollback()
        raise
    return jsonify(id=cur.lastrowid, token_no=token, sig=sig(cur.lastrowid), doctor=doctor["name"],
                   teacher_phone=doctor["phone"], date=day.isoformat(), time=slot, room=doctor["room"]), 201


# ---------------------------------------------------------------- AI helpers
@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    return jsonify(chatbot.reply(str(data.get("message", ""))[:300], db(), str(data.get("lang", "en"))))


@app.post("/api/explain")
def explain():
    text, lang = request.form.get("text", "")[:4000], request.form.get("lang", "en")
    f = request.files.get("image")
    if f and f.filename:
        got = explainer.ocr(f)
        if got is None:
            return jsonify(error="Reading photos needs Tesseract OCR on the server. Please paste the prescription text instead."), 422
        text = (text + "\n" + got)[:4000]
    if not text.strip():
        return jsonify(error="Paste the prescription text first."), 400
    return jsonify(explainer.explain(text, lang))


# ---------------------------------------------------------------- smartwatch SOS
@app.post("/api/sos-trigger")
def sos_trigger():
    d = request.get_json(silent=True) or {}
    try:
        bpm = int(d.get("bpm"))
    except (TypeError, ValueError):
        return jsonify(error="BPM is required."), 400
    fall = bool(d.get("fall"))
    reasons = []
    if bpm > 140:
        reasons.append(f"Heart rate {bpm} BPM (above 140)")
    if bpm < 45:
        reasons.append(f"Heart rate {bpm} BPM (below 45)")
    if fall:
        reasons.append("Sudden fall detected")
    if not reasons:
        return jsonify(error="Vitals are normal. SOS not raised."), 422
    name = (str(d.get("name") or "").strip() or "Unknown patient")[:80]
    phone = str(d.get("phone") or "").strip()[:20]
    lat, lng = num(d.get("lat")), num(d.get("lng"))
    conn = db()

    if phone:   # watch retried or double-sent: return the existing alert instead of booking twice
        dup = conn.execute("SELECT id FROM sos_events WHERE phone=? AND created_at > datetime('now','-120 seconds') ORDER BY id DESC LIMIT 1", (phone,)).fetchone()
        if dup:
            return jsonify(sos_payload(dup["id"], duplicate=True))
    dept = "Cardiology" if (bpm > 140 or bpm < 45) else "General Medicine"
    doctor = conn.execute("SELECT * FROM doctors WHERE department_id=(SELECT id FROM departments WHERE name=?) LIMIT 1", (dept,)).fetchone()
    try:
        conn.execute("BEGIN IMMEDIATE")
        now = datetime.now()
        day = now.date().isoformat()
        token = next_token(conn, day)
        slot = f"{now:%H:%M:%S}-E{token}"      # token makes it unique even for two SOS in the same second
        amb = conn.execute("SELECT * FROM ambulances WHERE status='available' ORDER BY id LIMIT 1").fetchone()
        eta = 6 + amb["id"] % 5 if amb else None          # simulated ETA
        sev, summary = chatbot.triage(name, bpm, fall, lat, lng, reasons, doctor["name"], amb["unit"] if amb else None, eta)
        appt = conn.execute("INSERT INTO appointments (patient_name, phone, doctor_id, date, time, reason, token_no, priority, source) VALUES (?,?,?,?,?,?,?,1,'sos')",
                            (name, phone or "-", doctor["id"], day, slot, "EMERGENCY SOS: " + "; ".join(reasons), token)).lastrowid
        sid = conn.execute("""INSERT INTO sos_events (patient_name, phone, bpm, fall, lat, lng, reasons, severity, summary, appointment_id,
                              token_no, doctor_id, ambulance_id, eta_min) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                           (name, phone, bpm, int(fall), lat, lng, "; ".join(reasons), sev, summary, appt, token,
                            doctor["id"], amb["id"] if amb else None, eta)).lastrowid
        if amb:
            conn.execute("UPDATE ambulances SET status='dispatched', sos_id=? WHERE id=?", (sid, amb["id"]))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return jsonify(sos_payload(sid)), 201


def sos_payload(sid, duplicate=False):
    r = db().execute("""SELECT s.*, d.name AS doctor, d.phone AS doctor_phone, d.room, a.unit, a.driver, a.phone AS amb_phone
                        FROM sos_events s LEFT JOIN doctors d ON d.id=s.doctor_id LEFT JOIN ambulances a ON a.id=s.ambulance_id
                        WHERE s.id=?""", (sid,)).fetchone()
    amb = {"unit": r["unit"], "driver": r["driver"], "phone": r["amb_phone"], "eta_min": r["eta_min"]} if r["unit"] else None
    return dict(sos_id=sid, severity=r["severity"], token_no=r["token_no"], doctor=r["doctor"], doctor_phone=r["doctor_phone"],
                room=r["room"], ambulance=amb, summary=r["summary"], duplicate=duplicate)


# ---------------------------------------------------------------- doctor dashboard (PIN)
@app.get("/api/dashboard")
def dashboard():
    bad = need_pin()
    if bad:
        return bad
    after = request.args.get("after", 0, type=int)
    items = rows("""SELECT a.id, a.token_no, a.priority, a.source, a.patient_name, a.phone, a.date, a.time, a.reason, a.status, a.created_at,
                    d.name AS teacher, d.phone AS teacher_phone
                    FROM appointments a JOIN doctors d ON d.id = a.doctor_id WHERE a.id > ? ORDER BY a.id LIMIT 500""", (after,))
    sos = rows("""SELECT s.*, d.name AS doctor, a.unit AS ambulance FROM sos_events s LEFT JOIN doctors d ON d.id=s.doctor_id
                  LEFT JOIN ambulances a ON a.id=s.ambulance_id WHERE s.status!='resolved' OR s.created_at > datetime('now','-1 day')
                  ORDER BY s.id DESC LIMIT 20""")
    total = db().execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
    r = jsonify(total=total, items=items, sos=sos, queue=queue_info())
    r.headers["Cache-Control"] = "no-store"
    return r


@app.post("/api/queue")
def queue_set():
    bad = need_pin()
    if bad:
        return bad
    d = request.get_json(silent=True) or {}
    q = queue_info()
    now, avg, action = q["now_serving"], q["avg_minutes"], d.get("action")
    try:
        if action == "next":
            now = min(now + 1, q["max_token"])
        elif action == "set":
            now = max(0, min(int(d.get("value")), q["max_token"]))
        elif action == "avg":
            avg = max(1, min(int(d.get("value")), 120))
        elif action == "reset":
            now = 0
        else:
            return jsonify(error="Unknown action."), 400
    except (TypeError, ValueError):
        return jsonify(error="Enter a number."), 400
    db().execute("INSERT INTO queue_state (date, now_serving, avg_minutes) VALUES (?,?,?) ON CONFLICT(date) DO UPDATE SET now_serving=excluded.now_serving, avg_minutes=excluded.avg_minutes",
                 (q["date"], now, avg))
    db().commit()
    return jsonify(queue_info())


@app.post("/api/sos/<int:sid>/status")
def sos_status(sid):
    bad = need_pin()
    if bad:
        return bad
    status = (request.get_json(silent=True) or {}).get("status")
    if status not in ("acknowledged", "resolved"):
        return jsonify(error="Bad status."), 400
    db().execute("UPDATE sos_events SET status=? WHERE id=?", (status, sid))
    if status == "resolved":
        db().execute("UPDATE ambulances SET status='available', sos_id=NULL WHERE sos_id=?", (sid,))
    db().commit()
    return jsonify(ok=True)


@app.post("/api/admin/ward")
def admin_ward():
    bad = need_pin()
    if bad:
        return bad
    d = request.get_json(silent=True) or {}
    try:
        db().execute("UPDATE wards SET available_beds=MAX(0, MIN(total_beds, ?)) WHERE id=?", (int(d["available_beds"]), int(d["id"])))
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Bad input."), 400
    db().commit()
    _cache.clear()
    return jsonify(ok=True)


@app.post("/api/admin/blood")
def admin_blood():
    bad = need_pin()
    if bad:
        return bad
    d = request.get_json(silent=True) or {}
    try:
        db().execute("UPDATE blood_stock SET units=MAX(0, MIN(999, ?)), updated_at=CURRENT_TIMESTAMP WHERE grp=?", (int(d["units"]), str(d["grp"])))
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Bad input."), 400
    db().commit()
    _cache.clear()
    return jsonify(ok=True)


@app.get("/api/analytics")
def analytics():
    bad = need_pin()
    if bad:
        return bad
    c, today = db(), date.today().isoformat()
    one = lambda sql, a=(): c.execute(sql, a).fetchone()[0]
    return jsonify(
        total=one("SELECT COUNT(*) FROM appointments"), today=one("SELECT COUNT(*) FROM appointments WHERE date=?", (today,)),
        sos_total=one("SELECT COUNT(*) FROM sos_events"), sos_active=one("SELECT COUNT(*) FROM sos_events WHERE status='active'"),
        by_teacher=rows("SELECT d.name, COUNT(a.id) AS n FROM doctors d LEFT JOIN appointments a ON a.doctor_id=d.id GROUP BY d.id ORDER BY n DESC"),
        by_day=rows("SELECT date(created_at) AS day, COUNT(*) AS n FROM appointments WHERE created_at >= date('now','-6 days') GROUP BY day ORDER BY day"))


def _cell(v):
    """Stop spreadsheet formula injection from student-typed text (leave phone numbers alone)."""
    if isinstance(v, str) and v and v[0] in "=+-@\t\r" and not re.fullmatch(r"\+?[\d\s-]+", v):
        return "'" + v
    return v


@app.get("/api/export-csv")
def export_csv():
    bad = need_pin()
    if bad:
        return bad
    kind = request.args.get("kind", "appointments")
    if kind == "sos":
        head = ["id", "created_at", "patient_name", "phone", "bpm", "fall", "lat", "lng", "reasons", "severity", "token_no", "doctor", "ambulance", "eta_min", "status", "summary"]
        data = rows("""SELECT s.id, s.created_at, s.patient_name, s.phone, s.bpm, s.fall, s.lat, s.lng, s.reasons, s.severity, s.token_no,
                       d.name AS doctor, a.unit AS ambulance, s.eta_min, s.status, s.summary FROM sos_events s
                       LEFT JOIN doctors d ON d.id=s.doctor_id LEFT JOIN ambulances a ON a.id=s.ambulance_id ORDER BY s.id""")
    else:
        kind = "appointments"
        head = ["id", "token_no", "patient_name", "phone", "teacher", "date", "time", "reason", "status", "priority", "source", "created_at"]
        data = rows("""SELECT a.id, a.token_no, a.patient_name, a.phone, d.name AS teacher, a.date, a.time, a.reason, a.status, a.priority, a.source, a.created_at
                       FROM appointments a JOIN doctors d ON d.id=a.doctor_id ORDER BY a.id""")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(head)
    for r in data:
        w.writerow([_cell(r[h]) for h in head])
    return Response("\ufeff" + buf.getvalue(), mimetype="text/csv",       # BOM so Excel shows Marathi/Hindi correctly
                    headers={"Content-Disposition": f"attachment; filename=carebridge_{kind}.csv"})


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    from waitress import serve
    port = int(os.environ.get("PORT", 5000))
    ip = lan_ip()
    print(f"\n Students     : http://{ip}:{port}\n Doctor panel : http://{ip}:{port}/dashboard (PIN {PIN})\n Watch demo   : http://{ip}:{port}/watch")
    serve(app, host="0.0.0.0", port=port, threads=64, connection_limit=2000, backlog=2048, channel_timeout=60)