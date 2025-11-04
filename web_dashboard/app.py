from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import base64
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database setup
conn = sqlite3.connect('database.db', check_same_thread=False)
conn.execute('CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)')
conn.execute('CREATE TABLE IF NOT EXISTS alerts (image TEXT, latitude REAL, longitude REAL)')
# Add a default user if one doesn't exist
c = conn.cursor()
c.execute("SELECT * FROM users WHERE username = 'admin'")
if not c.fetchone():
    c.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin')")
    conn.commit()
conn.close()

@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        data = c.fetchone()
        if data:
            session['username'] = username
            return redirect(url_for('dashboard'))
        return 'Invalid username or password'
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return render_template('dashboard.html')
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/alert', methods=['POST'])
def alert():
    if request.method == 'POST':
        image = request.files['image']
        latitude = request.form['latitude']
        longitude = request.form['longitude']

        # Save the image to the database
        image_string = base64.b64encode(image.read()).decode('utf-8')
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO alerts (image, latitude, longitude) VALUES (?, ?, ?)", (image_string, latitude, longitude))
        conn.commit()
        conn.close()

        return 'Alert received'
    return 'Invalid request'

@app.route('/get_alerts')
def get_alerts():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM alerts")
    data = c.fetchall()
    conn.close()
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True)
