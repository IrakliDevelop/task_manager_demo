from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import login_required

app = Flask(__name__)

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///taskmanager.db")

CATEGORIES = {
    "general": "secondary",
    "work:": "primary",
    "personal": "info",
    "urgent": "danger",
    "shopping": "success"
}

@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/")
@login_required
def index():
    user_id = session["user_id"]
    tasks = db.execute("SELECT * FROM tasks WHERE user_id =  ? ", user_id)
    return render_template("index.html", tasks=tasks, categories=CATEGORIES)
    
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        
        if not username:
            flash("Username is required.", "danger")
            return render_template("register.html")
        if not password:
            flash("Password is required.", "danger")
            return render_template("register.html")
        
        if password != confirmation:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")
        
        rows = db.execute("SELECT * FROM users WHERE username = ? ", username)
        if len(rows) > 0:
            flash("Username already taken.", "danger")
            return render_template("register.html")
        
        hash = generate_password_hash(password)
        db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", username, hash)
        
        row = db.execute("SELECT * FROM users WHERE username = ? ", username)
        session["user_id"] = row[0]["id"]
        session["username"] = username
        
        flash("Registered successfully!", "success")
        return redirect("/")
    else:
        return render_template("register.html")
    
@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if not username:
            flash("Username is required.", "danger")
            return render_template("login.html")
        if not password:
            flash("Password is required.", "danger")
            return render_template("login.html")
        
        rows = db.execute("SELECT * FROM users WHERE username = ? ", username)
        
        if len(rows) != 1:
            flash("Invalid username.", "danger")
            return render_template("login.html")
        
        password_hash = rows[0]["hash"]
        if not check_password_hash(password_hash, password):
            flash("Invalid password.", "danger")
            return render_template("login.html")
        
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        
        flash("Logged in successfully!", "success")
        return redirect("/")
    else:
        return render_template("login.html")
    
    
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect("/login")

@app.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        category = request.form.get("category")
        due_date = request.form.get("due_date")
        
        if not title:
            flash("Title is required.", "danger")
            return render_template("add.html", categories=CATEGORIES)
        
        if category not in CATEGORIES:
            category = "general"
            
        user_id = session["user_id"]
        db.execute(
            "INSERT INTO tasks (user_id, title, description, category, due_date) VALUES(?, ?, ?, ?, ?)",
            user_id, title, description, category, due_date
        )
        
        flash("Task added successfully!", "success")
        return redirect("/")
    else:
        return render_template("add.html", categories=CATEGORIES)

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit(task_id):
    user_id = session["user_id"]
    task = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", task_id, user_id)
    
    if len(task) != 1:
        flash("Task not found.", "danger")
        return redirect("/")
    
    task = task[0]
    
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        category =request.form.get("category")
        due_date = request.form.get("due_date")
        
        if not title:
            flash("Title is required.", "danger")
            return render_template("edit.html", task=task, categories=CATEGORIES)
        
        if category not in CATEGORIES:
            category = "general"
            
        db.execute(
            "UPDATE tasks SET title = ?, description = ?, category = ?, due_date = ? WHERE id = ? AND user_id = ?",
            title, description, category, due_date, task_id, user_id
        )
        
        flash("Task updated successfully!", "success")
        return redirect("/")
    else:
        return render_template("edit.html", task=task, categories=CATEGORIES)
    
@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
def delete(task_id):
    user_id = session["user_id"]
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ? ", task_id, user_id)
    flash("Task deleted", "info")
    return redirect("/")

@app.route("/toggle/<int:task_id>", methods=["POST"])
@login_required
def toggle(task_id):
    user_id = session["user_id"]
    task = db.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ? ", task_id, user_id)
    
    if len(task) != 1:
        flash("Task not found.", "danger")
        return { "error": "Task not found." }, 404
    
    task = task[0]
    new_status = "completed" if task["status"] == "pending" else "pending"
    
    db.execute(
        "UPDATE tasks SET status = ? WHERE id = ? AND user_id = ? ",
        new_status, task_id, user_id
    )
    
    flash("Task status updated!", "success")
    return { "status": new_status }