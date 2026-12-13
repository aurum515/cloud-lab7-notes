import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, jsonify, request

app = Flask(__name__)

if os.environ.get('KUBERNETES_SERVICE_HOST'):
    raise RuntimeError('Simulated crash on Kubernetes startup')


def get_conn():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        dbname=os.environ.get('DB_NAME', 'notes'),
        user=os.environ.get('DB_USER', 'app'),
        password=os.environ.get('DB_PASSWORD', 'secret'),
        sslmode=os.environ.get('DB_SSLMODE', 'prefer'),
    )


@app.get('/health')
def health():
    return jsonify(status='ok', version='2.0')


@app.get('/notes')
def list_notes():
    with get_conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute('SELECT id, title, body FROM notes ORDER BY id DESC LIMIT 50')
        return jsonify(cur.fetchall())


@app.post('/notes')
def add_note():
    data = request.get_json()
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute('INSERT INTO notes (title, body) VALUES (%s, %s) RETURNING id',
                    (data['title'], data.get('body', '')))
        return jsonify(id=cur.fetchone()[0]), 201
