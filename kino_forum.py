from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('forum.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS threads 
                      (id INTEGER PRIMARY KEY, title TEXT, content TEXT, date TEXT)''')
        db.execute('''CREATE TABLE IF NOT EXISTS posts 
                      (id INTEGER PRIMARY KEY, thread_id INTEGER, content TEXT, date TEXT)''')

@app.route('/')
def index():
    with get_db() as db:
        threads = db.execute('SELECT * FROM threads ORDER BY id DESC').fetchall()
    return render_template_string('''
<html>
<head>
<title>Kino Night Forum</title>
<style>
body { background-color: #000; color: #fff; font-family: Arial; }
h1 { color: #ff0000; }
a { color: #00ff00; }
</style>
</head>
<body>
<h1>Kino Night Movie Club Forum</h1>
<a href="/new_thread">Create New Thread</a>
<h2>Threads:</h2>
{% for thread in threads %}
<div>
<a href="/thread/{{ thread['id'] }}">{{ thread['title'] }}</a> - {{ thread['date'] }}
</div>
{% endfor %}
</body>
</html>
    ''', threads=threads)

@app.route('/new_thread', methods=['GET', 'POST'])
def new_thread():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with get_db() as db:
            db.execute('INSERT INTO threads (title, content, date) VALUES (?, ?, ?)', (title, content, date))
            db.commit()
        return redirect(url_for('index'))
    return render_template_string('''
<form method="post">
Title: <input name="title"><br>
Content: <textarea name="content"></textarea><br>
<input type="submit">
</form>
    ''')

@app.route('/thread/<int:thread_id>')
def view_thread(thread_id):
    with get_db() as db:
        thread = db.execute('SELECT * FROM threads WHERE id = ?', (thread_id,)).fetchone()
        posts = db.execute('SELECT * FROM posts WHERE thread_id = ? ORDER BY id', (thread_id,)).fetchall()
    return render_template_string('''
<h1>{{ thread['title'] }}</h1>
<p>{{ thread['content'] }} - {{ thread['date'] }}</p>
<h2>Replies:</h2>
{% for post in posts %}
<p>{{ post['content'] }} - {{ post['date'] }}</p>
{% endfor %}
<a href="/reply/{{ thread['id'] }}">Reply</a>
    ''', thread=thread, posts=posts)

@app.route('/reply/<int:thread_id>', methods=['GET', 'POST'])
def reply(thread_id):
    if request.method == 'POST':
        content = request.form['content']
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with get_db() as db:
            db.execute('INSERT INTO posts (thread_id, content, date) VALUES (?, ?, ?)', (thread_id, content, date))
            db.commit()
        return redirect(url_for('view_thread', thread_id=thread_id))
    return render_template_string('''
<form method="post">
Content: <textarea name="content"></textarea><br>
<input type="submit">
</
