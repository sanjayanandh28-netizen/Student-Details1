import hashlib
import os
import sqlite3
import pandas as pd

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "edupulse_academic_v2.db")


def get_connection():
  os.makedirs(DB_DIR, exist_ok=True)
  conn = sqlite3.connect(DB_PATH, check_same_thread=False)
  conn.row_factory = sqlite3.Row
  return conn


def hash_password(password: str) -> str:
  return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
  conn = get_connection()
  cur = conn.cursor()

  cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Admin', 'Teacher')),
            department TEXT NOT NULL
        )
    """)

  cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL,
            department TEXT NOT NULL,
            semester INTEGER NOT NULL,
            study_hours REAL NOT NULL
        )
    """)

  cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            attendance_pct REAL NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        )
    """)

  cur.execute("""
        CREATE TABLE IF NOT EXISTS academic_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            internal_marks REAL NOT NULL,
            assignment_marks REAL NOT NULL,
            prev_sem_marks REAL NOT NULL,
            final_exam_marks REAL NOT NULL,
            mathematics REAL NOT NULL,
            data_structures REAL NOT NULL,
            computer_networks REAL NOT NULL,
            database_systems REAL NOT NULL,
            operating_systems REAL NOT NULL,
            subject_6 REAL DEFAULT 75.0,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        )
    """)

  required_cols = {
      "mathematics": "REAL DEFAULT 75.0",
      "data_structures": "REAL DEFAULT 75.0",
      "computer_networks": "REAL DEFAULT 75.0",
      "database_systems": "REAL DEFAULT 75.0",
      "operating_systems": "REAL DEFAULT 75.0",
      "subject_6": "REAL DEFAULT 75.0",
  }
  cur.execute("PRAGMA table_info(academic_records)")
  existing_cols = {row[1] for row in cur.fetchall()}
  for col_name, col_def in required_cols.items():
    if col_name not in existing_cols:
      cur.execute(f"ALTER TABLE academic_records ADD COLUMN {col_name} {col_def}")

  cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            predicted_marks REAL NOT NULL,
            risk_level TEXT NOT NULL,
            support_category TEXT NOT NULL,
            explanation TEXT NOT NULL,
            model_used TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        )
    """)

  cur.execute("""
        CREATE TABLE IF NOT EXISTS ai_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

  default_users = [
      (
          "admin",
          hash_password("admin123"),
          "Dr. R. Subramanian (Dean)",
          "Admin",
          "All",
      ),
      (
          "it_faculty",
          hash_password("teach123"),
          "Prof. K. Meenakshi",
          "Teacher",
          "Information Technology",
      ),
      (
          "cs_faculty",
          hash_password("teach123"),
          "Prof. A. Karthikeyan",
          "Teacher",
          "Computer Science",
      ),
      (
          "vlsi_faculty",
          hash_password("teach123"),
          "Prof. S. Divya",
          "Teacher",
          "VLSI",
      ),
  ]
  for u in default_users:
    cur.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, full_name, role,"
        " department) VALUES (?, ?, ?, ?, ?)",
        u,
    )

  cur.execute("SELECT COUNT(*) FROM students")
  if cur.fetchone()[0] == 0:
    seed_students(conn)

  conn.commit()
  conn.close()


def seed_students(conn):
  cur = conn.cursor()
  students_data = [
      (
          "25ITC01",
          "AKSHAYA S",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          87.5,
          87.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC02",
          "ANISHA SELVA CHRISTY P",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          83.0,
          82.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC03",
          "ARUL SELVI P",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          76.5,
          75.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC04",
          "ATCHAYA LAKSHMI B",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          62.5,
          65.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC05",
          "DHANUJALAKSHMI P",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          52.0,
          50.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC06",
          "DHARSHINI. V",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          90.5,
          88.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC07",
          "DHAYA S",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          81.5,
          83.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC08",
          "EVANGELIN JEBA SHINY J M",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          75.0,
          76.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC09",
          "FATHIMA SAHANNARA M",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          65.5,
          62.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC10",
          "GAYATHRI C",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          50.5,
          51.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC11",
          "JOSHIKA L",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          89.0,
          89.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC12",
          "KEERTHANA.G.D",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          84.5,
          84.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC13",
          "LATSHANA M",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          73.5,
          73.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC14",
          "MADHUMATHI.J",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          64.0,
          63.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC15",
          "MAHIMA B",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          53.5,
          52.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC16",
          "MEENAKSHI C",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          87.5,
          90.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC17",
          "MUTHALAGU E",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          83.0,
          81.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC18",
          "POOJA P",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          76.5,
          74.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC19",
          "PRADHASNA. D",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          62.5,
          64.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC20",
          "RIYA KIRUBA A",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          52.0,
          53.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC21",
          "SAMPRITHA NB",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          90.5,
          87.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC22",
          "SANTHIYA V",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          81.5,
          82.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC23",
          "SASMITHA SHREE R",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          75.0,
          75.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC24",
          "SIVARANJANI K S",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          65.5,
          65.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC25",
          "SUBHA SRI S",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          50.5,
          50.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC26",
          "SWEETYLIN JERUSHA.A",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          89.0,
          88.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC27",
          "SWETHA S",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          84.5,
          83.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC28",
          "VINAYINI B S",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          73.5,
          76.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC29",
          "VISHALINI.R",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          64.0,
          62.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC30",
          "YUVADHARSHINI K",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          53.5,
          51.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC31",
          "ABISHEK MANI P.Y",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          87.5,
          89.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC32",
          "AJAI KUMAR E",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          83.0,
          84.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC33",
          "AKASH KUMAR A",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          76.5,
          73.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC34",
          "ARAVINDPANDIYAN M",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          62.5,
          63.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC35",
          "CHARAN DHEV S",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          52.0,
          52.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC36",
          "CHIRADEEP K.V",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          90.5,
          90.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC37",
          "DEEPAK KIRLOOSH M",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          81.5,
          81.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC38",
          "DEVADHARSAN.S.S",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          75.0,
          74.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC39",
          "DURAIPANDI.K",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          65.5,
          64.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC40",
          "GOKULNATH K V",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          50.5,
          53.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC41",
          "GOVINDHA RAJ S",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          89.0,
          87.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC42",
          "GURU MUNIYANDI R",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          84.5,
          82.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC43",
          "HARI KRISHNA GOKUL.M",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          73.5,
          75.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC44",
          "HARIBALAN V",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          64.0,
          65.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC45",
          "HARIGREEVA V",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          53.5,
          50.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC46",
          "HARIHARAN I",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          87.5,
          88.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC47",
          "KAVINNITHISHT S",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          83.0,
          83.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC48",
          "LAKSHMANA PERUMAL R",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          76.5,
          76.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC49",
          "MOHAMED RIYAS J",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          62.5,
          62.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC50",
          "MUTHU JAYA SURYA M",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          52.0,
          51.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC51",
          "MUTHUKRISHNAN R",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          90.5,
          89.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC52",
          "RAJKUMAR S",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          81.5,
          84.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC53",
          "SAAI PRANAV PM",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          75.0,
          73.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
      (
          "25ITC54",
          "SANJAY ANANDHL S",
          "Information Technology",
          3,
          2.3,
          75.0,
          33.0,
          35.0,
          65.0,
          64.5,
          65.5,
          63.5,
          63.5,
          65.0,
          63.0,
          64.5,
      ),
      (
          "25ITC55",
          "SERAN S",
          "Information Technology",
          3,
          1.7,
          68.0,
          27.0,
          30.0,
          55.0,
          52.0,
          50.5,
          52.5,
          51.5,
          53.0,
          51.0,
          52.5,
      ),
      (
          "25ITC56",
          "SHARVESHVARAN N",
          "Information Technology",
          3,
          4.1,
          93.0,
          46.0,
          47.0,
          88.0,
          90.0,
          89.0,
          90.5,
          88.5,
          90.0,
          88.0,
          89.5,
      ),
      (
          "25ITC57",
          "SOMESHWARAN M",
          "Information Technology",
          3,
          3.6,
          89.0,
          42.0,
          44.0,
          81.0,
          83.5,
          84.5,
          81.5,
          82.5,
          84.0,
          82.0,
          83.5,
      ),
      (
          "25ITC58",
          "TAMIL SELVAN A",
          "Information Technology",
          3,
          3.0,
          83.0,
          38.0,
          40.0,
          74.0,
          75.5,
          73.5,
          74.5,
          74.5,
          76.0,
          74.0,
          75.5,
      ),
  ]

  for row in students_data:
    (
        sid,
        name,
        dept,
        sem,
        hrs,
        att,
        internal,
        assign,
        prev_sem,
        final_m,
        m1,
        m2,
        m3,
        m4,
        m5,
        m6,
    ) = row
    cur.execute(
        "INSERT OR IGNORE INTO students (student_id, student_name,"
        " department, semester, study_hours) VALUES (?, ?, ?, ?, ?)",
        (sid, name, dept, sem, hrs),
    )
    cur.execute(
        "INSERT OR IGNORE INTO attendance (student_id, attendance_pct) VALUES"
        " (?, ?)",
        (sid, att),
    )
    cur.execute(
        """
            INSERT OR IGNORE INTO academic_records (
                student_id, internal_marks, assignment_marks, prev_sem_marks, final_exam_marks,
                mathematics, data_structures, computer_networks, database_systems, operating_systems, subject_6
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
        (
            sid,
            internal,
            assign,
            prev_sem,
            final_m,
            m1,
            m2,
            m3,
            m4,
            m5,
            m6,
        ),
    )

  conn.commit()


def fetch_all_students_df(department_filter: str = "All") -> pd.DataFrame:
  conn = get_connection()
  query = """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            s.semester,
            s.study_hours,
            a.attendance_pct,
            r.internal_marks,
            r.assignment_marks,
            r.prev_sem_marks,
            r.final_exam_marks,
            COALESCE(r.mathematics, 75.0) AS mathematics,
            COALESCE(r.data_structures, 75.0) AS data_structures,
            COALESCE(r.computer_networks, 75.0) AS computer_networks,
            COALESCE(r.database_systems, 75.0) AS database_systems,
            COALESCE(r.operating_systems, 75.0) AS operating_systems,
            COALESCE(r.subject_6, 75.0) AS subject_6,
            COALESCE(p.predicted_marks, r.final_exam_marks) AS predicted_marks,
            COALESCE(p.risk_level, 'Pending') AS risk_level,
            COALESCE(p.support_category, 'Not Evaluated') AS support_category,
            COALESCE(p.explanation, 'Model evaluation pending.') AS explanation,
            COALESCE(p.model_used, 'None') AS model_used
        FROM students s
        JOIN attendance a ON s.student_id = a.student_id
        JOIN academic_records r ON s.student_id = r.student_id
        LEFT JOIN predictions p ON s.student_id = p.student_id
    """
  if department_filter and department_filter != "All":
    query += " WHERE s.department = ?"
    df = pd.read_sql_query(query, conn, params=(department_filter,))
  else:
    df = pd.read_sql_query(query, conn)
  conn.close()
  return df


def register_user(
    username: str, password: str, full_name: str, role: str, department: str
):
  conn = get_connection()
  cur = conn.cursor()
  try:
    cur.execute(
        "INSERT INTO users (username, password_hash, full_name, role,"
        " department) VALUES (?, ?, ?, ?, ?)",
        (
            username.strip(),
            hash_password(password),
            full_name.strip(),
            role,
            department,
        ),
    )
    conn.commit()
    return True, "Account created successfully! You can now sign in."
  except sqlite3.IntegrityError:
    return False, "Username already exists. Please choose a different username."
  finally:
    conn.close()


def add_or_update_student(data: dict):
  conn = get_connection()
  cur = conn.cursor()
  sid = data["student_id"].strip().upper()
  cur.execute("SELECT student_id FROM students WHERE student_id = ?", (sid,))
  exists = cur.fetchone() is not None

  if exists:
    cur.execute(
        """
            UPDATE students
            SET student_name = ?, department = ?, semester = ?, study_hours = ?
            WHERE student_id = ?
        """,
        (
            data["student_name"].strip(),
            data["department"],
            int(data["semester"]),
            float(data["study_hours"]),
            sid,
        ),
    )
    cur.execute(
        """
            UPDATE attendance SET attendance_pct = ? WHERE student_id = ?
        """,
        (float(data["attendance_pct"]), sid),
    )
    cur.execute(
        """
            UPDATE academic_records
            SET internal_marks = ?, assignment_marks = ?, prev_sem_marks = ?, final_exam_marks = ?,
                mathematics = ?, data_structures = ?, computer_networks = ?, database_systems = ?,
                operating_systems = ?, subject_6 = ?
            WHERE student_id = ?
        """,
        (
            float(data["internal_marks"]),
            float(data["assignment_marks"]),
            float(data["prev_sem_marks"]),
            float(data["final_exam_marks"]),
            float(data["mathematics"]),
            float(data["data_structures"]),
            float(data["computer_networks"]),
            float(data["database_systems"]),
            float(data["operating_systems"]),
            float(data.get("subject_6", 75.0)),
            sid,
        ),
    )
    msg = f"Updated academic profile for {data['student_name']} ({sid})."
  else:
    cur.execute(
        """
            INSERT INTO students (student_id, student_name, department, semester, study_hours)
            VALUES (?, ?, ?, ?, ?)
        """,
        (
            sid,
            data["student_name"].strip(),
            data["department"],
            int(data["semester"]),
            float(data["study_hours"]),
        ),
    )
    cur.execute(
        """
            INSERT INTO attendance (student_id, attendance_pct) VALUES (?, ?)
        """,
        (sid, float(data["attendance_pct"])),
    )
    cur.execute(
        """
            INSERT INTO academic_records (
                student_id, internal_marks, assignment_marks, prev_sem_marks, final_exam_marks,
                mathematics, data_structures, computer_networks, database_systems, operating_systems, subject_6
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            sid,
            float(data["internal_marks"]),
            float(data["assignment_marks"]),
            float(data["prev_sem_marks"]),
            float(data["final_exam_marks"]),
            float(data["mathematics"]),
            float(data["data_structures"]),
            float(data["computer_networks"]),
            float(data["database_systems"]),
            float(data["operating_systems"]),
            float(data.get("subject_6", 75.0)),
        ),
    )
    msg = f"Added new student record: {data['student_name']} ({sid})."

  conn.commit()
  conn.close()
  return msg


upsert_student = add_or_update_student


def delete_student(student_id: str):
  conn = get_connection()
  cur = conn.cursor()
  cur.execute("DELETE FROM predictions WHERE student_id = ?", (student_id,))
  cur.execute(
      "DELETE FROM academic_records WHERE student_id = ?", (student_id,)
  )
  cur.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
  cur.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
  conn.commit()
  conn.close()


def save_predictions(predictions_list: list):
  conn = get_connection()
  cur = conn.cursor()
  for p in predictions_list:
    sid = p.get("student_id") or p.get("id")
    if not sid:
      continue
    pred_marks = float(
        p.get("predicted_marks", p.get("final_exam_marks", 0.0))
    )
    risk = str(p.get("risk_level", p.get("risk", "Pending")))
    support = str(
        p.get("support_category", p.get("support", "Not Evaluated"))
    )
    explanation = str(
        p.get("explanation", p.get("reason", "Model evaluation pending."))
    )
    model_used = str(p.get("model_used", p.get("model", "ML Model")))
    cur.execute(
        """
            INSERT INTO predictions (student_id, predicted_marks, risk_level, support_category, explanation, model_used)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id) DO UPDATE SET
                predicted_marks = excluded.predicted_marks,
                risk_level = excluded.risk_level,
                support_category = excluded.support_category,
                explanation = excluded.explanation,
                model_used = excluded.model_used
        """,
        (sid, pred_marks, risk, support, explanation, model_used),
    )
  conn.commit()
  conn.close()


save_predictions_batch = save_predictions


def log_ai_message(username: str, role: str, message: str):
  conn = get_connection()
  cur = conn.cursor()
  cur.execute(
      "INSERT INTO ai_logs (username, role, message) VALUES (?, ?, ?)",
      (username, role, message),
  )
  conn.commit()
  conn.close()


def clear_ai_history(username: str):
  conn = get_connection()
  cur = conn.cursor()
  cur.execute("DELETE FROM ai_logs WHERE username = ?", (username,))
  conn.commit()
  conn.close()
