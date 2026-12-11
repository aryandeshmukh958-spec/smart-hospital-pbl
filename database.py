"""SQLite schema + seed data for the Smart Hospital Assistant."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "hospital.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, description TEXT,
    floor TEXT, phone TEXT, services TEXT
);
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    qualification TEXT, experience_years INTEGER, days TEXT,
    start_time TEXT, end_time TEXT, room TEXT, fee INTEGER, phone TEXT
);
CREATE TABLE IF NOT EXISTS wards (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, floor TEXT,
    total_beds INTEGER, available_beds INTEGER,
    visiting_hours TEXT, facilities TEXT, nurse_phone TEXT
);
CREATE TABLE IF NOT EXISTS emergency_contacts (
    id INTEGER PRIMARY KEY, label TEXT NOT NULL, phone TEXT NOT NULL,
    note TEXT, priority INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY, patient_name TEXT NOT NULL, phone TEXT NOT NULL,
    doctor_id INTEGER NOT NULL REFERENCES doctors(id),
    date TEXT NOT NULL, time TEXT NOT NULL, reason TEXT,
    status TEXT DEFAULT 'confirmed',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (doctor_id, date, time)
);
CREATE TABLE IF NOT EXISTS queue_state (date TEXT PRIMARY KEY, now_serving INTEGER DEFAULT 0, avg_minutes INTEGER DEFAULT 10);
CREATE TABLE IF NOT EXISTS blood_stock (grp TEXT PRIMARY KEY, units INTEGER NOT NULL DEFAULT 0, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS ambulances (id INTEGER PRIMARY KEY, unit TEXT UNIQUE, driver TEXT, phone TEXT, status TEXT DEFAULT 'available', sos_id INTEGER);
CREATE TABLE IF NOT EXISTS sos_events (
    id INTEGER PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, patient_name TEXT, phone TEXT,
    bpm INTEGER, fall INTEGER DEFAULT 0, lat REAL, lng REAL, reasons TEXT, severity TEXT, summary TEXT,
    appointment_id INTEGER, token_no INTEGER, doctor_id INTEGER, ambulance_id INTEGER, eta_min INTEGER,
    status TEXT DEFAULT 'active'
);
"""

BLOOD = [("A+", 14), ("A-", 3), ("B+", 11), ("B-", 2), ("O+", 18), ("O-", 4), ("AB+", 6), ("AB-", 1)]
AMBULANCES = [("AMB-01", "Driver A", "+00 100 200 911"), ("AMB-02", "Driver B", "+00 100 200 912"), ("AMB-03", "Driver C", "+00 100 200 913")]

DEPARTMENTS = [
    ("Cardiology", "Heart and blood-vessel care.", "2nd floor", "+00 100 200 101", "ECG, Echo, Stress test, Angiography"),
    ("General Medicine", "First stop for fever, infections and everyday illness.", "Ground floor", "+00 100 200 102", "Health check-ups, Vaccination, Diabetes care"),
    ("Pediatrics", "Care for babies, children and teenagers.", "1st floor", "+00 100 200 103", "Child vaccination, Growth monitoring, Neonatal care"),
    ("Orthopedics", "Bones, joints and sports injuries.", "3rd floor", "+00 100 200 104", "X-ray, Fracture care, Physiotherapy, Joint replacement"),
    ("Neurology", "Brain, nerves and spine conditions.", "3rd floor", "+00 100 200 105", "EEG, EMG, Stroke care, Migraine clinic"),
    ("Dermatology", "Skin, hair and nail care.", "1st floor", "+00 100 200 106", "Allergy testing, Laser therapy, Skin biopsy"),
]

DOCTORS = [  # (name, department, role, years, days, start, end, room, phone) - edit schedules/rooms here
    ("Sumedh zothe Sir", "General Medicine", "Department contact", 0, "Mon,Tue,Wed,Thu,Fri", "09:00", "15:00", "Room 005", "96731579937"),
    ("Killare Sir", "Cardiology", "Department contact", 0, "Mon,Wed,Fri", "09:00", "13:00", "Room 201", "9850770402"),
    ("Mohod Sir", "Orthopedics", "Department contact", 0, "Tue,Thu,Sat", "10:00", "14:00", "Room 305", "8805709040"),
    ("Tupkari Sir", "Neurology", "Department contact", 0, "Mon,Thu", "11:00", "17:00", "Room 310", "9922446553"),
    ("Gube Sir", "Pediatrics", "Department contact", 0, "Mon,Wed,Fri,Sat", "10:00", "16:00", "Room 108", "9881361247"),
    ("Aryan Deshmukh", "Dermatology", "Department contact", 0, "Mon,Wed,Fri", "12:00", "17:00", "Room 112", "8459502912"),
]

WARDS = [
    ("General Ward (Male)", "Ground floor", 30, 9, "11:00-13:00, 17:00-19:00", "Shared bays, Oxygen points, Call bell, Attendant chair", "+00 100 200 201"),
    ("General Ward (Female)", "Ground floor", 30, 14, "11:00-13:00, 17:00-19:00", "Shared bays, Oxygen points, Call bell, Attendant chair", "+00 100 200 202"),
    ("Pediatric Ward", "1st floor", 20, 6, "12:00-14:00, 17:00-19:00", "Play corner, Parent bed, Child-safe rails", "+00 100 200 203"),
    ("Maternity Ward", "2nd floor", 16, 3, "12:00-14:00, 17:00-19:00", "Private cabins, Newborn nursery, Lactation support", "+00 100 200 204"),
    ("ICU", "4th floor", 12, 1, "One visitor, 15 min, 12:00 and 18:00", "Ventilators, 24h monitoring, Dedicated nurse per 2 beds", "+00 100 200 205"),
]

EMERGENCY = [
    ("Hospital Emergency Room (24/7)", "+00 100 200 000", "Ground floor, Gate 2. Trauma and critical care.", 1),
    ("Ambulance", "+00 100 200 999", "Fully equipped ambulance, dispatch within minutes.", 2),
    ("National Emergency Number", "112", "Replace with your country's number (e.g. 911, 999, 112).", 3),
    ("Blood Bank (24/7)", "+00 100 200 300", "Ask for the on-duty blood bank officer.", 4),
    ("Poison Control", "+00 100 200 400", "Call before giving food, drink or medicine.", 5),
    ("Hospital Reception", "+00 100 200 100", "Appointments, billing, general help.", 6),
]


def connect():
    """One connection per request. WAL + long busy timeout = no 'database is locked' under load."""
    conn = sqlite3.connect(DB_PATH, timeout=60, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=60000")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA cache_size=-20000")
    return conn


def init_db():
    """Create tables and upsert seed data. Safe to run on every start (no duplicates)."""
    conn = connect()
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(SCHEMA)
    if "phone" not in {r[1] for r in conn.execute("PRAGMA table_info(doctors)")}:
        conn.execute("ALTER TABLE doctors ADD COLUMN phone TEXT")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_doctor_name ON doctors(name)")
    conn.execute("CREATE INDEX IF NOT EXISTS ix_appt_doctor_date ON appointments(doctor_id, date)")

    for d in DEPARTMENTS:
        conn.execute("""INSERT INTO departments (name, description, floor, phone, services) VALUES (?,?,?,?,?)
            ON CONFLICT(name) DO UPDATE SET description=excluded.description, floor=excluded.floor,
            phone=excluded.phone, services=excluded.services""", d)
    # Remove old placeholder doctors/departments (and their appointments) from earlier versions
    names = [d[0] for d in DOCTORS]
    marks = ",".join("?" * len(names))
    conn.execute(f"DELETE FROM appointments WHERE doctor_id IN (SELECT id FROM doctors WHERE name NOT IN ({marks}))", names)
    conn.execute(f"DELETE FROM doctors WHERE name NOT IN ({marks})", names)
    dnames = [d[0] for d in DEPARTMENTS]
    conn.execute(f"DELETE FROM departments WHERE name NOT IN ({','.join('?' * len(dnames))})", dnames)
    for n, dept, role, yrs, days, st, en, room, phone in DOCTORS:
        dept_id = conn.execute("SELECT id FROM departments WHERE name=?", (dept,)).fetchone()[0]
        conn.execute("""INSERT INTO doctors (name, department_id, qualification, experience_years, days, start_time, end_time, room, fee, phone)
            VALUES (?,?,?,?,?,?,?,?,0,?) ON CONFLICT(name) DO UPDATE SET department_id=excluded.department_id,
            qualification=excluded.qualification, experience_years=excluded.experience_years, days=excluded.days,
            start_time=excluded.start_time, end_time=excluded.end_time, room=excluded.room, phone=excluded.phone""",
            (n, dept_id, role, yrs, days, st, en, room, phone))
    if conn.execute("SELECT COUNT(*) FROM wards").fetchone()[0] == 0:
        conn.executemany("INSERT INTO wards (name, floor, total_beds, available_beds, visiting_hours, facilities, nurse_phone) VALUES (?,?,?,?,?,?,?)", WARDS)
    if conn.execute("SELECT COUNT(*) FROM emergency_contacts").fetchone()[0] == 0:
        conn.executemany("INSERT INTO emergency_contacts (label, phone, note, priority) VALUES (?,?,?,?)", EMERGENCY)
    # v3 migrations (safe on old databases)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(appointments)")}
    for col, ddl in (("token_no", "INTEGER"), ("priority", "INTEGER DEFAULT 0"), ("source", "TEXT DEFAULT 'web'")):
        if col not in cols:
            conn.execute(f"ALTER TABLE appointments ADD COLUMN {col} {ddl}")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_token ON appointments(date, token_no)")
    if conn.execute("SELECT COUNT(*) FROM blood_stock").fetchone()[0] == 0:
        conn.executemany("INSERT INTO blood_stock (grp, units) VALUES (?,?)", BLOOD)
    if conn.execute("SELECT COUNT(*) FROM ambulances").fetchone()[0] == 0:
        conn.executemany("INSERT INTO ambulances (unit, driver, phone) VALUES (?,?,?)", AMBULANCES)
    conn.commit()
    conn.close()
