-- ============================================================
--  STUDENT STUDY GROUP FINDER  |  Database Schema
--  MySQL 8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS study_group_finder;
USE study_group_finder;

-- ── 1. STUDENTS ──────────────────────────────────────────────
CREATE TABLE Students (
    student_id   INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(150) NOT NULL UNIQUE,
    department   VARCHAR(100) NOT NULL,
    year         TINYINT NOT NULL CHECK (year BETWEEN 1 AND 6),
    joined_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── 2. COURSES ───────────────────────────────────────────────
CREATE TABLE Courses (
    course_id    INT AUTO_INCREMENT PRIMARY KEY,
    course_name  VARCHAR(150) NOT NULL,
    department   VARCHAR(100) NOT NULL,
    credits      TINYINT DEFAULT 3
);

-- ── 3. STUDY GROUPS ──────────────────────────────────────────
CREATE TABLE Study_Groups (
    group_id     INT AUTO_INCREMENT PRIMARY KEY,
    group_name   VARCHAR(150) NOT NULL,
    course_id    INT NOT NULL,
    created_by   INT NOT NULL,
    max_members  TINYINT DEFAULT 10,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id)  REFERENCES Courses(course_id)  ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES Students(student_id) ON DELETE CASCADE
);

-- ── 4. GROUP MEMBERS ─────────────────────────────────────────
-- Many-to-Many: Students ↔ Study_Groups
CREATE TABLE Group_Members (
    membership_id INT AUTO_INCREMENT PRIMARY KEY,
    group_id      INT NOT NULL,
    student_id    INT NOT NULL,
    role          ENUM('admin', 'member') DEFAULT 'member',
    join_date     DATE NOT NULL DEFAULT (CURDATE()),
    UNIQUE KEY uq_group_student (group_id, student_id),
    FOREIGN KEY (group_id)   REFERENCES Study_Groups(group_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES Students(student_id)   ON DELETE CASCADE
);

-- ── 5. SESSIONS / MEETINGS ───────────────────────────────────
CREATE TABLE Sessions (
    session_id   INT AUTO_INCREMENT PRIMARY KEY,
    group_id     INT NOT NULL,
    topic        VARCHAR(200) NOT NULL,
    session_date DATE NOT NULL,
    session_time TIME NOT NULL,
    location     VARCHAR(200) DEFAULT 'Online',
    FOREIGN KEY (group_id) REFERENCES Study_Groups(group_id) ON DELETE CASCADE
);

-- ── 6. ATTENDANCE ────────────────────────────────────────────
CREATE TABLE Attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id    INT NOT NULL,
    student_id    INT NOT NULL,
    status        ENUM('present', 'absent') DEFAULT 'present',
    UNIQUE KEY uq_session_student (session_id, student_id),
    FOREIGN KEY (session_id) REFERENCES Sessions(session_id)   ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES Students(student_id)   ON DELETE CASCADE
);

-- ── 7. RESOURCES / MATERIALS ─────────────────────────────────
CREATE TABLE Resources (
    resource_id   INT AUTO_INCREMENT PRIMARY KEY,
    group_id      INT NOT NULL,
    uploaded_by   INT NOT NULL,
    title         VARCHAR(200) NOT NULL,
    file_link     VARCHAR(500),
    description   TEXT,
    upload_date   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (group_id)    REFERENCES Study_Groups(group_id) ON DELETE CASCADE,
    FOREIGN KEY (uploaded_by) REFERENCES Students(student_id)   ON DELETE CASCADE
);

-- ── 8. FEEDBACK / RATINGS ────────────────────────────────────
CREATE TABLE Feedback (
    feedback_id  INT AUTO_INCREMENT PRIMARY KEY,
    group_id     INT NOT NULL,
    student_id   INT NOT NULL,
    rating       TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comments     TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_group_feedback (group_id, student_id),
    FOREIGN KEY (group_id)   REFERENCES Study_Groups(group_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES Students(student_id)   ON DELETE CASCADE
);

-- ============================================================
--  SAMPLE DATA
-- ============================================================

INSERT INTO Students (name, email, department, year) VALUES
('Arjun Sharma',    'arjun@college.edu',   'Computer Science', 2),
('Priya Mehta',     'priya@college.edu',   'Computer Science', 3),
('Rohit Das',       'rohit@college.edu',   'Electronics',      2),
('Sneha Iyer',      'sneha@college.edu',   'Mathematics',      1),
('Karan Patel',     'karan@college.edu',   'Computer Science', 3),
('Ananya Reddy',    'ananya@college.edu',  'Electronics',      2),
('Vikram Singh',    'vikram@college.edu',  'Mathematics',      4),
('Divya Nair',      'divya@college.edu',   'Computer Science', 1);

INSERT INTO Courses (course_name, department, credits) VALUES
('Data Structures & Algorithms', 'Computer Science', 4),
('Database Management Systems',  'Computer Science', 4),
('Signals & Systems',            'Electronics',      3),
('Linear Algebra',               'Mathematics',      3),
('Operating Systems',            'Computer Science', 4);

INSERT INTO Study_Groups (group_name, course_id, created_by, max_members) VALUES
('DSA Warriors',       1, 1, 6),
('DBMS Squad',         2, 2, 8),
('Signal Hackers',     3, 3, 5),
('Linear Algebra Club',4, 7, 6),
('OS Ninjas',          5, 5, 8);

INSERT INTO Group_Members (group_id, student_id, role, join_date) VALUES
(1, 1, 'admin',  '2025-01-10'),
(1, 2, 'member', '2025-01-11'),
(1, 5, 'member', '2025-01-12'),
(2, 2, 'admin',  '2025-01-10'),
(2, 1, 'member', '2025-01-13'),
(2, 8, 'member', '2025-01-14'),
(3, 3, 'admin',  '2025-01-10'),
(3, 6, 'member', '2025-01-11'),
(4, 7, 'admin',  '2025-01-10'),
(4, 4, 'member', '2025-01-15'),
(5, 5, 'admin',  '2025-01-10'),
(5, 1, 'member', '2025-01-16');

INSERT INTO Sessions (group_id, topic, session_date, session_time, location) VALUES
(1, 'Binary Trees & Recursion',   '2025-05-15', '10:00:00', 'Library Room 3'),
(1, 'Graph Algorithms – BFS/DFS', '2025-05-20', '11:00:00', 'Online – Meet'),
(2, 'ER Diagrams & Normalization','2025-05-14', '14:00:00', 'Lab 101'),
(2, 'SQL Joins & Subqueries',     '2025-05-21', '15:00:00', 'Lab 101'),
(3, 'Fourier Transform Basics',   '2025-05-16', '09:00:00', 'Online – Zoom'),
(4, 'Eigenvalues & Eigenvectors', '2025-05-18', '16:00:00', 'Math Block B2'),
(5, 'Process Scheduling',         '2025-05-19', '13:00:00', 'CS Seminar Hall');

INSERT INTO Attendance (session_id, student_id, status) VALUES
(1, 1, 'present'), (1, 2, 'present'), (1, 5, 'absent'),
(2, 1, 'absent'),  (2, 2, 'present'), (2, 5, 'present'),
(3, 2, 'present'), (3, 1, 'present'), (3, 8, 'absent'),
(4, 2, 'present'), (4, 1, 'absent'),  (4, 8, 'present'),
(5, 3, 'present'), (5, 6, 'present'),
(6, 7, 'present'), (6, 4, 'present'),
(7, 5, 'present'), (7, 1, 'present');

INSERT INTO Resources (group_id, uploaded_by, title, file_link, description) VALUES
(1, 1, 'Binary Tree Slides',      'https://drive.google.com/file1', 'Lecture slides for trees'),
(1, 2, 'Graph Notes PDF',         'https://drive.google.com/file2', 'Hand-written notes on graphs'),
(2, 2, 'DBMS ER Diagram Sheet',   'https://drive.google.com/file3', 'Cheat sheet for ER modeling'),
(3, 3, 'Fourier Transform Guide', 'https://drive.google.com/file4', 'Step-by-step derivations'),
(4, 7, 'Linear Algebra Formulas', 'https://drive.google.com/file5', 'Formula sheet for exam prep'),
(5, 5, 'OS Process Notes',        'https://drive.google.com/file6', 'Scheduling algorithm notes');

INSERT INTO Feedback (group_id, student_id, rating, comments) VALUES
(1, 2, 5, 'Very helpful sessions, great group!'),
(1, 5, 4, 'Good but sessions could be longer'),
(2, 1, 5, 'Best study group for DBMS'),
(2, 8, 3, 'Decent, need more practice problems'),
(3, 6, 4, 'Really liked the online format'),
(4, 4, 5, 'Vikram explains very clearly'),
(5, 1, 4, 'Well organized, good material');
