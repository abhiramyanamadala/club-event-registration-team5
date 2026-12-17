"""Business rules for the Club Event Registration system.

Every public function maps to one or more scenarios (S1-S10) and requirements
(FR1-FR7, NFR1-NFR4). Functions raise RuleError with a user-facing message when
the system must refuse an action (S3, S5, S6, S9).
"""
from __future__ import annotations

import csv
import io
import sqlite3
from datetime import datetime, timedelta

from flask import current_app

from .db import get_db

TS_FORMAT = "%Y-%m-%d %H:%M:%S"
REGISTERED, ATTENDED, CANCELLED, NO_SHOW = "registered", "attended", "cancelled", "no_show"
WAITLISTED = "waitlisted"  # CR1 (Week 8 change request)
STATE_LABELS = {REGISTERED: "Registered", ATTENDED: "Attended",
                CANCELLED: "Cancelled", NO_SHOW: "No-show", WAITLISTED: "Waitlisted"}
# Statuses that hold a seat (CR1).
SEAT_STATUSES = (REGISTERED, ATTENDED, NO_SHOW)

# SQL expressions for an event's start and end as comparable text timestamps.
START_SQL = "(e.event_date || ' ' || e.start_time || ':00')"
TAKEN_SQL = ("(SELECT COUNT(*) FROM registration x WHERE x.event_id = e.event_id"
             " AND x.status IN ('registered', 'attended', 'no_show'))")
END_SQL = "(e.event_date || ' ' || e.end_time || ':00')"


class RuleError(Exception):
    """Raised when the system refuses a request."""


class AccessDenied(RuleError):
    """Raised when a user tries to see data that is not theirs (NFR4)."""


def now() -> datetime:
    """Current time. Tests replace config['CLOCK'] to control time."""
    clock = current_app.config.get("CLOCK")
    return clock() if clock else datetime.now().replace(microsecond=0)


def now_str() -> str:
    return now().strftime(TS_FORMAT)


# ---------------------------------------------------------------- events (S1, FR1)

def create_event(coordinator, title, event_date, start_time, end_time, venue, description, seat_limit=None):
    """S1 / FR1: a coordinator posts an event for their own club. CR1: with a seat limit."""
    if coordinator is None or coordinator["coordinator_of_club_id"] is None:
        raise AccessDenied("Only a club coordinator can create events.")
    fields = {"Title": title, "Date": event_date, "Start time": start_time,
              "End time": end_time, "Venue": venue, "Description": description,
              "Seat limit": None if seat_limit is None else str(seat_limit)}
    missing = [k for k, v in fields.items() if not (v or "").strip()]
    if missing:
        raise RuleError("Please fill in: " + ", ".join(missing) + ".")
    try:
        start = datetime.strptime(f"{event_date} {start_time}", "%Y-%m-%d %H:%M")
        end = datetime.strptime(f"{event_date} {end_time}", "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise RuleError("Date must be YYYY-MM-DD and times must be HH:MM.") from exc
    if end <= start:
        raise RuleError("The end time must be after the start time.")
    if start <= now():
        raise RuleError("An event must start in the future.")
    try:
        seats = int(str(seat_limit).strip())
    except ValueError as exc:
        raise RuleError("Seat limit must be a whole number.") from exc
    if seats < 1:
        raise RuleError("Seat limit must be at least 1.")
    db = get_db()
    cur = db.execute(
        "INSERT INTO event (club_id, title, event_date, start_time, end_time, venue,"
        " description, seat_limit, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (coordinator["coordinator_of_club_id"], title.strip(), event_date, start_time,
         end_time, venue.strip(), description.strip(), seats, now_str()))
    db.commit()
    return cur.lastrowid


def upcoming_events():
    """FR2: events that have not ended yet, soonest first."""
    return get_db().execute(
        f"SELECT e.*, c.name AS club_name, {START_SQL} <= ? AS started, {TAKEN_SQL} AS taken FROM event e"
        f" JOIN club c ON c.club_id = e.club_id WHERE {END_SQL} > ?"
        " ORDER BY e.event_date, e.start_time",
        (now_str(), now_str())).fetchall()


def get_event(event_id):
    row = get_db().execute(
        f"SELECT e.*, c.name AS club_name, {START_SQL} <= ? AS started,"
        f" {END_SQL} <= ? AS ended, {TAKEN_SQL} AS taken FROM event e JOIN club c ON c.club_id = e.club_id"
        " WHERE e.event_id = ?", (now_str(), now_str(), event_id)).fetchone()
    if row is None:
        raise RuleError("Event not found.")
    return row


def club_events(club_id):
    return get_db().execute(
        f"SELECT e.*, {END_SQL} <= ? AS ended FROM event e WHERE e.club_id = ?"
        " ORDER BY e.event_date DESC, e.start_time DESC", (now_str(), club_id)).fetchall()


# ---------------------------------------------------------- registration (S2-S6)

def get_registration(student_id, event_id):
    return get_db().execute(
        "SELECT * FROM registration WHERE student_id = ? AND event_id = ?",
        (student_id, event_id)).fetchone()


def register(student, event_id):
    """S2 / FR2. Refuses S3 (twice, NFR2) and S6 (event ended).

    CR1: when every seat is taken, the student joins the waiting list (before the
    event starts) and the function returns WAITLISTED; otherwise REGISTERED.
    """
    db = get_db()
    db.execute("BEGIN IMMEDIATE")  # one seat decision at a time
    try:
        event = get_event(event_id)
        if event["ended"]:
            raise RuleError("Registration refused: this event has already ended.")
        if get_registration(student["student_id"], event_id) is not None:
            raise RuleError("Registration refused: you have already registered for this event.")
        status = REGISTERED
        if event["taken"] >= event["seat_limit"]:
            if event["started"]:
                raise RuleError("Registration refused: this event is full and has already started.")
            status = WAITLISTED
        db.execute("INSERT INTO registration (student_id, event_id, status, registered_at)"
                   " VALUES (?, ?, ?, ?)", (student["student_id"], event_id, status, now_str()))
        db.commit()
        return status
    except sqlite3.IntegrityError as exc:  # concurrent double submit (NFR2)
        db.rollback()
        raise RuleError("Registration refused: you have already registered for this event.") from exc
    except Exception:
        db.rollback()
        raise


def waitlist_position(event_id, registration_id):
    """CR1: 1-based place in the waiting list (first come, first served)."""
    rows = get_db().execute(
        "SELECT registration_id FROM registration WHERE event_id = ? AND status = ?"
        " ORDER BY registered_at, registration_id", (event_id, WAITLISTED)).fetchall()
    ids = [r["registration_id"] for r in rows]
    return ids.index(registration_id) + 1 if registration_id in ids else None


def fill_seats(event_id):
    """CR1: give free seats to the earliest waiting-list entries. Returns promoted rows."""
    db = get_db()
    event = get_event(event_id)
    if event["started"]:
        return []
    free = event["seat_limit"] - event["taken"]
    if free <= 0:
        return []
    rows = db.execute("SELECT registration_id, student_id FROM registration WHERE event_id = ? AND status = ?"
                      " ORDER BY registered_at, registration_id LIMIT ?", (event_id, WAITLISTED, free)).fetchall()
    for r in rows:
        db.execute("UPDATE registration SET status = ?, status_changed_at = ?, promoted_at = ?"
                   " WHERE registration_id = ?", (REGISTERED, now_str(), now_str(), r["registration_id"]))
    return rows


def cancel(student, event_id):
    """S4 / FR3. Refuses S5 (event already started).

    CR1: a waiting-list entry can also be cancelled; a freed seat goes to the first
    student on the waiting list.
    """
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        event = get_event(event_id)
        reg = get_registration(student["student_id"], event_id)
        if reg is None or reg["status"] not in (REGISTERED, WAITLISTED):
            raise RuleError("You do not have an active registration for this event.")
        if event["started"]:
            raise RuleError("Cancellation refused: this event has already started.")
        db.execute("UPDATE registration SET status = ?, status_changed_at = ? WHERE registration_id = ?",
                   (CANCELLED, now_str(), reg["registration_id"]))
        promoted = fill_seats(event_id) if reg["status"] == REGISTERED else []
        db.commit()
        return promoted
    except Exception:
        db.rollback()
        raise


def student_registrations(student_id):
    return get_db().execute(
        "SELECT r.*, e.title, e.event_date, e.start_time, e.end_time, e.venue, c.name AS club_name"
        ", (SELECT COUNT(*) FROM registration w WHERE w.event_id = r.event_id AND w.status = 'waitlisted'"
        " AND (w.registered_at < r.registered_at OR (w.registered_at = r.registered_at"
        " AND w.registration_id <= r.registration_id))) AS waitlist_position"
        " FROM registration r JOIN event e ON e.event_id = r.event_id"
        " JOIN club c ON c.club_id = e.club_id WHERE r.student_id = ?"
        " ORDER BY e.event_date, e.start_time", (student_id,)).fetchall()


# ------------------------------------------------------- coordinator only (NFR4)

def require_owner(user, event):
    """NFR4: only the coordinator of the event's club may continue."""
    if user is None or user["coordinator_of_club_id"] != event["club_id"]:
        raise AccessDenied("Access denied: only this event's club coordinator can see this.")


def participants(user, event_id):
    """S9 / FR4: list of students registered for the event (not cancelled)."""
    event = get_event(event_id)
    require_owner(user, event)
    rows = get_db().execute(
        "SELECT r.registration_id, r.status, r.registered_at, s.register_no, s.name"
        " FROM registration r JOIN student s ON s.student_id = r.student_id"
        " WHERE r.event_id = ? AND r.status NOT IN (?, ?) ORDER BY s.name",
        (event_id, CANCELLED, WAITLISTED)).fetchall()
    return event, rows


def waitlist(user, event_id):
    """CR1: the event's waiting list in order (coordinator only, NFR4)."""
    event = get_event(event_id)
    require_owner(user, event)
    return get_db().execute(
        "SELECT r.registration_id, r.registered_at, s.register_no, s.name"
        " FROM registration r JOIN student s ON s.student_id = r.student_id"
        " WHERE r.event_id = ? AND r.status = ? ORDER BY r.registered_at, r.registration_id",
        (event_id, WAITLISTED)).fetchall()


def participants_csv(user, event_id):
    """S9 / FR4: downloadable list (CSV opens in any spreadsheet program)."""
    event, rows = participants(user, event_id)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Register number", "Name", "Status", "Registered at", "Waiting-list position"])
    for r in rows:
        writer.writerow([r["register_no"], r["name"], STATE_LABELS[r["status"]], r["registered_at"], ""])
    for pos, r in enumerate(waitlist(user, event_id), start=1):
        writer.writerow([r["register_no"], r["name"], STATE_LABELS[WAITLISTED], r["registered_at"], pos])
    return event, buf.getvalue()


def mark_attended(user, event_id, registration_id):
    """S8 / FR5: mark a registered student as attended while the event is on."""
    event = get_event(event_id)
    require_owner(user, event)
    if event["ended"]:
        raise RuleError("Attendance closed: this event has ended.")
    reg = get_db().execute("SELECT * FROM registration WHERE registration_id = ? AND event_id = ?",
                           (registration_id, event_id)).fetchone()
    if reg is None or reg["status"] != REGISTERED:
        raise RuleError("Only a registered student can be marked as attended.")
    db = get_db()
    db.execute("UPDATE registration SET status = ?, status_changed_at = ? WHERE registration_id = ?",
               (ATTENDED, now_str(), registration_id))
    db.commit()


def event_report(user, event_id):
    """S10 / FR7: registrations and attendance for one event."""
    event = get_event(event_id)
    require_owner(user, event)
    counts = {k: 0 for k in STATE_LABELS}
    for row in get_db().execute("SELECT status, COUNT(*) AS n FROM registration"
                                " WHERE event_id = ? GROUP BY status", (event_id,)):
        counts[row["status"]] = row["n"]
    total = sum(counts.values())
    return event, counts, total


def club_report(user):
    """S10 / FR7: one line per event of the coordinator's club."""
    if user is None or user["coordinator_of_club_id"] is None:
        raise AccessDenied("Only a club coordinator can view reports.")
    return get_db().execute(
        f"SELECT e.event_id, e.title, e.event_date, e.start_time, {END_SQL} <= ? AS ended,"
        " SUM(r.status IS NOT NULL) AS total,"
        " SUM(r.status = 'registered') AS registered, SUM(r.status = 'attended') AS attended,"
        " SUM(r.status = 'cancelled') AS cancelled, SUM(r.status = 'no_show') AS no_show,"
        " SUM(r.status = 'waitlisted') AS waitlisted, e.seat_limit"
        " FROM event e LEFT JOIN registration r ON r.event_id = e.event_id"
        " WHERE e.club_id = ? GROUP BY e.event_id ORDER BY e.event_date DESC, e.start_time DESC",
        (now_str(), user["coordinator_of_club_id"])).fetchall()


# --------------------------------------------------------- timed jobs (S7, S8)

def close_ended_events():
    """S8: registered students not marked attended become no-shows when the event ends."""
    db = get_db()
    cur = db.execute(
        "UPDATE registration SET status = ?, status_changed_at = ? WHERE status = ? AND event_id IN"
        f" (SELECT e.event_id FROM event e WHERE {END_SQL} <= ?)",
        (NO_SHOW, now_str(), REGISTERED, now_str()))
    db.commit()
    return cur.rowcount


def send_reminders():
    """S7 / FR6: one day before the event, every registered student gets a reminder.

    A reminder is issued once per registration when the event starts within the
    next 24 hours. It is shown to the student on the "My registrations" page.
    """
    current = now()
    window_end = (current + timedelta(days=1)).strftime(TS_FORMAT)
    db = get_db()
    due = db.execute(
        "SELECT r.registration_id, s.register_no, e.title FROM registration r"
        " JOIN event e ON e.event_id = r.event_id JOIN student s ON s.student_id = r.student_id"
        f" WHERE r.status = ? AND r.reminder_sent_at IS NULL AND {START_SQL} > ? AND {START_SQL} <= ?",
        (REGISTERED, current.strftime(TS_FORMAT), window_end)).fetchall()
    for r in due:
        db.execute("UPDATE registration SET reminder_sent_at = ? WHERE registration_id = ?",
                   (now_str(), r["registration_id"]))
    db.commit()
    return due


def run_jobs():
    return {"reminders": len(send_reminders()), "no_shows": close_ended_events()}
