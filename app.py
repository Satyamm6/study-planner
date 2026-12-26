from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///planner.db")


@app.route("/")
def index():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    subjects = db.execute(
        "SELECT * FROM subjects WHERE user_id = ? ORDER BY name",
        user_id,
    )
    tasks = db.execute(
        """
        SELECT tasks.id, tasks.title, tasks.deadline, tasks.done, subjects.name AS subject_name
        FROM tasks
        JOIN subjects ON tasks.subject_id = subjects.id
        WHERE subjects.user_id = ?
        ORDER BY tasks.done ASC, (tasks.deadline IS NULL), tasks.deadline ASC, tasks.id DESC
        """,
        user_id,
    )
    sessions = db.execute(
        """
        SELECT sessions.id, sessions.date, sessions.minutes, subjects.name AS subject_name
        FROM sessions
        JOIN subjects ON sessions.subject_id = subjects.id
        WHERE subjects.user_id = ?
        ORDER BY sessions.date DESC, sessions.id DESC
        """,
        user_id,
    )
    next_task = next((t for t in tasks if not t["done"] and t["deadline"]), None)
    if next_task is None:
        next_task = next((t for t in tasks if not t["done"]), None)

    return render_template(
        "index.html",
        subjects=subjects,
        tasks=tasks,
        sessions=sessions,
        next_task=next_task,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username or not password or not confirmation:
            return render_template("register.html", error="All fields are required."), 400
        if password != confirmation:
            return render_template("register.html", error="Passwords do not match."), 400

        try:
            db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                generate_password_hash(password),
            )
        except ValueError:
            return render_template("register.html", error="Username is already taken."), 400

        rows = db.execute("SELECT id FROM users WHERE username = ?", username)
        if not rows:
            return render_template("register.html", error="Could not create account."), 500

        session["user_id"] = rows[0]["id"]
        flash("Registered successfully!")
        return redirect("/")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("login.html", error="Enter username and password."), 400

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return render_template("login.html", error="Invalid username or password."), 400

        session["user_id"] = rows[0]["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/subjects", methods=["POST"])
def add_subject():
    if "user_id" not in session:
        return redirect("/login")
    name = request.form.get("name", "").strip()
    if not name:
        flash("Subject name is required.")
        return redirect("/")
    db.execute(
        "INSERT INTO subjects (user_id, name) VALUES (?, ?)",
        session["user_id"],
        name,
    )
    return redirect("/")


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    rows = db.execute(
        """
        SELECT tasks.id, tasks.done
        FROM tasks
        JOIN subjects ON tasks.subject_id = subjects.id
        WHERE tasks.id = ? AND subjects.user_id = ?
        """,
        task_id,
        session["user_id"],
    )
    if not rows:
        flash("Task not found.")
        return redirect("/")

    new_done = 0 if rows[0]["done"] else 1
    db.execute("UPDATE tasks SET done = ? WHERE id = ?", new_done, task_id)
    return redirect("/")


@app.route("/sessions", methods=["POST"])
def add_session():
    if "user_id" not in session:
        return redirect("/login")

    subject_id = request.form.get("subject_id", "").strip()
    date = request.form.get("date", "").strip()
    minutes_raw = request.form.get("minutes", "").strip()

    if not subject_id or not date or not minutes_raw:
        flash("Subject, date, and minutes are required.")
        return redirect("/")

    try:
        minutes = int(minutes_raw)
    except ValueError:
        flash("Minutes must be a whole number.")
        return redirect("/")

    if minutes <= 0:
        flash("Minutes must be greater than 0.")
        return redirect("/")

    rows = db.execute(
        "SELECT id FROM subjects WHERE id = ? AND user_id = ?",
        subject_id,
        session["user_id"],
    )
    if not rows:
        flash("Invalid subject.")
        return redirect("/")

    db.execute(
        "INSERT INTO sessions (subject_id, date, minutes) VALUES (?, ?, ?)",
        subject_id,
        date,
        minutes,
    )
    return redirect("/")


@app.route("/tasks", methods=["POST"])
def add_task():
    if "user_id" not in session:
        return redirect("/login")

    subject_id = (request.form.get("subject_id") or "").strip()
    title = request.form.get("title", "").strip()
    deadline = (request.form.get("deadline") or "").strip() or None

    # 1. If subject_id or title is empty: flash a message, redirect to "/"
    if not subject_id or not title:
        flash("Subject and task title are required.")
        return redirect("/")

    # 2. SELECT from subjects WHERE id = ? AND user_id = ?
    rows = db.execute(
        "SELECT id FROM subjects WHERE id = ? AND user_id = ?",
        subject_id,
        session["user_id"],
    )

    # 3. If nothing is found: flash a message, redirect to "/"
    if not rows:
        flash("Invalid subject.")
        return redirect("/")

    # 4. INSERT into tasks (subject_id, title, deadline), then redirect to "/"
    db.execute(
        "INSERT INTO tasks (subject_id, title, deadline) VALUES (?, ?, ?)",
        subject_id,
        title,
        deadline,
    )
    return redirect("/")
