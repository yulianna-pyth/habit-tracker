from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('habits.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_dates(days=30):
    today = datetime.today()
    return [(today - timedelta(days=i)).strftime('%d-%m-%Y') for i in range(days)]

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            UNIQUE(habit_id, date)
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db()
    habits = conn.execute('SELECT * FROM habits').fetchall()
    completions = conn.execute('SELECT habit_id, date FROM completions').fetchall()
    conn.close()

    done = set()
    for c in completions:
        done.add((c['habit_id'], c['date']))

    dates = get_dates()
    return render_template('index.html', habits=habits, dates=dates, done=done)

@app.route('/add', methods=['POST'])
def add_habit():
    name = request.form['habit_name']
    conn = get_db()
    conn.execute('INSERT INTO habits (name) VALUES (?)', (name,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/toggle', methods=['POST'])
def toggle():
    habit_id = request.form['habit_id']
    date = request.form['date']
    conn = get_db()
    existing = conn.execute(
        'SELECT id FROM completions WHERE habit_id=? AND date=?',
        (habit_id, date)
    ).fetchone()
    if existing:
        conn.execute('DELETE FROM completions WHERE habit_id=? AND date=?', (habit_id, date))
    else:
        conn.execute('INSERT INTO completions (habit_id, date) VALUES (?, ?)', (habit_id, date))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/delete', methods=['POST'])
def delete_habit():
    habit_id = request.form['habit_id']
    conn = get_db()
    conn.execute('DELETE FROM completions WHERE habit_id=?', (habit_id,))
    conn.execute('DELETE FROM habits WHERE id=?', (habit_id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
