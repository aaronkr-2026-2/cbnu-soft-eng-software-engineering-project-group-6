
from flask import Flask, render_template, request, redirect, url_for
from datetime import date
from bson import ObjectId
from database import habits_collection

app = Flask(__name__)


def load_habits():
    """Load habits from MongoDB."""
    habits = list(habits_collection.find())

    for habit in habits:
        habit["id"] = str(habit.pop("_id"))
        habit.setdefault("completed_dates", [])

    return habits


@app.route("/")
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
def add_habit():
    habit_name = request.form.get("name", "").strip()

    if not habit_name:
        return redirect(url_for("home"))

    habits_collection.insert_one({
        "name": habit_name,
        "completed_dates": []
    })

    return redirect(url_for("home"))


@app.route("/complete/<habit_id>", methods=["POST"])
def complete_habit(habit_id):
    if not ObjectId.is_valid(habit_id):
        return redirect(url_for("home"))

    today = date.today().isoformat()
    habit_object_id = ObjectId(habit_id)

    habit = habits_collection.find_one({
        "_id": habit_object_id
    })

    if habit:
        if today in habit.get("completed_dates", []):
            habits_collection.update_one(
                {"_id": habit_object_id},
                {"$pull": {"completed_dates": today}}
            )
        else:
            habits_collection.update_one(
                {"_id": habit_object_id},
                {"$addToSet": {"completed_dates": today}}
            )

    return redirect(url_for("home"))


@app.route("/delete/<habit_id>", methods=["POST"])
def delete_habit(habit_id):
    if not ObjectId.is_valid(habit_id):
        return redirect(url_for("home"))

    habits_collection.delete_one({
        "_id": ObjectId(habit_id)
    })

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
