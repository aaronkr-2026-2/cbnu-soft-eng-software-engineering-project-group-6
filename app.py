
import os
import calendar
import requests
import secrets

from urllib.parse import urlencode
from datetime import date, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId

from database import habits_collection, users_collection

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise ValueError("SECRET_KEY is missing from the .env file")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv(
        "SESSION_COOKIE_SECURE", "false"
    ).lower() == "true"
)

csrf = CSRFProtect(app)
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"

GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"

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

        if user and user.get("password") and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = str(user["_id"])
            session["username"] = user["username"]
            return redirect(url_for("home"))

        flash("Invalid username or password.")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/google/login")
def google_login():
    client_id = os.getenv("GOOGLE_CLIENT_ID")

    if not client_id:
        flash("Google Client ID is missing.")
        return redirect(url_for("login"))

    state = secrets.token_urlsafe(32)
    session["google_oauth_state"] = state

    redirect_uri = url_for(
        "google_callback",
        _external=True
    )

    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account"
    }

    google_url = f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

    return redirect(google_url)


@app.route("/google/callback")
def google_callback():
    returned_state = request.args.get("state", "")
    saved_state = session.pop("google_oauth_state", "")

    if not saved_state or not secrets.compare_digest(
        returned_state, saved_state
    ):
        flash("Google login session is invalid. Please try again.")
        return redirect(url_for("login"))

    if request.args.get("error"):
        flash("Google login was cancelled or denied.")
        return redirect(url_for("login"))

    code = request.args.get("code")

    if not code:
        flash("Google authorization code is missing.")
        return redirect(url_for("login"))

    client_id = os.getenv("GOOGLE_CLIENT_ID")
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET")

    if not client_id or not client_secret:
        flash("Google OAuth configuration is missing.")
        return redirect(url_for("login"))

    redirect_uri = url_for(
        "google_callback",
        _external=True
    )

    try:
        # Exchange authorization code for access token
        token_response = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code"
            },
            timeout=15
        )

        token_response.raise_for_status()
        token_data = token_response.json()

        access_token = token_data.get("access_token")

        if not access_token:
            flash("Could not obtain Google access token.")
            return redirect(url_for("login"))

        # Get Google user information
        user_response = requests.get(
            GOOGLE_USERINFO_URL,
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=15
        )

        user_response.raise_for_status()
        user_info = user_response.json()

        google_id = user_info.get("sub")
        email = user_info.get("email", "").lower().strip()
        email_verified = user_info.get("email_verified") is True

        if not google_id or not email or not email_verified:
            flash("A verified Google email is required.")
            return redirect(url_for("login"))

        # Find existing Google account
        user = users_collection.find_one({
            "google_id": google_id
        })

        # Link an existing account with the verified email
        if not user:
            user = users_collection.find_one({
                "email": email
            })

        if not user:
            username = email.split("@")[0]

            if users_collection.find_one({"username": username}):
                username = f"{username}_{google_id[-6:]}"

            result = users_collection.insert_one({
                "username": username,
                "email": email,
                "google_id": google_id
            })

            user = users_collection.find_one({
                "_id": result.inserted_id
            })

        elif not user.get("google_id"):
            users_collection.update_one(
                {"_id": user["_id"]},
                {"$set": {"google_id": google_id}}
            )

        session.clear()
        session["user_id"] = str(user["_id"])
        session["username"] = user["username"]

        return redirect(url_for("home"))

    except requests.RequestException:
        app.logger.exception("Google OAuth request failed")
        flash("Could not connect to Google. Please try again.")
        return redirect(url_for("login"))

    except (ValueError, KeyError):
        app.logger.exception("Google OAuth response was invalid")
        flash("Google returned an invalid response.")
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
    reminder_time = request.form.get("reminder_time", "").strip()

    if habit_name:
        habits_collection.insert_one({
            "name": habit_name,
            "reminder_time": reminder_time or None,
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
    today = date.today()

    try:
        year = int(request.args.get("year", today.year))
    except (ValueError, TypeError):
        year = today.year

    try:
        month = int(request.args.get("month", today.month))
    except (ValueError, TypeError):
        month = today.month

    if year < 1 or year > today.year:
        year = today.year

    if month < 1 or month > 12:
        month = today.month

    habits = load_habits()

    daily_counts = {}
    all_daily_counts = {}
    daily_habits = {}
    monthly_counts = {m: 0 for m in range(1, 13)}
    completed_dates = set()
    total_completions = 0

    # Collect completion data
    for habit in habits:
        for date_string in set(habit.get("completed_dates", [])):
            try:
                completed_date = date.fromisoformat(date_string)
            except (ValueError, TypeError):
                continue

            if completed_date > today:
                continue

            all_daily_counts[date_string] = (
                all_daily_counts.get(date_string, 0) + 1
            )

            if completed_date.year != year:
                continue

            daily_counts[date_string] = (
                daily_counts.get(date_string, 0) + 1
            )

            daily_habits.setdefault(date_string, []).append(
                habit["name"]
            )

            monthly_counts[completed_date.month] += 1
            completed_dates.add(completed_date)
            total_completions += 1

    # Best streak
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

    # Completion rate
    if year == today.year:
        days_elapsed = (today - date(year, 1, 1)).days + 1
    else:
        days_elapsed = 365 + (1 if calendar.isleap(year) else 0)

    possible_completions = len(habits) * days_elapsed

    completion_rate = (
        round(total_completions / possible_completions * 100)
        if possible_completions else 0
    )

    # Yearly calendar
    calendar_days = []
    current_day = date(year, 1, 1)
    last_day = date(year, 12, 31)

    while current_day <= last_day:
        date_string = current_day.isoformat()
        count = daily_counts.get(date_string, 0)

        level = (
            min(4, (count * 4 + len(habits) - 1) // len(habits))
            if habits else 0
        )

        calendar_days.append({
            "date": date_string,
            "day": current_day.day,
            "month": current_day.month,
            "count": count,
            "level": level,
            "future": current_day > today
        })

        current_day += timedelta(days=1)

    # Monthly calendar
    first_weekday, days_in_month = calendar.monthrange(year, month)
    month_cells = [None] * first_weekday

    for day_number in range(1, days_in_month + 1):
        current_date = date(year, month, day_number)
        date_string = current_date.isoformat()
        count = daily_counts.get(date_string, 0)

        level = (
            min(4, (count * 4 + len(habits) - 1) // len(habits))
            if habits else 0
        )

        month_cells.append({
            "day": day_number,
            "date": date_string,
            "count": count,
            "level": level,
            "future": current_date > today
        })

    # Selected day
    selected_date = None
    selected_string = request.args.get("selected")

    if selected_string:
        try:
            parsed_date = date.fromisoformat(selected_string)

            if (
                parsed_date.year == year
                and parsed_date.month == month
                and parsed_date <= today
            ):
                selected_date = selected_string
        except (ValueError, TypeError):
            pass

    selected_habits = (
        daily_habits.get(selected_date, [])
        if selected_date else []
    )

    # Weekly statistics
    weekly_stats = []

    for offset in range(6, -1, -1):
        current_date = today - timedelta(days=offset)
        date_string = current_date.isoformat()

        weekly_stats.append({
            "day": current_date.strftime("%a"),
            "date": date_string,
            "count": all_daily_counts.get(date_string, 0)
        })

    max_weekly_count = max(
        (item["count"] for item in weekly_stats),
        default=0
    )

    for item in weekly_stats:
        item["height"] = (
            round(item["count"] / max_weekly_count * 100)
            if max_weekly_count else 0
        )

    # Weekly statistics (last 7 days)
    weekly_stats = []

    for i in range(6, -1, -1):
        chart_day = today - timedelta(days=i)
        date_string = chart_day.isoformat()

        weekly_stats.append({
            "label": chart_day.strftime("%a"),
            "date": date_string,
            "count": daily_counts.get(date_string, 0)
        })

    # Monthly statistics (last 30 days)
    monthly_chart_stats = []

    for i in range(29, -1, -1):
        chart_day = today - timedelta(days=i)
        date_string = chart_day.isoformat()

        monthly_chart_stats.append({
            "label": chart_day.strftime("%d %b"),
            "date": date_string,
            "count": daily_counts.get(date_string, 0)
        })
        # Calculate bar heights
    weekly_max = max((item["count"] for item in weekly_stats), default=0)
    monthly_max = max((item["count"] for item in monthly_chart_stats), default=0)

    for item in weekly_stats:
        item["height"] = (
            round(item["count"] / weekly_max * 100)
            if weekly_max else 0
        )

    for item in monthly_chart_stats:
        item["height"] = (
            round(item["count"] / monthly_max * 100)
            if monthly_max else 0
        )
    # Monthly statistics
    monthly_stats = [
        {
            "month": calendar.month_name[m],
            "count": monthly_counts[m]
        }
        for m in range(1, 13)
    ]

    max_monthly_count = max(
        (item["count"] for item in monthly_stats),
        default=0
    )

    for item in monthly_stats:
        item["height"] = (
            round(item["count"] / max_monthly_count * 100)
            if max_monthly_count else 0
        )

    # Previous and next month
    month_start = date(year, month, 1)
    previous_month = month_start - timedelta(days=1)
    next_month = date(year, month, days_in_month) + timedelta(days=1)

    return render_template(
        "progress.html",
        year=year,
        calendar_days=calendar_days,
        monthly_stats=monthly_stats,
        weekly_stats=weekly_stats,
        monthly_chart_stats=monthly_chart_stats,
        total_completions=total_completions,
        best_streak=best_streak,
        completion_rate=completion_rate,
        month=month,
        month_name=calendar.month_name[month],
        month_cells=month_cells,
        previous_month=previous_month,
        next_month=next_month,
        can_go_next=next_month <= today.replace(day=1),
        selected_date=selected_date,
        selected_habits=selected_habits
    )



if __name__ == "__main__":
    app.run(debug=False)
