"""Dummy demonstration data. All names and register numbers are fictitious."""
from datetime import timedelta

import click
from werkzeug.security import generate_password_hash

from .db import get_db, init_db
from .services import now

DEMO_PASSWORD = "demo1234"

CLUBS = ["Coding Club", "Robotics Club"]
# (register_no, name, coordinator_of_club index or None)
STUDENTS = [
    ("COORD001", "Coding Club Coordinator", 0),
    ("COORD002", "Robotics Club Coordinator", 1),
] + [(f"STU{i:03d}", f"Demo Student {i}", None) for i in range(1, 11)]


def seed(load_students: int = 0):
    """Reset the database and insert demo clubs, users and events."""
    init_db()
    db = get_db()
    for name in CLUBS:
        db.execute("INSERT INTO club (name) VALUES (?)", (name,))
    pw = generate_password_hash(DEMO_PASSWORD)
    rows = list(STUDENTS) + [(f"LOAD{i:03d}", f"Load Test Student {i}", None)
                             for i in range(1, load_students + 1)]
    for reg_no, name, club in rows:
        db.execute("INSERT INTO student (register_no, name, password_hash, coordinator_of_club_id)"
                   " VALUES (?, ?, ?, ?)", (reg_no, name, pw, None if club is None else club + 1))
    t = now()
    events = [
        (1, "Intro to Git Workshop", (t + timedelta(days=3)).replace(hour=10, minute=0), 2, "Lab 101",
         "Hands-on session on version control basics.", 250),
        (1, "Competitive Programming Contest", (t + timedelta(hours=20)).replace(minute=0), 2, "Lab 204",
         "Two-hour individual contest.", 50),
        (2, "Line Follower Build Night", (t + timedelta(days=7)).replace(hour=14, minute=0), 3, "Workshop Hall",
         "Build and test a line-following robot in teams.", 2),
        (2, "Robotics Talk: Sensors", (t - timedelta(days=2)).replace(hour=11, minute=0), 1, "Seminar Room 2",
         "Guest talk on sensors used in student robots.", 30),
    ]
    for club_id, title, start, hours, venue, desc, seats in events:
        start = start.replace(second=0, microsecond=0)
        if start.hour + hours > 23:  # keep each event within one day
            start = start.replace(hour=23 - hours, minute=0)
        end = start + timedelta(hours=hours)
        db.execute("INSERT INTO event (club_id, title, event_date, start_time, end_time, venue,"
                   " description, seat_limit, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   (club_id, title, start.strftime("%Y-%m-%d"), start.strftime("%H:%M"),
                    end.strftime("%H:%M"), venue, desc, seats,
                    t.strftime("%Y-%m-%d %H:%M:%S")))
    # Sample history for the past event (event 4) so the S10 report has data,
    # one registration for the contest (event 2) so the S7 reminder can be shown, and
    # (CR1) a full event 3 (2 seats) with two students on its waiting list.
    stamp = t.strftime("%Y-%m-%d %H:%M:%S")
    history = [(3, 4, "attended"), (4, 4, "attended"), (5, 4, "no_show"), (6, 4, "cancelled"),
               (3, 2, "registered"),
               (3, 3, "registered"), (4, 3, "registered"), (5, 3, "waitlisted"), (6, 3, "waitlisted")]
    for n, (student_id, event_id, status) in enumerate(history):
        stamp = (t - timedelta(hours=1) + timedelta(seconds=n)).strftime("%Y-%m-%d %H:%M:%S")  # keeps waiting-list order
        db.execute("INSERT INTO registration (student_id, event_id, status, registered_at,"
                   " status_changed_at) VALUES (?, ?, ?, ?, ?)",
                   (student_id, event_id, status, stamp, None if status == "registered" else stamp))
    db.commit()


@click.command("seed")
@click.option("--load-students", default=0, help="Extra LOADnnn accounts for load testing (NFR3).")
def seed_command(load_students):
    """Reset the database and load demo data."""
    seed(load_students)
    click.echo(f"Demo data loaded. Every demo account uses the password '{DEMO_PASSWORD}'.")


@click.command("run-jobs")
def run_jobs_command():
    """Send due reminders (S7) and record no-shows for ended events (S8)."""
    from .services import run_jobs
    click.echo(run_jobs())


def init_app(app):
    app.cli.add_command(seed_command)
    app.cli.add_command(run_jobs_command)
