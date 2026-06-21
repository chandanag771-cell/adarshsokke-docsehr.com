from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from model import predict
import matplotlib.pyplot as plt
import os

app = Flask(__name__)

# ---------------- DATABASE CONNECTION ----------------
def get_db():
    return sqlite3.connect("database.db")


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    try:
        if request.method == 'POST':
            user = request.form.get('username')
            pwd = request.form.get('password')

            if not user or not pwd:
                return "⚠️ Username or Password missing"

            conn = get_db()
            conn.execute("INSERT INTO users VALUES (?,?)", (user, pwd))
            conn.commit()
            conn.close()

            return redirect(url_for('login'))

        return render_template('register.html')

    except Exception as e:
        return f"Error in Register: {e}"


# ---------------- LOGIN ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    try:
        if request.method == 'POST':
            user = request.form.get('username')
            pwd = request.form.get('password')

            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
            result = cur.fetchone()
            conn.close()

            if result:
                return redirect(url_for('dashboard'))
            else:
                return "❌ Invalid Username or Password"

        return render_template('login.html')

    except Exception as e:
        return f"Error in Login: {e}"


# ---------------- DASHBOARD ----------------
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    try:
        result = None

        if request.method == 'POST':
            age = int(request.form.get('age'))
            heart_rate = int(request.form.get('heart_rate'))
            bp = int(request.form.get('bp'))
            oxygen = int(request.form.get('oxygen'))
            temp = float(request.form.get('temp'))

            data = [age, heart_rate, bp, oxygen, temp]

            pred = predict(data)
            status = ["Normal", "Warning", "Critical"][pred]

            conn = get_db()
            conn.execute("INSERT INTO patients VALUES (?,?,?,?,?,?)",
                         (age, heart_rate, bp, oxygen, temp, status))
            conn.commit()
            conn.close()

            result = status

        return render_template('dashboard.html', result=result)

    except Exception as e:
        return f"Error in Dashboard: {e}"


# ---------------- HISTORY ----------------
@app.route('/history')
def history():
    try:
        conn = get_db()
        data = conn.execute("SELECT * FROM patients").fetchall()
        conn.close()

        heart_rates = [row[1] for row in data]

        # Ensure static folder exists
        if not os.path.exists("static"):
            os.makedirs("static")

        if heart_rates:
            plt.figure()
            plt.plot(heart_rates)
            plt.title("Heart Rate Trend")
            plt.xlabel("Records")
            plt.ylabel("Heart Rate")
            plt.savefig("static/graph.png")
            plt.close()

        return render_template('history.html', data=data)

    except Exception as e:
        return f"Error in History: {e}"


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=False)