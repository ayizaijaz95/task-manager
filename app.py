import os
import sqlite3
from contextlib import closing
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
app.config["DATABASE"] = os.getenv("DATABASE", "tasks.db")

PAGE = """
<h1>Task Manager</h1>
<a href="/dashboard">Dashboard</a>
<form method="post" action="/add">
  <input name="title" placeholder="New task" required>
  <button>Add</button>
</form>
{% for id, title, done in tasks %}
  <form method="post" action="/edit/{{ id }}">
    <input name="title" value="{{ title }}" required>
    {{ "✅" if done else "" }}
    <button>Save</button>
    <button formaction="/toggle/{{ id }}">Done/Undo</button>
    <button formaction="/delete/{{ id }}">Delete</button>
  </form>
{% endfor %}
"""

def query(sql, args=()):
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS tasks "
                   "(id INTEGER PRIMARY KEY, title TEXT, done INTEGER DEFAULT 0)")
        return db.execute(sql, args).fetchall()

@app.get("/")
def home():
    return render_template_string(PAGE, tasks=query("SELECT * FROM tasks"))

@app.post("/add")
def add():
    query("INSERT INTO tasks (title) VALUES (?)", (request.form["title"],))
    return redirect("/")

@app.post("/edit/<int:id>")
def edit(id):
    query("UPDATE tasks SET title = ? WHERE id = ?", (request.form["title"], id))
    return redirect("/")

@app.post("/toggle/<int:id>")
def toggle(id):
    query("UPDATE tasks SET done = 1 - done WHERE id = ?", (id,))
    return redirect("/")

@app.post("/delete/<int:id>")
def delete(id):
    query("DELETE FROM tasks WHERE id = ?", (id,))
    return redirect("/")

@app.get("/dashboard")
def dashboard():
    total, done = query("SELECT COUNT(*), COALESCE(SUM(done), 0) FROM tasks")[0]
    return render_template_string(
        "<h1>Dashboard</h1><p>Total: {{ total }}</p><p>Done: {{ done }}</p>"
        "<p>Pending: {{ total - done }}</p><a href='/'>Back to tasks</a>",
        total=total, done=done)