import os
import secrets
import sqlite3
from contextlib import closing
from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.config["DATABASE"] = os.getenv("DATABASE", "tasks.db")
app.config["USERNAME"] = os.getenv("APP_USERNAME", "admin")
app.config["PASSWORD"] = os.getenv("APP_PASSWORD")
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)

PAGE = """
<h1>Team Task Manager</h1>
<a href="/dashboard">Dashboard</a> | <a href="/logout">Logout</a>
<form method="post" action="/add">
  <input name="title" placeholder="New task" required>
  <button>Add</button>
</form>
<form method="post" action="/clear"><button>Clear completed</button></form>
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

LOGIN = """
<h1>Login</h1>
<form method="post">
  <input name="username" placeholder="Username" required>
  <input name="password" type="password" placeholder="Password" required>
  <button>Login</button>
</form>
<p>{{ error }}</p>
"""

def query(sql, args=()):
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS tasks "
                   "(id INTEGER PRIMARY KEY, title TEXT, done INTEGER DEFAULT 0)")
        return db.execute(sql, args).fetchall()

@app.before_request
def require_login():
    if request.endpoint != "login" and not session.get("user"):
        return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        password = app.config["PASSWORD"]
        if (request.form["username"] == app.config["USERNAME"]
                and password and request.form["password"] == password):
            session["user"] = request.form["username"]
            return redirect("/")
        error = "Wrong username or password"
    return render_template_string(LOGIN, error=error)

@app.get("/logout")
def logout():
    session.clear()
    return redirect("/login")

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
@app.post("/clear")
def clear():
    query("DELETE FROM tasks WHERE done = 1")
    return redirect("/")