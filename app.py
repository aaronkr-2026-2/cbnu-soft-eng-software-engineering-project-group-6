
import os
from datetime import date, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId

from database import habits_collection, users_collection

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise ValueError("SECRET_KEY is missing from the .env file")


def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)
    return wrapper


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if len(username) < 3:
            flash("Username must be at least 3 characters.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.")
            return redirect(url_for("register"))

        if users_collection.find_one({"username": username}):
            flash("Username already exists.")
            return redirect(url_for("register"))

        users_collection.insert_one({
            "username": username,
            "password": generate_password_hash(password)
        })

        flash("Account created. Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = users_collection.find_one({"username": username})

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = str(user["_id"])
            session["username"] = user["username"]
            return redirect(url_for("home"))

        flash("Invalid username or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def load_habits():
    habits = list(habits_collection.find({
        "user_id": session["user_id"]
    }))

    for habit in habits:
        habit["id"] = str(habit.pop("_id"))
        habit.setdefault("completed_dates", [])

    return habits


@app.route("/")
@login_required
def home():
    habits = load_habits()
    today = date.today().isoformat()

    total = len(habits)
    completed = sum(
        1 for habit in habits
        if today in habit["completed_dates"]
    )

    remaining = total - completed
    progress = round(completed / total * 100) if total else 0

    return render_template(
        "index.html",
        habits=habits,
        today=today,
        total=total,
        completed=completed,
        remaining=remaining,
        progress=progress
    )


@app.route("/add", methods=["POST"])
@login_required
def add_habit():
    habit_name = request.form.get("name", "").strip()

    if habit_name:
        habits_collection.insert_one({
            "name": habit_name,
            "completed_dates": [],
            "user_id": session["user_id"]
        })

    return redirect(url_for("home"))


@app.route("/complete/<habit_id>", methods=["POST"])
@login_required
def complete_habit(habit_id):
    if not ObjectId.is_valid(habit_id):
        return redirect(url_for("home"))

    today = date.today().isoformat()
    habit_object_id = ObjectId(habit_id)

    habit = habits_collection.find_one({
        "_id": habit_object_id,
        "user_id": session["user_id"]
    })

    if habit:
        if today in habit.get("completed_dates", []):
            habits_collection.update_one(
                {"_id": habit_object_id, "user_id": session["user_id"]},
                {"$pull": {"completed_dates": today}}
            )
        else:
            habits_collection.update_one(
                {"_id": habit_object_id, "user_id": session["user_id"]},
                {"$addToSet": {"completed_dates": today}}
            )

    return redirect(url_for("home"))


@app.route("/delete/<habit_id>", methods=["POST"])
@login_required
def delete_habit(habit_id):
    if not ObjectId.is_valid(habit_id):
        return redirect(url_for("home"))

    habits_collection.delete_one({
        "_id": ObjectId(habit_id),
        "user_id": session["user_id"]
    })

    return redirect(url_for("home"))


@app.route("/progress")
@login_required
def yearly_progress():
    habits = load_habits()
    today = date.today()
    year = today.year

    daily_counts = {}
    monthly_counts = {month: 0 for month in range(1, 13)}
    completed_dates = set()
    total_completions = 0

    for habit in habits:
        for date_string in habit.get("completed_dates", []):
            try:
                completed_date = date.fromisoformat(date_string)
            except (ValueError, TypeError):
                continue

            if completed_date.year != year or completed_date > today:
                continue

            daily_counts[date_string] = (
                daily_counts.get(date_string, 0) + 1
            )
            monthly_counts[completed_date.month] += 1
            completed_dates.add(completed_date)
            total_completions += 1

    # Calculate the best streak
    best_streak = 0
    current_streak = 0
    previous_day = None

    for completed_day in sorted(completed_dates):
        if previous_day and completed_day == previous_day + timedelta(days=1):
            current_streak += 1
        else:
            current_streak = 1

        best_streak = max(best_streak, current_streak)
        previous_day = completed_day

    # Calculate completion rate
    days_elapsed = (today - date(year, 1, 1)).days + 1
    possible_completions = len(habits) * days_elapsed

    completion_rate = (
        round(total_completions / possible_completions * 100)
        if possible_completions else 0
    )

    # Generate all calendar days of the year
    calendar_days = []
    current_day = date(year, 1, 1)
    last_day = date(year, 12, 31)

    while current_day <= last_day:
        date_string = current_day.isoformat()

        calendar_days.append({
            "date": date_string,
            "day": current_day.day,
            "month": current_day.month,
            "count": daily_counts.get(date_string, 0),
            "future": current_day > today
        })

        current_day += timedelta(days=1)

    monthly_stats = [
        {
            "month": date(year, month, 1).strftime("%B"),
            "count": monthly_counts[month]
        }
        for month in range(1, 13)
    ]

    return render_template(
        "progress.html",
        year=year,
        calendar_days=calendar_days,
        monthly_stats=monthly_stats,
        total_completions=total_completions,
        best_streak=best_streak,
        completion_rate=completion_rate
    )

if __name__ == "__main__":
    app.run(debug=True)
