import sqlite3

DB_NAME = "study_planner.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            difficulty INTEGER NOT NULL,
            total_topics INTEGER NOT NULL,
            completed_topics INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

def get_all_subjects():
    conn = get_db()
    subjects = conn.execute(
        "SELECT * FROM subjects ORDER BY exam_date"
    ).fetchall()
    conn.close()
    return subjects

def add_subject(data):
    conn = get_db()

    conn.execute("""
        INSERT INTO subjects
        (name, exam_date, start_time, end_time,
         difficulty, total_topics)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

def delete_subject(subject_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM subjects WHERE id = ?",
        (subject_id,)
    )
    conn.commit()
    conn.close()

def update_progress(subject_id, completed):
    conn = get_db()
    conn.execute("""
        UPDATE subjects
        SET completed_topics = ?
        WHERE id = ?
    """, (completed, subject_id))
    conn.commit()
    conn.close()