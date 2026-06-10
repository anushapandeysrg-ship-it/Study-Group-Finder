from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import mysql.connector
import os
import datetime

app = Flask(__name__)
CORS(app)

def fix_types(row):
    result = {}
    for k, v in row.items():
        if isinstance(v, datetime.timedelta):
            total = int(v.total_seconds())
            h, rem = divmod(total, 3600)
            m, s   = divmod(rem, 60)
            result[k] = f"{h:02}:{m:02}:{s:02}"
        elif isinstance(v, (datetime.date, datetime.datetime)):
            result[k] = v.isoformat()
        else:
            result[k] = v
    return result

# ── DB CONFIG ─────────────────────────────────────────────────
# Change these to match your MySQL setup
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "user":     os.getenv("DB_USER",     "root"),
    "password": os.getenv("DB_PASSWORD", "root123"),
    "database": os.getenv("DB_NAME",     "study_group_finder"),
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def query(sql, params=(), one=False, write=False):
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if write:
            conn.commit()
            result = {"affected_rows": cur.rowcount, "lastrowid": cur.lastrowid}
        else:
            if one:
                row = cur.fetchone()
                result = fix_types(row) if row else None
            else:
                result = [fix_types(r) for r in cur.fetchall()]
        return result
    except Exception:
        if write:
            conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


# ── DASHBOARD STATS ───────────────────────────────────────────
@app.route("/api/stats")
def stats():
    return jsonify({
        "students":     query("SELECT COUNT(*) AS c FROM Students",     one=True)["c"],
        "groups":       query("SELECT COUNT(*) AS c FROM Study_Groups", one=True)["c"],
        "sessions":     query("SELECT COUNT(*) AS c FROM Sessions",     one=True)["c"],
        "resources":    query("SELECT COUNT(*) AS c FROM Resources",    one=True)["c"],
    })


# ── STUDENTS ──────────────────────────────────────────────────
@app.route("/api/students", methods=["GET"])
def get_students():
    rows = query("""
        SELECT s.*, COUNT(DISTINCT gm.group_id) AS groups_joined
        FROM Students s
        LEFT JOIN Group_Members gm ON s.student_id = gm.student_id
        GROUP BY s.student_id
        ORDER BY s.student_id
    """)
    return jsonify(rows)


@app.route("/api/students", methods=["POST"])
def add_student():
    d = request.json
    try:
        res = query(
            "INSERT INTO Students (name, email, department, year) VALUES (%s,%s,%s,%s)",
            (d["name"], d["email"], d["department"], d["year"]),
            write=True
        )
        return jsonify(res), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "A student with this email already exists"}), 409


@app.route("/api/students/<int:sid>", methods=["DELETE"])
def delete_student(sid):
    res = query("DELETE FROM Students WHERE student_id=%s", (sid,), write=True)
    return jsonify(res)


# ── COURSES ───────────────────────────────────────────────────
@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(query("SELECT * FROM Courses ORDER BY course_id"))


@app.route("/api/courses", methods=["POST"])
def add_course():
    d = request.json
    res = query(
        "INSERT INTO Courses (course_name, department, credits) VALUES (%s,%s,%s)",
        (d["course_name"], d["department"], d.get("credits", 3)),
        write=True
    )
    return jsonify(res), 201


# ── STUDY GROUPS ──────────────────────────────────────────────
@app.route("/api/groups", methods=["GET"])
def get_groups():
    rows = query("""
        SELECT sg.*, c.course_name, s.name AS created_by_name,
               COUNT(DISTINCT gm.student_id) AS member_count,
               ROUND(AVG(f.rating),1)        AS avg_rating
        FROM Study_Groups sg
        JOIN Courses c       ON sg.course_id  = c.course_id
        JOIN Students s      ON sg.created_by = s.student_id
        LEFT JOIN Group_Members gm ON sg.group_id = gm.group_id
        LEFT JOIN Feedback f       ON sg.group_id = f.group_id
        GROUP BY sg.group_id
        ORDER BY sg.group_id
    """)
    return jsonify(rows)


@app.route("/api/groups", methods=["POST"])
def add_group():
    d = request.json
    res = query(
        "INSERT INTO Study_Groups (group_name, course_id, created_by, max_members) VALUES (%s,%s,%s,%s)",
        (d["group_name"], d["course_id"], d["created_by"], d.get("max_members", 10)),
        write=True
    )
    # Auto-add creator as admin member
    if res["lastrowid"]:
        query(
            "INSERT INTO Group_Members (group_id, student_id, role) VALUES (%s,%s,'admin')",
            (res["lastrowid"], d["created_by"]),
            write=True
        )
    return jsonify(res), 201


@app.route("/api/groups/<int:gid>", methods=["DELETE"])
def delete_group(gid):
    res = query("DELETE FROM Study_Groups WHERE group_id=%s", (gid,), write=True)
    return jsonify(res)


# ── GROUP MEMBERS ─────────────────────────────────────────────
@app.route("/api/groups/<int:gid>/members", methods=["GET"])
def get_members(gid):
    rows = query("""
        SELECT gm.*, s.name, s.email, s.department, s.year
        FROM Group_Members gm
        JOIN Students s ON gm.student_id = s.student_id
        WHERE gm.group_id = %s
        ORDER BY gm.role DESC, gm.join_date
    """, (gid,))
    return jsonify(rows)


@app.route("/api/members", methods=["POST"])
def add_member():
    d = request.json
    try:
        res = query(
            "INSERT INTO Group_Members (group_id, student_id, role) VALUES (%s,%s,%s)",
            (d["group_id"], d["student_id"], d.get("role", "member")),
            write=True
        )
        return jsonify(res), 201
    except mysql.connector.IntegrityError as e:
        return jsonify({"error": str(e)}), 409


@app.route("/api/members/<int:mid>", methods=["DELETE"])
def remove_member(mid):
    res = query("DELETE FROM Group_Members WHERE membership_id=%s", (mid,), write=True)
    return jsonify(res)


# ── SESSIONS ──────────────────────────────────────────────────
@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    rows = query("""
        SELECT sess.*, sg.group_name,
               COUNT(a.attendance_id) AS attendees
        FROM Sessions sess
        JOIN Study_Groups sg ON sess.group_id = sg.group_id
        LEFT JOIN Attendance a ON sess.session_id = a.session_id AND a.status='present'
        GROUP BY sess.session_id
        ORDER BY sess.session_date DESC
    """)
    return jsonify(rows)


@app.route("/api/sessions", methods=["POST"])
def add_session():
    d = request.json
    res = query(
        "INSERT INTO Sessions (group_id, topic, session_date, session_time, location) VALUES (%s,%s,%s,%s,%s)",
        (d["group_id"], d["topic"], d["session_date"], d["session_time"], d.get("location","Online")),
        write=True
    )
    return jsonify(res), 201


# ── ATTENDANCE ────────────────────────────────────────────────
@app.route("/api/attendance/<int:session_id>", methods=["GET"])
def get_attendance(session_id):
    rows = query("""
        SELECT a.*, s.name, s.department
        FROM Attendance a
        JOIN Students s ON a.student_id = s.student_id
        WHERE a.session_id = %s
    """, (session_id,))
    return jsonify(rows)


@app.route("/api/attendance", methods=["POST"])
def mark_attendance():
    d = request.json
    try:
        res = query(
            "INSERT INTO Attendance (session_id, student_id, status) VALUES (%s,%s,%s)",
            (d["session_id"], d["student_id"], d.get("status","present")),
            write=True
        )
        return jsonify(res), 201
    except mysql.connector.IntegrityError:
        res = query(
            "UPDATE Attendance SET status=%s WHERE session_id=%s AND student_id=%s",
            (d.get("status","present"), d["session_id"], d["student_id"]),
            write=True
        )
        return jsonify(res)


# ── RESOURCES ─────────────────────────────────────────────────
@app.route("/api/resources", methods=["GET"])
def get_resources():
    rows = query("""
        SELECT r.*, sg.group_name, s.name AS uploader
        FROM Resources r
        JOIN Study_Groups sg ON r.group_id    = sg.group_id
        JOIN Students s      ON r.uploaded_by = s.student_id
        ORDER BY r.upload_date DESC
    """)
    return jsonify(rows)


@app.route("/api/resources", methods=["POST"])
def add_resource():
    d = request.json
    res = query(
        "INSERT INTO Resources (group_id, uploaded_by, title, file_link, description) VALUES (%s,%s,%s,%s,%s)",
        (d["group_id"], d["uploaded_by"], d["title"], d.get("file_link",""), d.get("description","")),
        write=True
    )
    return jsonify(res), 201


@app.route("/api/resources/<int:rid>", methods=["DELETE"])
def delete_resource(rid):
    res = query("DELETE FROM Resources WHERE resource_id=%s", (rid,), write=True)
    return jsonify(res)


# ── FEEDBACK ──────────────────────────────────────────────────
@app.route("/api/feedback", methods=["GET"])
def get_feedback():
    rows = query("""
        SELECT f.*, sg.group_name, s.name AS reviewer
        FROM Feedback f
        JOIN Study_Groups sg ON f.group_id  = sg.group_id
        JOIN Students s      ON f.student_id = s.student_id
        ORDER BY f.created_at DESC
    """)
    return jsonify(rows)


@app.route("/api/feedback", methods=["POST"])
def add_feedback():
    d = request.json
    try:
        res = query(
            "INSERT INTO Feedback (group_id, student_id, rating, comments) VALUES (%s,%s,%s,%s)",
            (d["group_id"], d["student_id"], d["rating"], d.get("comments","")),
            write=True
        )
        return jsonify(res), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "Feedback already submitted for this group"}), 409


@app.route("/api/groups/<int:gid>/leave/<int:sid>", methods=["DELETE"])
def leave_group(gid, sid):
    # Prevent the admin/creator from leaving
    group = query("SELECT created_by FROM Study_Groups WHERE group_id=%s", (gid,), one=True)
    if group and group["created_by"] == sid:
        return jsonify({"error": "Group creator cannot leave the group"}), 403
    res = query(
        "DELETE FROM Group_Members WHERE group_id=%s AND student_id=%s",
        (gid, sid), write=True
    )
    return jsonify(res)


@app.route("/")
def serve_frontend():
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
    return send_from_directory(frontend_path, "index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)