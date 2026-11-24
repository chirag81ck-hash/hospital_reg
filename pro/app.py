"""Hospital patient management website; uses only Python's standard library."""
from __future__ import annotations

import csv
import argparse
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
DB_FILE = ROOT / "hospital.db"
HOST, PORT = "127.0.0.1", 8000
FIELDS = ("id", "name", "age", "gender", "phone", "address", "disease", "doctor", "appointment", "created_at")


def connect():
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS patients (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL,
        gender TEXT NOT NULL DEFAULT '', phone TEXT NOT NULL DEFAULT '',
        address TEXT NOT NULL DEFAULT '', disease TEXT NOT NULL DEFAULT '',
        doctor TEXT NOT NULL DEFAULT '', appointment TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS activity_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
        patient_id TEXT NOT NULL, patient_name TEXT NOT NULL,
        created_at TEXT NOT NULL)""")
    return db


def record_activity(db, action, patient_id, patient_name):
    db.execute("INSERT INTO activity_log(action,patient_id,patient_name,created_at) VALUES (?,?,?,?)",
               (action, patient_id, patient_name, datetime.now().isoformat(timespec="seconds")))


def migrate_json():
    """Import legacy hos.py data once into SQLite, without replacing existing rows."""
    legacy = ROOT / "patients.json"
    if not legacy.exists():
        return
    try:
        data = json.loads(legacy.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return
        with connect() as db:
            for item in data:
                if not isinstance(item, dict) or not item.get("id") or not item.get("name"):
                    continue
                db.execute("""INSERT OR IGNORE INTO patients
                    (id,name,age,gender,phone,address,disease,doctor,appointment,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""", (
                    str(item["id"]), str(item["name"]), int(item.get("age") or 1),
                    str(item.get("gender", "")), str(item.get("phone", "")),
                    str(item.get("address", "")), str(item.get("disease", "")),
                    str(item.get("doctor", "")), str(item.get("appointment", "")),
                    datetime.now().isoformat(timespec="seconds")))
    except (OSError, ValueError, TypeError, json.JSONDecodeError, sqlite3.Error):
        pass


def patient_dict(row):
    return dict(row)


class Handler(BaseHTTPRequestHandler):
    server_version = "CareDesk/1.0"

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def send_bytes(self, status, body, content_type="application/json; charset=utf-8", extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def json(self, status, data):
        self.send_bytes(status, json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def body_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise ValueError("Request is too large")
        data = json.loads(self.rfile.read(length) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        return data

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.send_bytes(200, (ROOT / "static" / "index.html").read_bytes(), "text/html; charset=utf-8")
            return
        if parsed.path == "/api/health":
            try:
                with connect() as db:
                    db.execute("SELECT 1").fetchone()
                self.json(200, {"status": "ok", "database": "connected", "checked_at": datetime.now().isoformat(timespec="seconds")})
            except sqlite3.Error:
                self.json(503, {"status": "error", "database": "unavailable"})
            return
        if parsed.path in ("/style.css", "/polish.css", "/theme.css", "/app.js"):
            filename = parsed.path.lstrip("/")
            kind = "text/css; charset=utf-8" if filename.endswith("css") else "text/javascript; charset=utf-8"
            self.send_bytes(200, (ROOT / "static" / filename).read_bytes(), kind)
            return
        if parsed.path == "/api/patients/export":
            params = parse_qs(parsed.query)
            clauses, values = [], []
            query = params.get("q", [""])[0].strip()
            if query:
                clauses.append("(id LIKE ? OR name LIKE ? OR phone LIKE ? OR disease LIKE ? OR doctor LIKE ? OR address LIKE ? OR gender LIKE ?)")
                values.extend([f"%{query}%"] * 7)
            filter_by = params.get("filter", ["all"])[0]
            if filter_by == "scheduled":
                clauses.append("appointment != ''")
            elif filter_by == "upcoming":
                clauses.append("appointment >= ?")
                values.append(datetime.now().isoformat(timespec="minutes"))
            doctor = params.get("doctor", [""])[0]
            if doctor:
                clauses.append("doctor = ?")
                values.append(doctor)
            ordering = {"name": "name COLLATE NOCASE", "appointment": "CASE WHEN appointment='' THEN 1 ELSE 0 END, appointment", "recent": "created_at DESC"}.get(params.get("sort", ["recent"])[0], "created_at DESC")
            where = " WHERE " + " AND ".join(clauses) if clauses else ""
            with connect() as db:
                rows = db.execute(f"SELECT * FROM patients{where} ORDER BY {ordering}", values).fetchall()
            output = StringIO(newline="")
            writer = csv.DictWriter(output, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(patient_dict(row) for row in rows)
            body = output.getvalue().encode("utf-8-sig")
            self.send_bytes(200, body, "text/csv; charset=utf-8", {"Content-Disposition": "attachment; filename=patients.csv"})
            return
        if parsed.path == "/api/patients/template":
            output = StringIO(newline="")
            csv.writer(output).writerow(FIELDS[:-1])
            body = output.getvalue().encode("utf-8-sig")
            self.send_bytes(200, body, "text/csv; charset=utf-8", {"Content-Disposition": "attachment; filename=patient_import_template.csv"})
            return
        if parsed.path == "/api/backup":
            with sqlite3.connect(DB_FILE) as db:
                body = "\n".join(db.iterdump()).encode("utf-8")
            filename = f"caredesk_backup_{datetime.now():%Y%m%d_%H%M%S}.sql"
            self.send_bytes(200, body, "application/sql; charset=utf-8", {"Content-Disposition": f"attachment; filename={filename}"})
            return
        if parsed.path == "/api/patients":
            query = parse_qs(parsed.query).get("q", [""])[0].strip()
            with connect() as db:
                if query:
                    pattern = f"%{query}%"
                    rows = db.execute("""SELECT * FROM patients WHERE id LIKE ? OR name LIKE ? OR phone LIKE ?
                        OR disease LIKE ? OR doctor LIKE ? OR address LIKE ? OR gender LIKE ?
                        ORDER BY name COLLATE NOCASE""",
                        (pattern, pattern, pattern, pattern, pattern, pattern, pattern)).fetchall()
                else:
                    rows = db.execute("SELECT * FROM patients ORDER BY created_at DESC").fetchall()
            self.json(200, {"patients": [patient_dict(row) for row in rows], "total": len(rows)})
            return
        if parsed.path == "/api/stats":
            with connect() as db:
                total = db.execute("SELECT count(*) FROM patients").fetchone()[0]
                today = datetime.now().strftime("%Y-%m-%d")
                today_count = db.execute("SELECT count(*) FROM patients WHERE appointment LIKE ?", (today + "%",)).fetchone()[0]
                week_end = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat(timespec="minutes")
                next_week = (datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=7)).isoformat(timespec="minutes")
                upcoming_count = db.execute("SELECT count(*) FROM patients WHERE appointment >= ? AND appointment < ?", (week_end, next_week)).fetchone()[0]
                doctor_rows = db.execute("SELECT doctor, count(*) AS count FROM patients WHERE doctor != '' GROUP BY doctor ORDER BY doctor COLLATE NOCASE").fetchall()
                conditions = db.execute("""SELECT COALESCE(NULLIF(TRIM(disease), ''), 'Unspecified') AS name, count(*) AS count
                    FROM patients GROUP BY name ORDER BY count DESC, name COLLATE NOCASE LIMIT 5""").fetchall()
            self.json(200, {"total": total, "appointments_today": today_count, "appointments_this_week": upcoming_count, "doctors": len(doctor_rows),
                            "doctor_list": [dict(row) for row in doctor_rows],
                            "conditions": [dict(row) for row in conditions]})
            return
        if parsed.path == "/api/activity":
            try:
                limit = max(1, min(50, int(parse_qs(parsed.query).get("limit", ["8"])[0])))
            except ValueError:
                limit = 8
            with connect() as db:
                rows = db.execute("SELECT action,patient_id,patient_name,created_at FROM activity_log ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
            self.json(200, {"activities": [dict(row) for row in rows]})
            return
        if parsed.path == "/api/appointments/upcoming":
            try:
                limit = max(1, min(20, int(parse_qs(parsed.query).get("limit", ["5"])[0])))
            except ValueError:
                limit = 5
            now = datetime.now().isoformat(timespec="minutes")
            with connect() as db:
                rows = db.execute("""SELECT id,name,doctor,appointment FROM patients
                    WHERE appointment != '' AND appointment >= ?
                    ORDER BY appointment LIMIT ?""", (now, limit)).fetchall()
            self.json(200, {"appointments": [dict(row) for row in rows]})
            return
        if parsed.path == "/api/patients/next-id":
            prefix = f"PT-{datetime.now():%Y%m%d}-"
            with connect() as db:
                ids = db.execute("SELECT id FROM patients WHERE id LIKE ?", (prefix + "%",)).fetchall()
            sequence = max((int(row["id"][len(prefix):]) for row in ids if row["id"][len(prefix):].isdigit()), default=0) + 1
            self.json(200, {"id": f"{prefix}{sequence:04d}"})
            return
        patient_match = re.fullmatch(r"/api/patients/([^/]+)", parsed.path)
        if patient_match:
            with connect() as db:
                row = db.execute("SELECT * FROM patients WHERE id=?", (unquote(patient_match.group(1)),)).fetchone()
            if row is None:
                self.json(404, {"error": "Patient not found"})
            else:
                self.json(200, {"patient": patient_dict(row)})
            return
        self.json(404, {"error": "Not found"})

    def do_POST(self):
        route = urlparse(self.path).path
        if route == "/api/patients/import":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 5_000_000:
                    raise ValueError("CSV import is too large")
                data = json.loads(self.rfile.read(length) or b"{}")
                records = data.get("patients") if isinstance(data, dict) else None
                if not isinstance(records, list) or len(records) > 5000:
                    raise ValueError("Expected a CSV containing up to 5,000 patient rows")
                imported, skipped, errors = 0, 0, []
                with connect() as db:
                    for index, raw in enumerate(records, start=2):
                        try:
                            if not isinstance(raw, dict):
                                raise ValueError("Invalid row")
                            patient = self.validate(raw)
                            patient["created_at"] = datetime.now().isoformat(timespec="seconds")
                            db.execute("INSERT INTO patients VALUES (?,?,?,?,?,?,?,?,?,?)", tuple(patient[f] for f in FIELDS))
                            record_activity(db, "registered", patient["id"], patient["name"])
                            imported += 1
                        except (ValueError, sqlite3.IntegrityError) as err:
                            skipped += 1
                            if len(errors) < 8:
                                errors.append(f"Row {index}: {err if not isinstance(err, sqlite3.IntegrityError) else 'duplicate patient ID'}")
                self.json(200, {"imported": imported, "skipped": skipped, "errors": errors})
            except (ValueError, json.JSONDecodeError) as err:
                self.json(400, {"error": str(err)})
            return
        if route != "/api/patients":
            self.json(404, {"error": "Not found"}); return
        try:
            data = self.body_json()
            patient = self.validate(data)
            patient["created_at"] = datetime.now().isoformat(timespec="seconds")
            with connect() as db:
                db.execute("INSERT INTO patients VALUES (?,?,?,?,?,?,?,?,?,?)", tuple(patient[f] for f in FIELDS))
                record_activity(db, "registered", patient["id"], patient["name"])
            self.json(201, {"patient": patient, "message": "Patient registered"})
        except ValueError as err:
            self.json(400, {"error": str(err)})
        except sqlite3.IntegrityError:
            self.json(409, {"error": "That patient ID already exists"})

    def do_PUT(self):
        match = re.fullmatch(r"/api/patients/([^/]+)", urlparse(self.path).path)
        if not match:
            self.json(404, {"error": "Not found"}); return
        try:
            data = self.body_json()
            patient = self.validate(data)
            with connect() as db:
                cursor = db.execute("""UPDATE patients SET name=?,age=?,gender=?,phone=?,address=?,disease=?,doctor=?,appointment=?
                    WHERE id=?""", tuple(patient[k] for k in ("name","age","gender","phone","address","disease","doctor","appointment")) + (unquote(match.group(1)),))
                if cursor.rowcount == 0:
                    self.json(404, {"error": "Patient not found"}); return
                record_activity(db, "updated", unquote(match.group(1)), patient["name"])
            self.json(200, {"message": "Patient details updated"})
        except ValueError as err:
            self.json(400, {"error": str(err)})

    def do_DELETE(self):
        match = re.fullmatch(r"/api/patients/([^/]+)", urlparse(self.path).path)
        if not match:
            self.json(404, {"error": "Not found"}); return
        with connect() as db:
            row = db.execute("SELECT name FROM patients WHERE id=?", (unquote(match.group(1)),)).fetchone()
            if row is None:
                self.json(404, {"error": "Patient not found"}); return
            cursor = db.execute("DELETE FROM patients WHERE id=?", (unquote(match.group(1)),))
            if cursor.rowcount:
                record_activity(db, "deleted", unquote(match.group(1)), row["name"])
        if cursor.rowcount == 0:
            self.json(404, {"error": "Patient not found"})
        else:
            self.json(200, {"message": "Patient deleted"})

    @staticmethod
    def validate(data):
        patient_id = str(data.get("id", "")).strip()
        name = str(data.get("name", "")).strip()
        age_text = str(data.get("age", "")).strip()
        if not patient_id or len(patient_id) > 32:
            raise ValueError("Patient ID is required (maximum 32 characters)")
        if not name or len(name) > 100:
            raise ValueError("Patient name is required (maximum 100 characters)")
        if not age_text.isdigit() or not 1 <= int(age_text) <= 120:
            raise ValueError("Age must be a whole number between 1 and 120")
        phone = str(data.get("phone", "")).strip()
        if phone and not re.fullmatch(r"[+\d() .-]{7,20}", phone):
            raise ValueError("Enter a valid phone number")
        gender = str(data.get("gender", "")).strip()
        if gender not in ("", "Female", "Male", "Other"):
            raise ValueError("Choose a valid gender")
        appointment = str(data.get("appointment", "")).strip()
        if appointment:
            try:
                appointment = datetime.fromisoformat(appointment.replace("Z", "+00:00")).isoformat(timespec="minutes")
            except ValueError as err:
                raise ValueError("Appointment must be a valid date and time") from err
        result = {"id": patient_id, "name": name, "age": int(age_text), "gender": gender}
        for key in ("phone", "address", "disease", "doctor"):
            result[key] = str(data.get(key, "")).strip()[:250]
        result["appointment"] = appointment
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the local CareDesk hospital management website.")
    parser.add_argument("--port", type=int, default=PORT, help=f"HTTP port to listen on (default: {PORT})")
    args = parser.parse_args()
    migrate_json()
    connect().close()
    server = ThreadingHTTPServer((HOST, args.port), Handler)
    print(f"CareDesk is running at http://{HOST}:{server.server_port}")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
        print("\nServer stopped.")
