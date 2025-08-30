from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'
DATABASE = 'todos.db'

# Ensure database exists and has correct schema
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    # Create table if not exists
    c.execute('''CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT NOT NULL,
        due_date TEXT,
        priority TEXT,
        completed INTEGER DEFAULT 0,
        recurring TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    # Check for missing columns and add them if needed
    c.execute("PRAGMA table_info(todos)")
    columns = [row[1] for row in c.fetchall()]
    required_columns = {
        'due_date': "ALTER TABLE todos ADD COLUMN due_date TEXT",
        'priority': "ALTER TABLE todos ADD COLUMN priority TEXT",
        'completed': "ALTER TABLE todos ADD COLUMN completed INTEGER DEFAULT 0",
        'recurring': "ALTER TABLE todos ADD COLUMN recurring TEXT DEFAULT ''",
        'created_at': "ALTER TABLE todos ADD COLUMN created_at TEXT DEFAULT CURRENT_TIMESTAMP"
    }
    for col, stmt in required_columns.items():
        if col not in columns:
            try:
                c.execute(stmt)
            except sqlite3.OperationalError:
                pass
    conn.commit()
    conn.close()

init_db()

# Helper functions
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def query_todos(search=None, filter_by=None, sort_by=None):
    conn = get_db_connection()
    query = 'SELECT * FROM todos'
    params = []
    conditions = []
    if search:
        conditions.append('task LIKE ?')
        params.append(f'%{search}%')
    if filter_by == 'completed':
        conditions.append('completed = 1')
    elif filter_by == 'pending':
        conditions.append('completed = 0')
    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    if sort_by == 'due_date':
        query += ' ORDER BY due_date ASC'
    elif sort_by == 'priority':
        query += " ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END ASC"
    else:
        query += ' ORDER BY created_at DESC'
    todos = conn.execute(query, params).fetchall()
    conn.close()
    return todos

@app.route('/')
def index():
    search = request.args.get('search')
    filter_by = request.args.get('filter')
    sort_by = request.args.get('sort')
    todos = query_todos(search, filter_by, sort_by)
    return render_template('index.html', todos=todos, search=search, filter_by=filter_by, sort_by=sort_by)

@app.route('/add', methods=['POST'])
def add_todo():
    task = request.form['task']
    due_date = request.form.get('due_date')
    priority = request.form.get('priority')
    recurring = request.form.get('recurring', '')
    conn = get_db_connection()
    conn.execute('INSERT INTO todos (task, due_date, priority, recurring) VALUES (?, ?, ?, ?)',
                 (task, due_date, priority, recurring))
    conn.commit()
    conn.close()
    flash('Todo added!')
    return redirect(url_for('index'))

@app.route('/complete/<int:todo_id>')
def complete_todo(todo_id):
    conn = get_db_connection()
    conn.execute('UPDATE todos SET completed = 1 WHERE id = ?', (todo_id,))
    conn.commit()
    conn.close()
    flash('Todo marked as completed!')
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>')
def delete_todo(todo_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    conn.commit()
    conn.close()
    flash('Todo deleted!')
    return redirect(url_for('index'))

@app.route('/edit/<int:todo_id>', methods=['GET', 'POST'])
def edit_todo(todo_id):
    conn = get_db_connection()
    todo = conn.execute('SELECT * FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if request.method == 'POST':
        task = request.form['task']
        due_date = request.form.get('due_date')
        priority = request.form.get('priority')
        recurring = request.form.get('recurring', '')
        conn.execute('UPDATE todos SET task = ?, due_date = ?, priority = ?, recurring = ? WHERE id = ?',
                     (task, due_date, priority, recurring, todo_id))
        conn.commit()
        conn.close()
        flash('Todo updated!')
        return redirect(url_for('index'))
    conn.close()
    return render_template('edit.html', todo=todo)

@app.route('/export')
def export_todos():
    import csv
    conn = get_db_connection()
    todos = conn.execute('SELECT * FROM todos').fetchall()
    conn.close()
    filename = f'todos_export_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['id', 'task', 'due_date', 'priority', 'completed', 'recurring', 'created_at'])
        for todo in todos:
            writer.writerow([todo['id'], todo['task'], todo['due_date'], todo['priority'], todo['completed'], todo['recurring'], todo['created_at']])
    flash(f'Todos exported to {filename}')
    return redirect(url_for('index'))

@app.route('/import', methods=['POST'])
def import_todos():
    import csv
    file = request.files['file']
    if not file:
        flash('No file selected!')
        return redirect(url_for('index'))
    conn = get_db_connection()
    reader = csv.DictReader(file.stream.read().decode('utf-8').splitlines())
    for row in reader:
        conn.execute('INSERT INTO todos (task, due_date, priority, completed, recurring, created_at) VALUES (?, ?, ?, ?, ?, ?)',
                     (row['task'], row['due_date'], row['priority'], row['completed'], row['recurring'], row['created_at']))
    conn.commit()
    conn.close()
    flash('Todos imported!')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
