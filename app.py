"""
app.py
------
Flask web application for the Student Performance Tracker.

Routes:
    GET  /                          -> list all students
    GET/POST /add_student           -> add a new student
    GET/POST /add_grades/<roll>     -> add/update grades for a student
    GET  /student/<roll>            -> view a student's details
    POST /delete_student/<roll>     -> delete a student
    GET  /topper                    -> subject-wise topper (bonus)
    GET  /class_average             -> class average, overall or per-subject (bonus)

Run locally:
    python app.py
    -> visit http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, redirect, url_for, flash

from models import StudentTracker

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"  # needed for flash messages

tracker = StudentTracker()


@app.route("/")
def index():
    students = tracker.get_all_students()
    return render_template("index.html", students=students)


@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        try:
            tracker.add_student(name, roll_number)
            flash(f"Student '{name}' added successfully.", "success")
            return redirect(url_for("index"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("add_student.html")


@app.route("/add_grades/<roll_number>", methods=["GET", "POST"])
def add_grades(roll_number):
    student = tracker.get_student(roll_number)
    if student is None:
        flash(f"Student with roll number '{roll_number}' not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        grade = request.form.get("grade", "").strip()
        try:
            grade_val = float(grade)
            tracker.add_grades(roll_number, subject, grade_val)
            flash(f"Grade for '{subject}' saved.", "success")
            return redirect(url_for("student_detail", roll_number=roll_number))
        except ValueError as e:
            flash(str(e), "error")

    return render_template("add_grades.html", student=student)


@app.route("/student/<roll_number>")
def student_detail(roll_number):
    student = tracker.get_student(roll_number)
    if student is None:
        flash(f"Student with roll number '{roll_number}' not found.", "error")
        return redirect(url_for("index"))
    return render_template("student_detail.html", student=student)


@app.route("/delete_student/<roll_number>", methods=["POST"])
def delete_student(roll_number):
    try:
        tracker.delete_student(roll_number)
        flash("Student deleted.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("index"))


@app.route("/topper", methods=["GET"])
def topper():
    subjects = tracker.all_subjects()
    selected_subject = request.args.get("subject")
    result = None
    if selected_subject:
        result = tracker.subject_topper(selected_subject)
    return render_template(
        "topper.html",
        subjects=subjects,
        selected_subject=selected_subject,
        result=result,
    )


@app.route("/class_average", methods=["GET"])
def class_average():
    subjects = tracker.all_subjects()
    selected_subject = request.args.get("subject")  # empty/None => overall
    avg = tracker.class_average(selected_subject if selected_subject else None)
    return render_template(
        "class_average.html",
        subjects=subjects,
        selected_subject=selected_subject,
        avg=avg,
    )


if __name__ == "__main__":
    app.run(debug=True)
