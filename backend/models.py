import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'certificates.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Student Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            gender TEXT,
            date_of_birth TEXT,
            programme TEXT,
            branch TEXT,
            regulation TEXT,
            college_name TEXT DEFAULT 'Paavai Engineering College'
        )
    ''')

    # Certificate / Grade Sheet Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS certificates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT NOT NULL,
            sl_no TEXT,
            folio_no TEXT UNIQUE NOT NULL,
            semester INTEGER NOT NULL,
            month_year_of_exam TEXT,
            date_of_publication TEXT,
            credits_registered INTEGER,
            credits_earned INTEGER,
            grade_points_earned INTEGER,
            gpa REAL,
            cgpa REAL,
            certificate_hash TEXT UNIQUE NOT NULL,
            qr_code_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (register_number) REFERENCES students(register_number)
        )
    ''')

    # Subject Results Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subject_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio_no TEXT NOT NULL,
            semester INTEGER NOT NULL,
            course_code TEXT NOT NULL,
            course_title TEXT NOT NULL,
            credits INTEGER,
            letter_grade TEXT,
            grade_point INTEGER,
            result TEXT,
            FOREIGN KEY (folio_no) REFERENCES certificates(folio_no)
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Database tables created successfully!")

if __name__ == '__main__':
    create_tables()