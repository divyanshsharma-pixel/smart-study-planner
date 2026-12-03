from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import date, timedelta
from database import (
    initialize_database,
    get_all_subjects,
    add_subject,
    delete_subject,
    update_progress
)

app = Flask(__name__)
app.secret_key = "change-this-development-key"

initialize_database()


def detect_clashes(subjects):
    clashes = []

    for i in range(len(subjects)):
        for j in range(i + 1, len(subjects)):
            a = subjects[i]
            b = subjects[j]

            if (
                a["exam_date"] == b["exam_date"]
                and a["start_time"] < b["end_time"]
                and b["start_time"] < a["end_time"]
            ):
                clashes.append((a, b))

    return clashes


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    subjects = get_all_subjects()
    clashes = detect_clashes(subjects)

    upcoming = [
        s for s in subjects
        if s["exam_date"] >= date.today().isoformat()
    ]

    total = sum(s["total_topics"] for s in subjects)
    completed = sum(s["completed_topics"] for s in subjects)

    progress = round(completed / total * 100) if total else 0

    return render_template(
        "dashboard.html",
        subjects=subjects,
        upcoming=upcoming,
        clashes=clashes,
        progress=progress
    )


@app.route("/subjects", methods=["GET", "POST"])
def subjects():
    if request.method == "POST":
        data = (
            request.form["name"],
            request.form["exam_date"],
            request.form["start_time"],
            request.form["end_time"],
            int(request.form["difficulty"]),
            int(request.form["total_topics"])
        )

        if data[2] >= data[3]:
            flash("Exam end time must be after start time.")
            return redirect(url_for("subjects"))

        add_subject(data)
        flash("Subject added successfully!")
        return redirect(url_for("subjects"))

    return render_template(
        "subjects.html",
        subjects=get_all_subjects()
    )


@app.route("/delete/<int:subject_id>", methods=["POST"])
def delete(subject_id):
    delete_subject(subject_id)
    flash("Subject deleted!")
    return redirect(url_for("subjects"))


@app.route("/progress/<int:subject_id>", methods=["POST"])
def progress(subject_id):
    completed = int(request.form["completed"])
    update_progress(subject_id, completed)
    flash("Progress updated!")
    return redirect(url_for("subjects"))


@app.route("/calendar")
def calendar():
    subjects = get_all_subjects()
    clashes = detect_clashes(subjects)

    return render_template(
        "calendar.html",
        subjects=subjects,
        clashes=clashes
    )


@app.route("/planner", methods=["GET", "POST"])
def planner():
    plan = []

    if request.method == "POST":
        daily_hours = float(request.form["daily_hours"])
        today = date.today()

        subjects = get_all_subjects()

        for day in range(7):
            current_day = today + timedelta(days=day)
            remaining_hours = daily_hours

            eligible = [
                s for s in subjects
                if s["exam_date"] >= current_day.isoformat()
                and s["completed_topics"] < s["total_topics"]
            ]

            eligible.sort(
                key=lambda s: (
                    s["difficulty"] *
                    (s["total_topics"] - s["completed_topics"])
                ),
                reverse=True
            )

            for subject in eligible:
                if remaining_hours <= 0:
                    break

                hours = min(1.5, remaining_hours)

                plan.append({
                    "date": current_day.isoformat(),
                    "subject": subject["name"],
                    "hours": round(hours, 2)
                })

                remaining_hours -= hours

    return render_template("planner.html", plan=plan)


if __name__ == "__main__":
    app.run(debug=True)