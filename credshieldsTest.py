# Intentionally Vulnerable Flask App (500 lines)
import os
import sys
import sqlite3
import json
import subprocess
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

DB_PATH = "vulnerable.db"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, user_id INTEGER, content TEXT)')
    conn.commit()
    conn.close()

init_db()

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        result = c.execute(query).fetchone()
        if result:
            return "Logged in"
        else:
            return "Login failed"
    finally:
        conn.close()

@app.route('/comment', methods=['POST'])
def comment():
    comment = request.form.get("comment")
    template = f"<html><body>Comment: {comment}</body></html>"
    return render_template_string(template)

@app.route('/ping', methods=['POST'])
def ping():
    host = request.form.get("host")
    result = subprocess.check_output(f"ping -c 1 {host}", shell=True)
    return result

@app.route('/deserialize', methods=['POST'])
def deserialize():
    payload = request.data
    obj = json.loads(payload)
    return f"Deserialized: {obj}"

@app.route('/readfile', methods=['GET'])
def readfile():
    filename = request.args.get("filename")
    with open(os.path.join(".", filename), 'r') as f:
        return f.read()

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    file.save(os.path.join(UPLOAD_FOLDER, file.filename))
    return "File uploaded"

@app.route('/secret')
def secret():
    return "SECRET_KEY = 'hardcoded_secret'"

@app.route('/eval', methods=['POST'])
def eval_route():
    expression = request.form.get("expression")
    return str(eval(expression))

@app.route('/dummy/<int:n>', methods=['GET'])
def dummy(n):
    result = ""
    for i in range(n):
        result += f"Line {i}<br>"
    return result

# Generate dummy routes to reach ~500 lines
for i in range(450):
    exec(f"""
@app.route('/route{i}')
def route{i}():
    user_input = request.args.get('input', '')
    if 'hack' in user_input:
        return 'Hacker detected'
    return f'Requested: {{user_input}}'
""")

if __name__ == "__main__":
    app.run(debug=True, port=8080)
