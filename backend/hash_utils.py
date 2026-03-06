import hashlib
import json
from datetime import datetime

def generate_certificate_hash(register_number, folio_no, semester, month_year_of_exam, cgpa):
    """
    Generate a unique SHA-256 hash for each certificate
    using key certificate details
    """
    data = {
        "register_number": register_number,
        "folio_no": folio_no,
        "semester": str(semester),
        "month_year_of_exam": month_year_of_exam,
        "cgpa": str(cgpa),
        "timestamp": datetime.now().strftime("%Y%m%d%H%M%S")
    }

    # Convert to a consistent string
    data_string = json.dumps(data, sort_keys=True)

    # Generate SHA-256 hash
    hash_value = hashlib.sha256(data_string.encode()).hexdigest()

    return hash_value


def verify_certificate_hash(stored_hash, register_number, folio_no):
    """
    Verify if a certificate exists in the database by its hash
    """
    from models import get_db_connection

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT c.*, s.name, s.branch, s.programme
        FROM certificates c
        JOIN students s ON c.register_number = s.register_number
        WHERE c.certificate_hash = ? AND c.folio_no = ?
    ''', (stored_hash, folio_no))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "valid": True,
            "message": "✅ Certificate is VALID and AUTHENTIC",
            "data": dict(result)
        }
    else:
        return {
            "valid": False,
            "message": "❌ Certificate is INVALID or TAMPERED",
            "data": None
        }