# 📚 StudySync — Student Study Group Finder
## DBMS Assignment Project

---

## 📁 Project Structure

```
study-group-finder/
├── database/
│   └── schema.sql          ← Run this in MySQL first
├── backend/
│   ├── app.py              ← Flask REST API
│   └── requirements.txt
└── frontend/
    └── index.html          ← Open in browser
```

---

## 🗄️ Database Tables (8 tables)

| # | Table | Purpose |
|---|-------|---------|
| 1 | Students | Registered users |
| 2 | Courses | Available courses/subjects |
| 3 | Study_Groups | Study groups linked to courses |
| 4 | Group_Members | Many-to-many: students ↔ groups |
| 5 | Sessions | Scheduled study meetings |
| 6 | Attendance | Who attended which session |
| 7 | Resources | Shared notes/files per group |
| 8 | Feedback | Ratings and reviews of groups |

---

## ⚙️ Setup (Step by Step)

### Step 1 — Set up MySQL database

1. Open MySQL Workbench or terminal
2. Run the schema file:
   ```sql
   source /path/to/database/schema.sql
   ```
   Or paste contents directly into MySQL Workbench and execute.

---

### Step 2 — Configure the backend

1. Open `backend/app.py`
2. Find this section and update your MySQL password:
   ```python
   DB_CONFIG = {
       "host":     "localhost",
       "user":     "root",
       "password": "YOUR_MYSQL_PASSWORD_HERE",  ← change this
       "database": "study_group_finder",
   }
   ```

---

### Step 3 — Install Python dependencies

Open terminal in the `backend/` folder:

```bash
pip install -r requirements.txt
```

---

### Step 4 — Start the backend server

```bash
cd backend
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
```

---

### Step 5 — Open the frontend

Just open `frontend/index.html` in your browser.

> **Note:** Keep the Flask server running (Step 4) while using the frontend.

---

## 🔗 Key Relationships (for Viva)

```
Students  ──<  Group_Members  >──  Study_Groups
                                        │
                              ┌─────────┼──────────┐
                           Sessions  Resources  Feedback
                              │
                          Attendance
```

- **Many-to-Many:** Students ↔ Groups (via Group_Members)
- **One-to-Many:** Group → Sessions, Group → Resources, Group → Feedback
- **One-to-Many:** Session → Attendance

---

## 🚀 Features Implemented

- ✅ Add / delete students
- ✅ Create / delete study groups
- ✅ Schedule sessions with date, time, location
- ✅ Upload shared resources with links
- ✅ Submit ratings and feedback per group
- ✅ Live dashboard with counts across all tables
- ✅ All changes reflect immediately in the frontend

---

## 📌 API Endpoints (for Viva)

| Method | Endpoint | Action |
|--------|----------|--------|
| GET | /api/stats | Dashboard counts |
| GET/POST | /api/students | List / add students |
| DELETE | /api/students/:id | Remove student |
| GET/POST | /api/groups | List / create groups |
| GET/POST | /api/sessions | List / schedule sessions |
| GET/POST | /api/resources | List / upload resources |
| GET/POST | /api/feedback | List / submit feedback |
| GET/POST | /api/attendance/:id | Attendance per session |
