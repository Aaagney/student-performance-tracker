"""
models.py
---------
Core data model for the Student Performance Tracker.

Contains:
    - Student:         represents a single student and their grades.
    - StudentTracker:   manages the collection of students and persists
                         everything to a SQLite database.

Design notes
------------
The Student object is kept as a pure in-memory representation (so it can
easily be reused outside of a web context, e.g. in a CLI script), while
StudentTracker is responsible for all database I/O. This keeps the
object-oriented core decoupled from persistence details, per the project's
OOP + database integration requirements.
"""

import sqlite3
from contextlib import contextmanager


DB_NAME = "students.db"


# --------------------------------------------------------------------------
# Student
# --------------------------------------------------------------------------
class Student:
    """Represents a single student and their grades across subjects."""

    def __init__(self, name, roll_number, grades=None):
        self.name = name
        self.roll_number = roll_number
        # grades is a dict: {"Math": 85, "Science": 90, ...}
        self.grades = grades.copy() if grades else {}

    def add_grade(self, subject, grade):
        """Add or update a grade for a subject. Validates 0-100 range."""
        if not (0 <= grade <= 100):
            raise ValueError("Grade must be between 0 and 100.")
        self.grades[subject] = grade

    def calculate_average(self):
        """Return the average grade across all subjects (0 if none)."""
        if not self.grades:
            return 0.0
        return round(sum(self.grades.values()) / len(self.grades), 2)

    def display_info(self):
        """Return a human-readable summary of the student."""
        lines = [f"Name: {self.name}", f"Roll Number: {self.roll_number}"]
        if self.grades:
            lines.append("Grades:")
            for subject, grade in self.grades.items():
                lines.append(f"  - {subject}: {grade}")
            lines.append(f"Average: {self.calculate_average()}")
        else:
            lines.append("No grades recorded yet.")
        return "\n".join(lines)

    def to_dict(self):
        return {
            "name": self.name,
            "roll_number": self.roll_number,
            "grades": self.grades,
            "average": self.calculate_average(),
        }

    def __repr__(self):
        return f"Student(name={self.name!r}, roll_number={self.roll_number!r})"


# --------------------------------------------------------------------------
# StudentTracker
# --------------------------------------------------------------------------
class StudentTracker:
    """
    Manages a collection of Student objects and persists them to a
    SQLite database. All public methods correspond to the operations
    required by the project spec: add_student, add_grades,
    view_student_details, calculate_average, plus bonus features
    (subject-wise topper, class average).
    """

    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self._init_db()

    # -- connection helper --------------------------------------------
    @contextmanager
    def _get_conn(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    roll_number TEXT PRIMARY KEY,
                    name TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS grades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    roll_number TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    grade REAL NOT NULL,
                    FOREIGN KEY (roll_number) REFERENCES students (roll_number)
                        ON DELETE CASCADE,
                    UNIQUE(roll_number, subject)
                )
                """
            )

    # -- core required methods -----------------------------------------
    def add_student(self, name, roll_number):
        """Add a new student. Raises ValueError if roll_number already exists."""
        if not name or not roll_number:
            raise ValueError("Name and roll number are required.")
        if self.student_exists(roll_number):
            raise ValueError(f"Roll number '{roll_number}' already exists.")
        with self._get_conn() as conn:
            conn.execute(
                "INSERT INTO students (roll_number, name) VALUES (?, ?)",
                (roll_number, name),
            )
        return self.get_student(roll_number)

    def add_grades(self, roll_number, subject, grade):
        """Add/update a grade for an existing student. Validates input."""
        if not self.student_exists(roll_number):
            raise ValueError(f"Student with roll number '{roll_number}' not found.")
        grade = float(grade)
        if not (0 <= grade <= 100):
            raise ValueError("Grade must be between 0 and 100.")
        with self._get_conn() as conn:
            conn.execute(
                """
                INSERT INTO grades (roll_number, subject, grade)
                VALUES (?, ?, ?)
                ON CONFLICT(roll_number, subject)
                DO UPDATE SET grade = excluded.grade
                """,
                (roll_number, subject, grade),
            )
        return self.get_student(roll_number)

    def view_student_details(self, roll_number):
        """Return a Student object populated with grades, or None."""
        return self.get_student(roll_number)

    def calculate_average(self, roll_number):
        """Return the average grade for a given student."""
        student = self.get_student(roll_number)
        if student is None:
            raise ValueError(f"Student with roll number '{roll_number}' not found.")
        return student.calculate_average()

    # -- helpers ---------------------------------------------------------
    def student_exists(self, roll_number):
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT 1 FROM students WHERE roll_number = ?", (roll_number,)
            ).fetchone()
        return row is not None

    def get_student(self, roll_number):
        with self._get_conn() as conn:
            srow = conn.execute(
                "SELECT * FROM students WHERE roll_number = ?", (roll_number,)
            ).fetchone()
            if srow is None:
                return None
            grow = conn.execute(
                "SELECT subject, grade FROM grades WHERE roll_number = ?",
                (roll_number,),
            ).fetchall()
        grades = {r["subject"]: r["grade"] for r in grow}
        return Student(srow["name"], srow["roll_number"], grades)

    def get_all_students(self):
        with self._get_conn() as conn:
            srows = conn.execute("SELECT * FROM students ORDER BY name").fetchall()
        return [self.get_student(r["roll_number"]) for r in srows]

    def delete_student(self, roll_number):
        if not self.student_exists(roll_number):
            raise ValueError(f"Student with roll number '{roll_number}' not found.")
        with self._get_conn() as conn:
            conn.execute("DELETE FROM grades WHERE roll_number = ?", (roll_number,))
            conn.execute("DELETE FROM students WHERE roll_number = ?", (roll_number,))

    # -- bonus features ----------------------------------------------------
    def subject_topper(self, subject):
        """Return the (Student, grade) with the highest grade in a subject."""
        students = self.get_all_students()
        candidates = [
            (s, s.grades[subject]) for s in students if subject in s.grades
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda pair: pair[1])

    def class_average(self, subject=None):
        """
        Return the class average.
        If subject is given, average that subject across all students who
        have a grade for it. Otherwise, average the overall averages of
        all students.
        """
        students = self.get_all_students()
        if not students:
            return 0.0
        if subject:
            grades = [s.grades[subject] for s in students if subject in s.grades]
            if not grades:
                return 0.0
            return round(sum(grades) / len(grades), 2)
        else:
            averages = [s.calculate_average() for s in students if s.grades]
            if not averages:
                return 0.0
            return round(sum(averages) / len(averages), 2)

    def all_subjects(self):
        """Return a sorted list of all distinct subjects recorded."""
        with self._get_conn() as conn:
            rows = conn.execute("SELECT DISTINCT subject FROM grades").fetchall()
        return sorted(r["subject"] for r in rows)
