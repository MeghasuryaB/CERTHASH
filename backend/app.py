from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)
from database import init_db, add_certificate, get_certificate, verify_certificate, get_all_certificates
from blockchain import add_block, validate_chain, get_block_by_folio
from datetime import timedelta

app = Flask(__name__)
CORS(app)

# ── JWT CONFIG ──────────────────────────────
app.config['JWT_SECRET_KEY'] = 'your-super-secret-key-change-this'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=2)
jwt = JWTManager(app)

# ── ADMIN CREDENTIALS ──────────────────────
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin@1234'

init_db()

# ─────────────────────────────────────────
# ADMIN LOGIN
# ─────────────────────────────────────────
@app.route('/login', methods=['POST'])
def login():
    data     = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        access_token = create_access_token(identity=username)
        return jsonify({'success': True, 'token': access_token})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials!'}), 401


# ─────────────────────────────────────────
# ADMIN LOGOUT
# ─────────────────────────────────────────
@app.route('/logout', methods=['POST'])
def logout():
    return jsonify({'success': True, 'message': 'Logged out successfully!'})


# ─────────────────────────────────────────
# ADD CERTIFICATE — protected
# ─────────────────────────────────────────
@app.route('/add', methods=['POST'])
@jwt_required()
def add():
    data   = request.get_json()
    result = add_certificate(data)

    # Add block to blockchain if certificate added successfully
    if result.get('success'):
        block_result = add_block(result['folio_no'], result['certificate_hash'])
        result['block_index'] = block_result.get('block_index')
        result['block_hash']  = block_result.get('block_hash')

    return jsonify(result)


# ─────────────────────────────────────────
# VERIFY CERTIFICATE — public
# ─────────────────────────────────────────
@app.route('/verify', methods=['POST'])
def verify():
    data      = request.get_json()
    folio_no  = data.get('folio_no')
    cert_hash = data.get('cert_hash')
    result    = verify_certificate(folio_no, cert_hash)
    return jsonify(result)


# ─────────────────────────────────────────
# GET CERTIFICATE — protected
# ─────────────────────────────────────────
@app.route('/certificate/<folio_no>', methods=['GET'])
@jwt_required()
def get_cert(folio_no):
    result = get_certificate(folio_no)
    return jsonify(result)


# ─────────────────────────────────────────
# GET ALL CERTIFICATES — protected
# ─────────────────────────────────────────
@app.route('/certificates', methods=['GET'])
@jwt_required()
def get_all():
    result = get_all_certificates()
    return jsonify(result)


# ─────────────────────────────────────────
# VALIDATE ENTIRE BLOCKCHAIN — public
# ─────────────────────────────────────────
@app.route('/chain/validate', methods=['GET'])
def chain_validate():
    result = validate_chain()
    return jsonify(result)


# ─────────────────────────────────────────
# GET BLOCK BY FOLIO NO — public
# ─────────────────────────────────────────
@app.route('/chain/block/<folio_no>', methods=['GET'])
def get_block(folio_no):
    result = get_block_by_folio(folio_no)
    return jsonify(result)


# ─────────────────────────────────────────
# GET FULL CHAIN — public
# ─────────────────────────────────────────
@app.route('/chain', methods=['GET'])
def get_chain():
    try:
        import sqlite3
        conn = sqlite3.connect('certificates.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM blockchain ORDER BY block_index ASC')
        chain = cursor.fetchall()
        conn.close()
        return jsonify({
            'success'     : True,
            'total_blocks': len(chain),
            'chain'       : [dict(block) for block in chain]
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


if __name__ == '__main__':
    app.run(debug=True)