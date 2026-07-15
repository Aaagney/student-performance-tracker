"""
cli.py
------
Optional command-line interface for the Student Performance Tracker.
Uses the exact same StudentTracker / Student classes as the Flask web
app (models.py), so data added here is visible in the web app too
(both use students.db).

Run:
    python cli.py
"""

import json

from models import StudentTracker


def print_menu():
    print("\n===== Student Performance Tracker =====")
    print("1. Add Student")
    print("2. Add Grade")
    print("3. View Student Details")
    print("4. Calculate Average Grade")
    print("5. Subject-Wise Topper (bonus)")
    print("6. Class Average (bonus)")
    print("7. Save Backup to Text File (bonus)")
    print("8. Exit")


def main():
    tracker = StudentTracker()

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            name = input("Student name: ").strip()
            roll_number = input("Roll number: ").strip()
            try:
                tracker.add_student(name, roll_number)
                print(f"Added student '{name}'.")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "2":
            roll_number = input("Roll number: ").strip()
            subject = input("Subject: ").strip()
            grade = input("Grade (0-100): ").strip()
            try:
                tracker.add_grades(roll_number, subject, float(grade))
                print("Grade saved.")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "3":
            roll_number = input("Roll number: ").strip()
            student = tracker.view_student_details(roll_number)
            if student is None:
                print("Student not found.")
            else:
                print("\n" + student.display_info())

        elif choice == "4":
            roll_number = input("Roll number: ").strip()
            try:
                avg = tracker.calculate_average(roll_number)
                print(f"Average grade: {avg}")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "5":
            subject = input("Subject: ").strip()
            result = tracker.subject_topper(subject)
            if result is None:
                print(f"No grades recorded for '{subject}'.")
            else:
                student, grade = result
                print(f"Topper: {student.name} ({student.roll_number}) - {grade}")

        elif choice == "6":
            subject = input("Subject (leave blank for overall): ").strip()
            avg = tracker.class_average(subject if subject else None)
            label = subject if subject else "overall"
            print(f"Class average ({label}): {avg}")

        elif choice == "7":
            students = tracker.get_all_students()
            backup = [s.to_dict() for s in students]
            with open("students_backup.json", "w") as f:
                json.dump(backup, f, indent=2)
            print(f"Backed up {len(backup)} student(s) to students_backup.json.")

        elif choice == "8":
            print("Goodbye!")
            break

        else:
            print("Invalid option, please try again.")


if __name__ == "__main__":
    main()
