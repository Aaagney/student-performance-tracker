# Student Performance Tracker

A Flask web application (with an optional CLI) for tracking student grades
and performance, built with an OOP core and SQLite persistence.

## Project structure

```
student_tracker/
├── app.py              # Flask web application (routes)
├── models.py            # Student & StudentTracker classes + SQLite persistence
├── cli.py                # Optional menu-driven command-line interface
├── templates/            # HTML templates (Jinja2)
├── requirements.txt      # Python dependencies
├── Procfile               # For Heroku-style deployment
└── students.db            # SQLite database (created automatically on first run)
```

## Setup

1. Install Python 3.9+.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the web app

```
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Running the CLI (optional)

```
python cli.py
```

Both the web app and CLI share the same `students.db` database, so data
added in one is visible in the other.

## Features

- **Add Students** — name + unique roll number.
- **Add Grades** — per subject, validated to be between 0 and 100.
- **View Student Details** — grades table + calculated average.
- **Calculate Average Grade** — automatic, per student.
- **Subject-Wise Topper** (bonus) — top scorer in any subject.
- **Class Average** (bonus) — overall or per-subject.
- **Delete Student**.
- **Backup to text file** (bonus, CLI only) — exports all data to
  `students_backup.json`.

## Deployment (Heroku-style)

1. `git init && git add . && git commit -m "Initial commit"`
2. Create the app on your hosting platform (e.g. `heroku create`).
3. Push: `git push heroku main`
4. The included `Procfile` and `requirements.txt` (with `gunicorn`) handle
   the production web server automatically.

## Notes on design

- `Student` (in `models.py`) is a plain OOP class holding `name`,
  `roll_number`, and a `grades` dict, with methods `add_grade()`,
  `calculate_average()`, and `display_info()`.
- `StudentTracker` manages the collection and all SQLite I/O — it's the
  single source of truth used by both `app.py` (web) and `cli.py`.
