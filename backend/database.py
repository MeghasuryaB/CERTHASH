import sqlite3
import hashlib
import json
import qrcode
import io
import base64
from datetime import datetime
from blockchain import init_blockchain

DB_NAME = 'certificates.db'

# ─────────────────────────────────────────
# INITIALIZE DATABASE
# ─────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Main certificates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS certificates (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            folio_no            TEXT UNIQUE NOT NULL,
            sl_no               TEXT,
            name                TEXT NOT NULL,
            register_number     TEXT NOT NULL,
            gender              TEXT,
            date_of_birth       TEXT,
            programme           TEXT,
            branch              TEXT,
            regulation          TEXT,
            semester            TEXT,
            month_year_of_exam  TEXT,
            date_of_publication TEXT,
            credits_registered  TEXT,
            credits_earned      TEXT,
            grade_points_earned TEXT,
            gpa                 TEXT,
            cgpa                TEXT,
            certificate_hash    TEXT NOT NULL,
            qr_code             TEXT,
            created_at          TEXT
        )
    ''')

    # Subjects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subjects (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            folio_no     TEXT NOT NULL,
            course_code  TEXT,
            course_title TEXT,
            credits      TEXT,
            letter_grade TEXT,
            grade_point  TEXT,
            result       TEXT,
            FOREIGN KEY (folio_no) REFERENCES certificates(folio_no)
        )
    ''')

    conn.commit()
    conn.close()
    init_blockchain()
    print("✅ Database initialized successfully!")


# ─────────────────────────────────────────
# GENERATE SHA-256 HASH
# ─────────────────────────────────────────
def generate_hash(data):
    hash_string = (
        str(data.get('folio_no', '')) +
        str(data.get('name', '')) +
        str(data.get('register_number', '')) +
        str(data.get('programme', '')) +
        str(data.get('branch', '')) +
        str(data.get('semester', '')) +
        str(data.get('cgpa', '')) +
        str(data.get('month_year_of_exam', ''))
    )
    return hashlib.sha256(hash_string.encode()).hexdigest()


# ─────────────────────────────────────────
# GENERATE QR CODE
# ─────────────────────────────────────────
def generate_qr(folio_no, certificate_hash):
    verify_url = (
        f"http://127.0.0.1:5500/verify.html"
        f"?folio={folio_no}&hash={certificate_hash}"
    )

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=6,
        border=2
    )
    qr.add_data(verify_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return qr_base64


# ─────────────────────────────────────────
# ADD CERTIFICATE
# ─────────────────────────────────────────
def add_certificate(data):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Check if folio already exists
        cursor.execute(
            'SELECT folio_no FROM certificates WHERE folio_no = ?',
            (data.get('folio_no'),)
        )
        if cursor.fetchone():
            conn.close()
            return {
                'success': False,
                'message': f"Certificate with Folio No {data.get('folio_no')} already exists!"
            }

        # Generate hash and QR
        certificate_hash = generate_hash(data)
        qr_code = generate_qr(data.get('folio_no'), certificate_hash)
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Insert certificate
        cursor.execute('''
            INSERT INTO certificates (
                folio_no, sl_no, name, register_number,
                gender, date_of_birth, programme, branch,
                regulation, semester, month_year_of_exam,
                date_of_publication, credits_registered,
                credits_earned, grade_points_earned, gpa,
                cgpa, certificate_hash, qr_code, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('folio_no'),
            data.get('sl_no'),
            data.get('name'),
            data.get('register_number'),
            data.get('gender'),
            data.get('date_of_birth'),
            data.get('programme'),
            data.get('branch'),
            data.get('regulation'),
            data.get('semester'),
            data.get('month_year_of_exam'),
            data.get('date_of_publication'),
            data.get('credits_registered'),
            data.get('credits_earned'),
            data.get('grade_points_earned'),
            data.get('gpa'),
            data.get('cgpa'),
            certificate_hash,
            qr_code,
            created_at
        ))

        # Insert subjects
        subjects = data.get('subjects', [])
        for sub in subjects:
            cursor.execute('''
                INSERT INTO subjects (
                    folio_no, course_code, course_title,
                    credits, letter_grade, grade_point, result
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('folio_no'),
                sub.get('course_code'),
                sub.get('course_title'),
                sub.get('credits'),
                sub.get('letter_grade'),
                sub.get('grade_point'),
                sub.get('result')
            ))

        conn.commit()
        conn.close()

        return {
            'success': True,
            'message': 'Certificate added successfully!',
            'folio_no': data.get('folio_no'),
            'certificate_hash': certificate_hash
        }

    except Exception as e:
        return {'success': False, 'message': str(e)}


# ─────────────────────────────────────────
# GET CERTIFICATE BY FOLIO
# ─────────────────────────────────────────
def get_certificate(folio_no):
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get certificate
        cursor.execute(
            'SELECT * FROM certificates WHERE folio_no = ?',
            (folio_no,)
        )
        cert = cursor.fetchone()

        if not cert:
            conn.close()
            return {'success': False, 'message': 'Certificate not found!'}

        cert_dict = dict(cert)

        # Get subjects
        cursor.execute(
            'SELECT * FROM subjects WHERE folio_no = ?',
            (folio_no,)
        )
        subjects = cursor.fetchall()
        cert_dict['subjects'] = [dict(sub) for sub in subjects]

        conn.close()
        return {'success': True, 'certificate': cert_dict}

    except Exception as e:
        return {'success': False, 'message': str(e)}


# ─────────────────────────────────────────
# VERIFY CERTIFICATE
# ─────────────────────────────────────────
# ─────────────────────────────────────────
# VERIFY CERTIFICATE
# ─────────────────────────────────────────
def verify_certificate(folio_no, certificate_hash):
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM certificates WHERE folio_no = ?',
            (folio_no,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return {'status': 'not_found'}

        stored_hash = row['certificate_hash']

        if stored_hash == certificate_hash:
            return {
                'status': 'genuine',
                'certificate': {
                    'name':               row['name'],
                    'folio_no':           row['folio_no'],
                    'register_number':    row['register_number'],
                    'programme':          row['programme'],
                    'branch':             row['branch'],
                    'semester':           row['semester'],
                    'cgpa':               row['cgpa'],
                    'month_year_of_exam': row['month_year_of_exam']
                }
            }
        else:
            return {'status': 'tampered'}

    except Exception as e:
        return {'status': 'error', 'message': str(e)}
# ─────────────────────────────────────────
# GET ALL CERTIFICATES
# ─────────────────────────────────────────
def get_all_certificates():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            'SELECT folio_no, name, register_number, programme, branch, semester, cgpa, created_at FROM certificates ORDER BY created_at DESC'
        )
        certs = cursor.fetchall()
        conn.close()

        return {
            'success': True,
            'certificates': [dict(cert) for cert in certs]
        }

    except Exception as e:
        return {'success': False, 'message': str(e)}