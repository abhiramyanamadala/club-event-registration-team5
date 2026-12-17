"""Web pages and a small JSON API."""
import functools

from flask import (Blueprint, Response, current_app, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash

from . import services as svc
from .db import get_db

bp = Blueprint("main", __name__)


@bp.before_app_request
def load_user_and_run_jobs():
    uid = session.get("student_id")
    g.user = None
    if uid is not None:
        g.user = get_db().execute("SELECT * FROM student WHERE student_id = ?", (uid,)).fetchone()
    if current_app.config.get("RUN_JOBS_ON_REQUEST") and request.endpoint != "static":
        svc.run_jobs()


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("main.login", next=request.path))
        return view(**kwargs)
    return wrapped


def coordinator_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("main.login", next=request.path))
        if g.user["coordinator_of_club_id"] is None:
            return render_template("denied.html", message="Only club coordinators can open this page."), 403
        return view(**kwargs)
    return wrapped


def refuse(exc):
    """Return a 403 page for NFR4 refusals, or None for other refusals."""
    if isinstance(exc, svc.AccessDenied):
        return render_template("denied.html", message=str(exc)), 403
    return None


def refuse_or_home(exc):
    denied = refuse(exc)
    if denied:
        return denied
    flash(str(exc), "error")
    return redirect(url_for("main.index"))


# ----------------------------------------------------------------- sign in

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = get_db().execute("SELECT * FROM student WHERE register_no = ?",
                                (request.form.get("register_no", "").strip().upper(),)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], request.form.get("password", "")):
            flash("Incorrect register number or password.", "error")
        else:
            token = session.get("csrf_token")
            session.clear()
            session["student_id"] = user["student_id"]
            if token:
                session["csrf_token"] = token
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("main.index"))
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("main.login"))


# ----------------------------------------------------------- student pages

@bp.route("/")
@login_required
def index():
    """FR2: upcoming events."""
    return render_template("events.html", events=svc.upcoming_events())


@bp.route("/events/<int:event_id>")
@login_required
def event_detail(event_id):
    try:
        event = svc.get_event(event_id)
    except svc.RuleError as exc:
        flash(str(exc), "error")
        return redirect(url_for("main.index"))
    reg = svc.get_registration(g.user["student_id"], event_id)
    position = (svc.waitlist_position(event_id, reg["registration_id"])
                if reg and reg["status"] == svc.WAITLISTED else None)
    return render_template("event_detail.html", event=event, reg=reg, position=position,
                           labels=svc.STATE_LABELS)


@bp.route("/events/<int:event_id>/register", methods=["POST"])
@login_required
def register(event_id):
    """S2, S3, S6."""
    try:
        status = svc.register(g.user, event_id)
        if status == svc.WAITLISTED:  # CR1
            reg = svc.get_registration(g.user["student_id"], event_id)
            pos = svc.waitlist_position(event_id, reg["registration_id"])
            flash(f"This event is full. You are number {pos} on the waiting list.", "reminder")
        else:
            flash("You are registered for this event.", "success")
    except svc.RuleError as exc:
        flash(str(exc), "error")
    return redirect(url_for("main.event_detail", event_id=event_id))


@bp.route("/events/<int:event_id>/cancel", methods=["POST"])
@login_required
def cancel(event_id):
    """S4, S5."""
    try:
        svc.cancel(g.user, event_id)
        flash("Your registration has been cancelled.", "success")
    except svc.RuleError as exc:
        flash(str(exc), "error")
    return redirect(url_for("main.event_detail", event_id=event_id))


@bp.route("/my-registrations")
@login_required
def my_registrations():
    """S7: reminders are shown here."""
    regs = svc.student_registrations(g.user["student_id"])
    reminders = [r for r in regs if r["reminder_sent_at"] and r["status"] == svc.REGISTERED]
    promoted = [r for r in regs if r["promoted_at"] and r["status"] == svc.REGISTERED]  # CR1
    return render_template("my_registrations.html", regs=regs, reminders=reminders, promoted=promoted,
                           labels=svc.STATE_LABELS)


# ------------------------------------------------------- coordinator pages

@bp.route("/coordinator")
@coordinator_required
def coordinator_home():
    club = get_db().execute("SELECT * FROM club WHERE club_id = ?",
                            (g.user["coordinator_of_club_id"],)).fetchone()
    return render_template("coordinator_home.html", club=club,
                           events=svc.club_events(club["club_id"]))


@bp.route("/coordinator/events/new", methods=["GET", "POST"])
@coordinator_required
def create_event():
    """S1 / FR1."""
    if request.method == "POST":
        f = request.form
        try:
            event_id = svc.create_event(g.user, f.get("title"), f.get("event_date"), f.get("start_time"),
                                        f.get("end_time"), f.get("venue"), f.get("description"),
                                        f.get("seat_limit", ""))
            flash("Event created. It now appears in the list of upcoming events.", "success")
            return redirect(url_for("main.participants", event_id=event_id))
        except svc.RuleError as exc:
            flash(str(exc), "error")
    return render_template("create_event.html", form=request.form)


@bp.route("/coordinator/events/<int:event_id>")
@login_required
def participants(event_id):
    """S8 / S9: participant list with attendance marking."""
    try:
        event, rows = svc.participants(g.user, event_id)
        waiting = svc.waitlist(g.user, event_id)
    except svc.RuleError as exc:
        return refuse_or_home(exc)
    return render_template("participants.html", event=event, rows=rows, waiting=waiting,
                           labels=svc.STATE_LABELS)


@bp.route("/coordinator/events/<int:event_id>/participants.csv")
@login_required
def participants_csv(event_id):
    """S9 / FR4: download."""
    try:
        event, data = svc.participants_csv(g.user, event_id)
    except svc.RuleError as exc:
        return refuse_or_home(exc)
    return Response(data, mimetype="text/csv", headers={
        "Content-Disposition": f"attachment; filename=participants_event_{event['event_id']}.csv"})


@bp.route("/coordinator/events/<int:event_id>/attend/<int:registration_id>", methods=["POST"])
@login_required
def mark_attended(event_id, registration_id):
    """S8 / FR5."""
    try:
        svc.mark_attended(g.user, event_id, registration_id)
        flash("Marked as attended.", "success")
    except svc.RuleError as exc:
        denied = refuse(exc)
        if denied:
            return denied
        flash(str(exc), "error")
    return redirect(url_for("main.participants", event_id=event_id))


@bp.route("/coordinator/reports")
@coordinator_required
def reports():
    """S10 / FR7."""
    return render_template("reports.html", rows=svc.club_report(g.user))


@bp.route("/coordinator/events/<int:event_id>/report")
@login_required
def event_report(event_id):
    """S10 / FR7."""
    try:
        event, counts, total = svc.event_report(g.user, event_id)
    except svc.RuleError as exc:
        return refuse_or_home(exc)
    return render_template("event_report.html", event=event, counts=counts, total=total,
                           labels=svc.STATE_LABELS)


# ------------------------------------------------------------- JSON API

@bp.route("/api/events")
def api_events():
    """FR2 / NFR3: upcoming events as JSON (used for load testing and Postman)."""
    return jsonify([{**{k: e[k] for k in ("event_id", "club_name", "title", "event_date",
                                          "start_time", "end_time", "venue", "seat_limit")},
                     "seats_free": max(e["seat_limit"] - e["taken"], 0)}
                    for e in svc.upcoming_events()])


@bp.route("/health")
def health():
    return {"status": "ok"}
