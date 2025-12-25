import os
import sys
import sqlite3
import datetime
from flask import Flask, render_template, request, Response
import csv
import io

# ensure backend dir is on sys.path so local modules import reliably
HERE = os.path.dirname(__file__)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# import local modules
from probability_model import classify_severity, system_metrics_mm1, markov_model

# project paths
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, '..'))
TEMPLATES = os.path.join(PROJECT_ROOT, 'frontend', 'templates')
STATIC = os.path.join(PROJECT_ROOT, 'frontend', 'static')
DB_DIR = os.path.join(PROJECT_ROOT, 'data')
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, 'patients.db')

# DB helpers
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            symptom_score REAL,
            heart_rate REAL,
            arrival_time TEXT,
            predicted_priority TEXT,
            posterior_json TEXT
        )
    ''')
    conn.commit()
    conn.close()

ensure_db()

app = Flask(__name__, template_folder=TEMPLATES, static_folder=STATIC)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    name = request.form.get('name', 'Anonymous')
    try:
        age = int(request.form.get('age', 30))
    except Exception:
        age = 30
    try:
        symptom_score = float(request.form.get('symptom_score', 5.0))
    except Exception:
        symptom_score = 5.0
    try:
        heart_rate = float(request.form.get('heart_rate', 80))
    except Exception:
        heart_rate = 80.0
    arrival_time = request.form.get('arrival_time') or datetime.datetime.now().isoformat()

    posterior = classify_severity(age, symptom_score, vitals={'heart_rate': heart_rate})
    predicted = max(posterior, key=posterior.get) if posterior else 'Low'

    metrics = system_metrics_mm1(arrival_rate=2.0, service_rate=3.0)
    P = [[0.8,0.15,0.05],[0.1,0.8,0.1],[0.05,0.1,0.85]]
    states = ['Low','Moderate','Critical']
    markov = markov_model(P, steps=5, states=states)

    # store
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('INSERT INTO patients (name,age,symptom_score,heart_rate,arrival_time,predicted_priority,posterior_json) VALUES (?,?,?,?,?,?,?)',
              (name, age, symptom_score, heart_rate, arrival_time, predicted, str(posterior)))
    conn.commit()
    conn.close()

    return render_template('result.html', name=name, age=age, symptom_score=symptom_score, heart_rate=heart_rate, arrival_time=arrival_time, posterior=posterior, predicted=predicted, metrics=metrics, markov=markov)


@app.route('/patients')
def patients():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id,name,age,symptom_score,heart_rate,arrival_time,predicted_priority FROM patients ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    return render_template('patients.html', patients=rows)


@app.route('/export')
def export_patients():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id,name,age,symptom_score,heart_rate,arrival_time,predicted_priority,posterior_json FROM patients ORDER BY id')
    rows = cur.fetchall()
    conn.close()

    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['id','name','age','symptom_score','heart_rate','arrival_time','predicted_priority','posterior_json'])
    for r in rows:
        writer.writerow([r['id'], r['name'], r['age'], r['symptom_score'], r['heart_rate'], r['arrival_time'], r['predicted_priority'], r['posterior_json']])
    output = si.getvalue()
    return Response(output, mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=patients.csv'})
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
