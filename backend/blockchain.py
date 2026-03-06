import hashlib
import json
import sqlite3
from datetime import datetime

DB_NAME = 'certificates.db'

# ─────────────────────────────────────────
# INITIALIZE BLOCKCHAIN TABLE
# ─────────────────────────────────────────
def init_blockchain():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blockchain (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            block_index   INTEGER NOT NULL,
            timestamp     TEXT NOT NULL,
            folio_no      TEXT NOT NULL,
            cert_hash     TEXT NOT NULL,
            previous_hash TEXT NOT NULL,
            block_hash    TEXT NOT NULL
        )
    ''')

    # Create genesis block if chain is empty
    cursor.execute('SELECT COUNT(*) FROM blockchain')
    count = cursor.fetchone()[0]

    if count == 0:
        genesis = create_genesis_block(cursor)
        print(f"✅ Genesis Block Created: {genesis['block_hash'][:20]}...")

    conn.commit()
    conn.close()


# ─────────────────────────────────────────
# COMPUTE BLOCK HASH
# ─────────────────────────────────────────
def compute_block_hash(index, timestamp, folio_no, cert_hash, previous_hash):
    block_string = (
        str(index) +
        str(timestamp) +
        str(folio_no) +
        str(cert_hash) +
        str(previous_hash)
    )
    return hashlib.sha256(block_string.encode()).hexdigest()


# ─────────────────────────────────────────
# CREATE GENESIS BLOCK
# ─────────────────────────────────────────
def create_genesis_block(cursor):
    index         = 0
    timestamp     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    folio_no      = 'GENESIS'
    cert_hash     = '0' * 64
    previous_hash = '0' * 64
    block_hash    = compute_block_hash(index, timestamp, folio_no, cert_hash, previous_hash)

    cursor.execute('''
        INSERT INTO blockchain (block_index, timestamp, folio_no, cert_hash, previous_hash, block_hash)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (index, timestamp, folio_no, cert_hash, previous_hash, block_hash))

    return {
        'block_index'   : index,
        'timestamp'     : timestamp,
        'folio_no'      : folio_no,
        'cert_hash'     : cert_hash,
        'previous_hash' : previous_hash,
        'block_hash'    : block_hash
    }


# ─────────────────────────────────────────
# ADD BLOCK (called when certificate is added)
# ─────────────────────────────────────────
def add_block(folio_no, cert_hash):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Get last block
        cursor.execute('SELECT * FROM blockchain ORDER BY block_index DESC LIMIT 1')
        last = cursor.fetchone()

        new_index     = last[1] + 1          # block_index
        previous_hash = last[6]              # block_hash of last block
        timestamp     = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        block_hash    = compute_block_hash(new_index, timestamp, folio_no, cert_hash, previous_hash)

        cursor.execute('''
            INSERT INTO blockchain (block_index, timestamp, folio_no, cert_hash, previous_hash, block_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (new_index, timestamp, folio_no, cert_hash, previous_hash, block_hash))

        conn.commit()
        conn.close()

        return {
            'success'     : True,
            'block_index' : new_index,
            'block_hash'  : block_hash
        }

    except Exception as e:
        return {'success': False, 'message': str(e)}


# ─────────────────────────────────────────
# VALIDATE ENTIRE CHAIN
# ─────────────────────────────────────────
def validate_chain():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM blockchain ORDER BY block_index ASC')
        chain = cursor.fetchall()
        conn.close()

        if len(chain) == 0:
            return {'valid': False, 'message': 'Chain is empty!'}

        for i in range(1, len(chain)):
            current  = chain[i]
            previous = chain[i - 1]

            curr_index     = current[1]
            curr_timestamp = current[2]
            curr_folio     = current[3]
            curr_cert_hash = current[4]
            curr_prev_hash = current[5]
            curr_blk_hash  = current[6]

            prev_blk_hash  = previous[6]

            # Recompute current block hash
            recomputed = compute_block_hash(
                curr_index,
                curr_timestamp,
                curr_folio,
                curr_cert_hash,
                curr_prev_hash
            )

            # Check 1: block hash integrity
            if curr_blk_hash != recomputed:
                return {
                    'valid'   : False,
                    'message' : f'Block {curr_index} hash is tampered!'
                }

            # Check 2: chain linking
            if curr_prev_hash != prev_blk_hash:
                return {
                    'valid'   : False,
                    'message' : f'Block {curr_index} is disconnected from chain!'
                }

        return {
            'valid'       : True,
            'message'     : 'Blockchain is valid and untampered!',
            'total_blocks': len(chain)
        }

    except Exception as e:
        return {'valid': False, 'message': str(e)}


# ─────────────────────────────────────────
# GET BLOCK BY FOLIO NO
# ─────────────────────────────────────────
def get_block_by_folio(folio_no):
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM blockchain WHERE folio_no = ?',
            (folio_no,)
        )
        block = cursor.fetchone()
        conn.close()

        if not block:
            return {'success': False, 'message': 'Block not found!'}

        return {'success': True, 'block': dict(block)}

    except Exception as e:
        return {'success': False, 'message': str(e)}