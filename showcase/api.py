"""JSON API for VIT EventHub. Session-cookie auth; students and clubs have separate scopes."""
import hashlib
from datetime import date, datetime
from functools import wraps

from flask import Blueprint, abort, current_app, jsonify, request, session
from werkzeug.security import check_password_hash

from .db import get_db, row, rows

bp = Blueprint("api", __name__, url_prefix="/api")

CATEGORIES = ["Gaming", "Dance", "Theatre", "Adventure", "Arts", "Informal", "Literary", "Music", "Tech", "Sports"]
RANKS = ["Winner", "Runner-up", "Second runner-up", "Special mention", "Participant"]
TOPUP_LIMIT = 10000


# ---------- helpers ----------

def today():
    t = current_app.config.get("TODAY")
    return date.fromisoformat(t) if t else date.today()


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def fail(message, status=400):
    resp = jsonify(error=message)
    resp.status_code = status
    abort(resp)


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        fail("Expected a JSON body.")
    return data


@bp.before_request
def json_only_writes():
    # Simple CSRF defence: state-changing calls must be JSON (forms cannot send this cross-site without CORS).
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and not request.is_json:
        fail("Requests that change data must be JSON.", 415)


def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    return row(get_db().execute(
        "SELECT u.user_id, u.login, u.name, u.role, u.club_id, u.programme, u.year, u.hostel, u.interests, u.wallet, "
        "c.slug AS club_slug, c.name AS club_name, c.color AS club_color "
        "FROM app_user u LEFT JOIN club c ON c.club_id = u.club_id WHERE u.user_id = ?", (uid,)))


def login_required(role):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            user = current_user()
            if not user:
                fail("Please sign in.", 401)
            if user["role"] != role:
                fail("This page is for %s accounts." % role, 403)
            return fn(user, *a, **kw)
        return wrapper
    return deco


def public_user(u):
    if not u:
        return None
    out = dict(u)
    out["interests"] = [i for i in (u.get("interests") or "").split(",") if i]
    return out


def ticket(user_id, event_id):
    return "EH-" + hashlib.sha1(f"{user_id}:{event_id}".encode()).hexdigest()[:8].upper()


EVENT_SELECT = (
    "SELECT e.*, c.name AS club_name, c.slug AS club_slug, c.color AS club_color, "
    "(SELECT COUNT(*) FROM registration r WHERE r.event_id = e.event_id AND r.status IN ('registered','attended')) AS taken "
    "FROM event e JOIN club c ON c.club_id = e.club_id "
)


def decorate(ev, user=None):
    if not ev:
        return None
    t = today().isoformat()
    ev["seats_left"] = max(ev["capacity"] - ev["taken"], 0)
    ev["is_past"] = ev["event_date"] < t
    if user and user["role"] == "student":
        r = row(get_db().execute("SELECT status, ticket_code FROM registration WHERE user_id = ? AND event_id = ?",
                                 (user["user_id"], ev["event_id"])))
        ev["my_status"] = r["status"] if r else None
        ev["my_ticket"] = r["ticket_code"] if r and r["status"] in ("registered", "attended") else None
    return ev


def get_event(event_id, user=None):
    ev = row(get_db().execute(EVENT_SELECT + "WHERE e.event_id = ?", (event_id,)))
    if not ev:
        fail("Event not found.", 404)
    return decorate(ev, user)


def notify(db, user_id, kind, message):
    db.execute("INSERT INTO notification (user_id, kind, message, created_at) VALUES (?,?,?,?)",
               (user_id, kind, message, now_iso()))


def club_revenue(db, club_id=None):
    """Net revenue = payments received minus refunds given, per club."""
    sql = ("SELECT c.club_id, c.slug, c.name, c.color, "
           "COALESCE(-SUM(CASE WHEN t.kind IN ('payment','refund') THEN t.amount END), 0) AS revenue, "
           "COUNT(DISTINCT e.event_id) AS events "
           "FROM club c LEFT JOIN event e ON e.club_id = c.club_id "
           "LEFT JOIN wallet_txn t ON t.event_id = e.event_id ")
    if club_id:
        return row(db.execute(sql + "WHERE c.club_id = ? GROUP BY c.club_id", (club_id,)))
    return rows(db.execute(sql + "GROUP BY c.club_id ORDER BY revenue DESC"))


# ---------- auth ----------

@bp.post("/auth/login")
def login():
    data = body()
    login_id = str(data.get("login", "")).strip()
    u = row(get_db().execute("SELECT user_id, password_hash, role FROM app_user WHERE login = ? COLLATE NOCASE", (login_id,)))
    if not u or not check_password_hash(u["password_hash"], str(data.get("password", ""))):
        fail("Wrong ID or password.", 401)
    if data.get("role") and data["role"] != u["role"]:
        fail("That is a %s account. Use the %s sign-in instead." % (u["role"], u["role"]), 403)
    session.clear()
    session["uid"] = u["user_id"]
    return jsonify(user=public_user(current_user()))


@bp.post("/auth/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@bp.get("/auth/me")
def me():
    return jsonify(user=public_user(current_user()))


# ---------- public ----------

@bp.get("/stats")
def stats():
    db = get_db()
    t = today().isoformat()
    return jsonify(
        events=db.execute("SELECT COUNT(*) FROM event WHERE event_date >= ? AND status = 'scheduled'", (t,)).fetchone()[0],
        clubs=db.execute("SELECT COUNT(*) FROM club").fetchone()[0],
        students=db.execute("SELECT COUNT(*) FROM app_user WHERE role = 'student'").fetchone()[0],
        registrations=db.execute("SELECT COUNT(*) FROM registration WHERE status IN ('registered','attended')").fetchone()[0],
        categories=CATEGORIES,
        fest={"name": "Riviera'27", "start": "2027-02-11", "end": "2027-02-14"},
        today=t,
    )


@bp.get("/events")
def list_events():
    user = current_user()
    q = request.args
    where, params = ["1=1"], []
    if q.get("when", "upcoming") == "upcoming":
        where.append("e.event_date >= ? AND e.status = 'scheduled'")
        params.append(today().isoformat())
    if q.get("category"):
        where.append("e.category = ?")
        params.append(q["category"])
    if q.get("club"):
        where.append("c.slug = ?")
        params.append(q["club"])
    if q.get("q"):
        where.append("(e.title LIKE ? OR e.tagline LIKE ? OR c.name LIKE ?)")
        params += ["%" + q["q"] + "%"] * 3
    price = q.get("price")
    if price == "free":
        where.append("e.price = 0")
    elif price == "under200":
        where.append("e.price < 200")
    elif price == "200to400":
        where.append("e.price BETWEEN 200 AND 400")
    elif price == "400plus":
        where.append("e.price > 400")
    if q.get("featured"):
        where.append("e.featured = 1")
    order = {"price": "e.price, e.event_date", "popular": "taken DESC"}.get(q.get("sort"), "e.event_date, e.start_time")
    evs = rows(get_db().execute(EVENT_SELECT + "WHERE " + " AND ".join(where) + " ORDER BY " + order, params))
    return jsonify(events=[decorate(e, user) for e in evs])


@bp.get("/events/<int:event_id>")
def event_detail(event_id):
    return jsonify(event=get_event(event_id, current_user()))


@bp.get("/clubs")
def clubs():
    db = get_db()
    data = rows(db.execute(
        "SELECT c.*, (SELECT COUNT(*) FROM event e WHERE e.club_id = c.club_id AND e.event_date >= ? AND e.status='scheduled') "
        "AS upcoming FROM club c ORDER BY c.name", (today().isoformat(),)))
    return jsonify(clubs=data)


# ---------- student ----------

def recommendations(db, user, limit=6):
    interests = public_user(user)["interests"]
    past = [r["category"] for r in db.execute(
        "SELECT DISTINCT e.category FROM registration r JOIN event e USING (event_id) WHERE r.user_id = ?", (user["user_id"],))]
    likes = list(dict.fromkeys(interests + past))
    evs = rows(db.execute(
        EVENT_SELECT + "WHERE e.event_date >= ? AND e.status = 'scheduled' AND e.event_id NOT IN "
        "(SELECT event_id FROM registration WHERE user_id = ?) ORDER BY e.featured DESC, e.event_date",
        (today().isoformat(), user["user_id"])))
    evs.sort(key=lambda e: (e["category"] not in likes, -e["featured"], e["event_date"]))
    # Round-robin across categories so one interest doesn't take every slot.
    seen, picked = {}, []
    for e in evs:
        e["_rank"] = (e["category"] not in likes, seen.get(e["category"], 0))
        seen[e["category"]] = seen.get(e["category"], 0) + 1
    evs.sort(key=lambda e: e["_rank"])
    out = []
    for e in evs[:limit]:
        e.pop("_rank", None)
        e = decorate(e, user)
        e["reason"] = f"Because you like {e['category']}" if e["category"] in likes else "Trending on campus"
        out.append(e)
    return out


@bp.get("/student/dashboard")
@login_required("student")
def student_dashboard(user):
    db = get_db()
    t = today().isoformat()
    uid = user["user_id"]
    upcoming = rows(db.execute(
        EVENT_SELECT + "JOIN registration r ON r.event_id = e.event_id WHERE r.user_id = ? AND r.status = 'registered' "
        "AND e.event_date >= ? ORDER BY e.event_date, e.start_time", (uid, t)))
    attended = db.execute("SELECT COUNT(*) FROM registration WHERE user_id = ? AND status = 'attended'", (uid,)).fetchone()[0]
    spent = -(db.execute("SELECT COALESCE(SUM(amount),0) FROM wallet_txn WHERE user_id = ? AND kind IN ('payment','refund')",
                         (uid,)).fetchone()[0])
    notes = rows(db.execute("SELECT * FROM notification WHERE user_id = ? ORDER BY created_at DESC, notification_id DESC LIMIT 8", (uid,)))
    ach = rows(db.execute("SELECT a.*, e.category FROM achievement a LEFT JOIN event e USING (event_id) "
                          "WHERE a.user_id = ? ORDER BY awarded_at DESC", (uid,)))
    return jsonify(
        user=public_user(user),
        upcoming=[decorate(e, user) for e in upcoming],
        recommended=recommendations(db, user),
        stats={"attended": attended, "upcoming": len(upcoming), "achievements": len(ach), "spent": spent,
               "wallet": user["wallet"]},
        achievements=ach[:3],
        notifications=notes,
    )


@bp.get("/student/registrations")
@login_required("student")
def student_registrations(user):
    regs = rows(get_db().execute(
        EVENT_SELECT.replace("SELECT e.*", "SELECT e.*, r.status AS reg_status, r.ticket_code, r.amount_paid, r.registered_at, "
                             "r.added_by_club, r.registration_id")
        + "JOIN registration r ON r.event_id = e.event_id WHERE r.user_id = ? ORDER BY e.event_date DESC, e.start_time",
        (user["user_id"],)))
    return jsonify(registrations=[decorate(e) for e in regs])


@bp.post("/events/<int:event_id>/register")
@login_required("student")
def register(user, event_id):
    db = get_db()
    ev = get_event(event_id, user)
    if ev["status"] != "scheduled":
        fail("This event was cancelled by the club.")
    if ev["is_past"]:
        fail("This event has already happened.")
    if ev["my_status"] in ("registered", "attended"):
        fail("You are already registered for this event.", 409)
    if ev["my_status"] == "removed":
        fail("The organising club removed you from this event. Contact them to be added back.", 403)
    if ev["seats_left"] <= 0:
        fail("Sorry, this event is sold out.", 409)
    if user["wallet"] < ev["price"]:
        fail(f"Not enough balance. You need ₹{ev['price'] - user['wallet']} more in your wallet.", 402)
    now = now_iso()
    with db:
        db.execute("UPDATE app_user SET wallet = wallet - ? WHERE user_id = ?", (ev["price"], user["user_id"]))
        if ev["my_status"] == "cancelled":
            db.execute("UPDATE registration SET status='registered', amount_paid=?, registered_at=?, added_by_club=0 "
                       "WHERE user_id=? AND event_id=?", (ev["price"], now, user["user_id"], event_id))
        else:
            db.execute("INSERT INTO registration (user_id, event_id, status, amount_paid, ticket_code, registered_at) "
                       "VALUES (?,?,?,?,?,?)", (user["user_id"], event_id, "registered", ev["price"],
                                               ticket(user["user_id"], event_id), now))
        if ev["price"]:
            db.execute("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                       (user["user_id"], event_id, "payment", -ev["price"], "Registration", now))
        notify(db, user["user_id"], "registered", f"You're in for {ev['title']} on {ev['event_date']}. Ticket {ticket(user['user_id'], event_id)}.")
    return jsonify(event=get_event(event_id, current_user()), wallet=current_user()["wallet"])


@bp.post("/events/<int:event_id>/cancel")
@login_required("student")
def cancel(user, event_id):
    db = get_db()
    ev = get_event(event_id, user)
    if ev["my_status"] != "registered":
        fail("You are not registered for this event.")
    if ev["is_past"]:
        fail("You can't cancel after the event date.")
    reg = row(db.execute("SELECT amount_paid FROM registration WHERE user_id=? AND event_id=?", (user["user_id"], event_id)))
    refund = reg["amount_paid"]
    now = now_iso()
    with db:
        db.execute("UPDATE registration SET status='cancelled', amount_paid=0 WHERE user_id=? AND event_id=?",
                   (user["user_id"], event_id))
        if refund:
            db.execute("UPDATE app_user SET wallet = wallet + ? WHERE user_id = ?", (refund, user["user_id"]))
            db.execute("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                       (user["user_id"], event_id, "refund", refund, "Refund: you cancelled", now))
    return jsonify(event=get_event(event_id, current_user()), wallet=current_user()["wallet"], refunded=refund)


@bp.get("/student/wallet")
@login_required("student")
def wallet(user):
    txns = rows(get_db().execute(
        "SELECT t.*, e.title AS event_title FROM wallet_txn t LEFT JOIN event e USING (event_id) "
        "WHERE t.user_id = ? ORDER BY t.created_at DESC, t.txn_id DESC", (user["user_id"],)))
    added = sum(t["amount"] for t in txns if t["kind"] == "topup")
    spent = -sum(t["amount"] for t in txns if t["kind"] in ("payment", "refund"))
    return jsonify(balance=user["wallet"], transactions=txns, added=added, spent=spent)


@bp.post("/student/wallet/topup")
@login_required("student")
def topup(user):
    try:
        amount = int(body().get("amount", 0))
    except (TypeError, ValueError):
        fail("Enter a whole number of rupees.")
    if amount < 50 or amount > TOPUP_LIMIT:
        fail(f"Add between ₹50 and ₹{TOPUP_LIMIT:,} at a time.")
    db = get_db()
    with db:
        db.execute("UPDATE app_user SET wallet = wallet + ? WHERE user_id = ?", (amount, user["user_id"]))
        db.execute("INSERT INTO wallet_txn (user_id, kind, amount, note, created_at) VALUES (?,?,?,?,?)",
                   (user["user_id"], "topup", amount, "Added via UPI (demo)", now_iso()))
    return wallet.__wrapped__(current_user())


@bp.get("/student/profile")
@login_required("student")
def profile(user):
    db = get_db()
    uid = user["user_id"]
    ach = rows(db.execute(
        "SELECT a.*, e.category, e.event_date, c.name AS club_name, c.color AS club_color FROM achievement a "
        "LEFT JOIN event e USING (event_id) LEFT JOIN club c ON c.club_id = e.club_id "
        "WHERE a.user_id = ? ORDER BY a.awarded_at DESC", (uid,)))
    history = rows(db.execute(
        "SELECT e.category, COUNT(*) AS n FROM registration r JOIN event e USING (event_id) "
        "WHERE r.user_id = ? AND r.status IN ('registered','attended') GROUP BY e.category ORDER BY n DESC", (uid,)))
    past = rows(db.execute(
        EVENT_SELECT.replace("SELECT e.*", "SELECT e.*, r.status AS reg_status")
        + "JOIN registration r ON r.event_id = e.event_id WHERE r.user_id = ? AND r.status = 'attended' "
        "ORDER BY e.event_date DESC", (uid,)))
    clubs = rows(db.execute(
        "SELECT c.name, c.slug, c.color, COUNT(*) AS n FROM registration r JOIN event e USING (event_id) "
        "JOIN club c ON c.club_id = e.club_id WHERE r.user_id = ? AND r.status = 'attended' GROUP BY c.club_id ORDER BY n DESC",
        (uid,)))
    return jsonify(user=public_user(user), achievements=ach, history=history, attended=past, clubs=clubs,
                   all_interests=CATEGORIES)


@bp.put("/student/profile")
@login_required("student")
def update_profile(user):
    interests = body().get("interests", [])
    if not isinstance(interests, list) or any(i not in CATEGORIES for i in interests):
        fail("Pick interests from the list.")
    db = get_db()
    with db:
        db.execute("UPDATE app_user SET interests = ? WHERE user_id = ?", (",".join(dict.fromkeys(interests)), user["user_id"]))
    return profile.__wrapped__(current_user())


@bp.post("/student/notifications/read")
@login_required("student")
def read_notifications(user):
    db = get_db()
    with db:
        db.execute("UPDATE notification SET read_at = ? WHERE user_id = ? AND read_at IS NULL", (now_iso(), user["user_id"]))
    return jsonify(ok=True)


# ---------- club ----------

def own_event(user, event_id):
    ev = get_event(event_id)
    if ev["club_id"] != user["club_id"]:
        fail("You can only manage your own club's events.", 403)
    return ev


EVENT_FIELDS = ("title", "category", "tagline", "description", "event_date", "start_time", "end_time", "venue",
                "price", "capacity", "team_size")


def validate_event(data, partial=False, existing=None):
    out = {}
    for f in EVENT_FIELDS:
        if f in data:
            out[f] = data[f]
        elif not partial:
            if f in ("tagline", "team_size"):
                out[f] = "" if f == "tagline" else "Solo"
            else:
                fail(f"Missing {f.replace('_', ' ')}.")
    for f in ("title", "description", "venue"):
        if f in out and not str(out[f]).strip():
            fail(f"{f.title()} can't be empty.")
    if "category" in out and out["category"] not in CATEGORIES:
        fail("Pick a category from the list.")
    for f in ("price", "capacity"):
        if f in out:
            try:
                out[f] = int(out[f])
            except (TypeError, ValueError):
                fail(f"{f.title()} must be a whole number.")
    if out.get("price", 0) < 0:
        fail("Price can't be negative.")
    if "capacity" in out and out["capacity"] < 1:
        fail("Capacity must be at least 1.")
    merged = {**(existing or {}), **out}
    try:
        d = date.fromisoformat(merged["event_date"])
        datetime.strptime(merged["start_time"], "%H:%M")
        datetime.strptime(merged["end_time"], "%H:%M")
    except (KeyError, ValueError, TypeError):
        fail("Use a valid date (YYYY-MM-DD) and times (HH:MM).")
    if merged["end_time"] <= merged["start_time"]:
        fail("End time must be after the start time.")
    if ("event_date" in out or "start_time" in out) and d < today():
        fail("The event date can't be in the past.")
    if existing and "capacity" in out and out["capacity"] < existing["taken"]:
        fail(f"{existing['taken']} people are already registered. Remove some before lowering capacity below that.")
    return out


@bp.get("/club/dashboard")
@login_required("club")
def club_dashboard(user):
    db = get_db()
    cid = user["club_id"]
    t = today().isoformat()
    evs = [decorate(e) for e in rows(db.execute(EVENT_SELECT + "WHERE e.club_id = ? ORDER BY e.event_date", (cid,)))]
    per_event = {r["event_id"]: r["revenue"] for r in db.execute(
        "SELECT e.event_id, COALESCE(-SUM(t.amount),0) AS revenue FROM event e LEFT JOIN wallet_txn t "
        "ON t.event_id = e.event_id AND t.kind IN ('payment','refund') WHERE e.club_id = ? GROUP BY e.event_id", (cid,))}
    for e in evs:
        e["revenue"] = per_event.get(e["event_id"], 0)
    monthly = rows(db.execute(
        "SELECT substr(t.created_at,1,7) AS month, -SUM(t.amount) AS revenue FROM wallet_txn t JOIN event e USING (event_id) "
        "WHERE e.club_id = ? AND t.kind IN ('payment','refund') GROUP BY month ORDER BY month", (cid,)))
    leaderboard = club_revenue(db)
    rank = next((i + 1 for i, c in enumerate(leaderboard) if c["club_id"] == cid), None)
    recent = rows(db.execute(
        "SELECT r.registered_at, r.status, u.name, u.login, e.title FROM registration r JOIN app_user u USING (user_id) "
        "JOIN event e USING (event_id) WHERE e.club_id = ? ORDER BY r.registered_at DESC LIMIT 8", (cid,)))
    upcoming = [e for e in evs if e["event_date"] >= t and e["status"] == "scheduled"]
    return jsonify(
        club=row(db.execute("SELECT * FROM club WHERE club_id = ?", (cid,))),
        stats={
            "revenue": sum(per_event.values()),
            "events": len(evs),
            "upcoming": len(upcoming),
            "registrations": sum(e["taken"] for e in evs),
            "fill_rate": round(100 * sum(e["taken"] for e in upcoming) / max(sum(e["capacity"] for e in upcoming), 1)),
            "rank": rank,
        },
        events=evs, monthly=monthly, leaderboard=leaderboard, recent=recent,
    )


@bp.get("/club/revenue")
@login_required("club")
def revenue(user):
    return jsonify(leaderboard=club_revenue(get_db()))


@bp.post("/club/events")
@login_required("club")
def create_event(user):
    data = validate_event(body())
    db = get_db()
    with db:
        cur = db.execute(
            "INSERT INTO event (club_id, title, category, tagline, description, event_date, start_time, end_time, venue, price, "
            "capacity, team_size, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (user["club_id"], *[data[f] for f in EVENT_FIELDS], now_iso()))
    return jsonify(event=get_event(cur.lastrowid)), 201


@bp.put("/club/events/<int:event_id>")
@login_required("club")
def update_event(user, event_id):
    ev = own_event(user, event_id)
    if ev["status"] == "cancelled":
        fail("This event is cancelled and can't be edited.")
    data = validate_event(body(), partial=True, existing=ev)
    if not data:
        return jsonify(event=ev)
    db = get_db()
    with db:
        db.execute("UPDATE event SET " + ", ".join(f"{k} = ?" for k in data) + " WHERE event_id = ?",
                   (*data.values(), event_id))
        moved = [k for k in ("event_date", "start_time", "end_time", "venue") if k in data and data[k] != ev[k]]
        if moved:
            new = {**ev, **data}
            msg = (f"{ev['title']} has moved: now {new['event_date']}, {new['start_time']}–{new['end_time']} "
                   f"at {new['venue']}.")
            for r in db.execute("SELECT user_id FROM registration WHERE event_id = ? AND status = 'registered'", (event_id,)):
                notify(db, r["user_id"], "rescheduled", msg)
    return jsonify(event=get_event(event_id), notified=bool(moved))


@bp.post("/club/events/<int:event_id>/cancel")
@login_required("club")
def cancel_event(user, event_id):
    ev = own_event(user, event_id)
    if ev["status"] == "cancelled":
        fail("Already cancelled.")
    db = get_db()
    now = now_iso()
    refunded = 0
    with db:
        db.execute("UPDATE event SET status = 'cancelled' WHERE event_id = ?", (event_id,))
        for r in rows(db.execute("SELECT user_id, amount_paid FROM registration WHERE event_id = ? AND status = 'registered'",
                                 (event_id,))):
            if r["amount_paid"]:
                db.execute("UPDATE app_user SET wallet = wallet + ? WHERE user_id = ?", (r["amount_paid"], r["user_id"]))
                db.execute("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                           (r["user_id"], event_id, "refund", r["amount_paid"], "Refund: event cancelled", now))
                refunded += r["amount_paid"]
            notify(db, r["user_id"], "cancelled", f"{ev['title']} was cancelled by {ev['club_name']}. Any fee has been refunded.")
        db.execute("UPDATE registration SET amount_paid = 0 WHERE event_id = ? AND status = 'registered'", (event_id,))
    return jsonify(event=get_event(event_id), refunded=refunded)


@bp.get("/club/events/<int:event_id>/participants")
@login_required("club")
def participants(user, event_id):
    ev = own_event(user, event_id)
    people = rows(get_db().execute(
        "SELECT r.registration_id, r.status, r.amount_paid, r.registered_at, r.added_by_club, r.ticket_code, "
        "u.user_id, u.login, u.name, u.programme, u.year, u.hostel, a.rank "
        "FROM registration r JOIN app_user u USING (user_id) "
        "LEFT JOIN achievement a ON a.user_id = r.user_id AND a.event_id = r.event_id "
        "WHERE r.event_id = ? ORDER BY CASE r.status WHEN 'attended' THEN 0 WHEN 'registered' THEN 1 ELSE 2 END, r.registered_at",
        (event_id,)))
    rev = get_db().execute("SELECT COALESCE(-SUM(amount),0) FROM wallet_txn WHERE event_id = ? AND kind IN ('payment','refund')",
                           (event_id,)).fetchone()[0]
    ev["revenue"] = rev
    return jsonify(event=ev, participants=people, ranks=RANKS)


@bp.get("/club/students")
@login_required("club")
def search_students(user):
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify(students=[])
    return jsonify(students=rows(get_db().execute(
        "SELECT user_id, login, name, programme, year FROM app_user WHERE role = 'student' AND (login LIKE ? OR name LIKE ?) "
        "ORDER BY name LIMIT 8", (f"%{q}%", f"%{q}%"))))


@bp.post("/club/events/<int:event_id>/participants")
@login_required("club")
def add_participant(user, event_id):
    ev = own_event(user, event_id)
    data = body()
    db = get_db()
    st = row(db.execute("SELECT user_id, name, wallet FROM app_user WHERE login = ? COLLATE NOCASE AND role = 'student'",
                        (str(data.get("login", "")).strip(),)))
    if not st:
        fail("No student with that registration number.", 404)
    if ev["status"] != "scheduled":
        fail("This event is cancelled.")
    existing = row(db.execute("SELECT status FROM registration WHERE user_id = ? AND event_id = ?", (st["user_id"], event_id)))
    if existing and existing["status"] in ("registered", "attended"):
        fail(f"{st['name']} is already on the list.", 409)
    if ev["seats_left"] <= 0:
        fail("The event is full. Raise the capacity first.", 409)
    charge = bool(data.get("charge")) and ev["price"] > 0
    if charge and st["wallet"] < ev["price"]:
        fail(f"{st['name']} doesn't have enough wallet balance. Add them as complimentary instead.", 402)
    amount = ev["price"] if charge else 0
    now = now_iso()
    with db:
        if existing:
            db.execute("UPDATE registration SET status='registered', amount_paid=?, added_by_club=1, registered_at=? "
                       "WHERE user_id=? AND event_id=?", (amount, now, st["user_id"], event_id))
        else:
            db.execute("INSERT INTO registration (user_id, event_id, status, amount_paid, added_by_club, ticket_code, registered_at) "
                       "VALUES (?,?,?,?,1,?,?)", (st["user_id"], event_id, "registered", amount, ticket(st["user_id"], event_id), now))
        if charge:
            db.execute("UPDATE app_user SET wallet = wallet - ? WHERE user_id = ?", (amount, st["user_id"]))
            db.execute("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                       (st["user_id"], event_id, "payment", -amount, f"Added by {ev['club_name']}", now))
        notify(db, st["user_id"], "added", f"{ev['club_name']} added you to {ev['title']}" + (" (complimentary)." if not charge else "."))
    return participants.__wrapped__(user, event_id), 201


@bp.delete("/club/events/<int:event_id>/participants/<int:registration_id>")
@login_required("club")
def remove_participant(user, event_id, registration_id):
    ev = own_event(user, event_id)
    db = get_db()
    reg = row(db.execute("SELECT * FROM registration WHERE registration_id = ? AND event_id = ?", (registration_id, event_id)))
    if not reg or reg["status"] != "registered":
        fail("Only people who are currently registered can be removed.")
    refund = reg["amount_paid"] if (request.get_json(silent=True) or {}).get("refund", True) else 0
    now = now_iso()
    with db:
        db.execute("UPDATE registration SET status = 'removed', amount_paid = 0 WHERE registration_id = ?", (registration_id,))
        if refund:
            db.execute("UPDATE app_user SET wallet = wallet + ? WHERE user_id = ?", (refund, reg["user_id"]))
            db.execute("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                       (reg["user_id"], event_id, "refund", refund, f"Refund: removed by {ev['club_name']}", now))
        notify(db, reg["user_id"], "removed", f"{ev['club_name']} removed you from {ev['title']}."
               + (f" ₹{refund} was refunded to your wallet." if refund else ""))
    return participants.__wrapped__(user, event_id)


@bp.post("/club/events/<int:event_id>/participants/<int:registration_id>/attendance")
@login_required("club")
def attendance(user, event_id, registration_id):
    own_event(user, event_id)
    present = bool(body().get("present", True))
    db = get_db()
    reg = row(db.execute("SELECT status FROM registration WHERE registration_id = ? AND event_id = ?", (registration_id, event_id)))
    if not reg or reg["status"] not in ("registered", "attended"):
        fail("Only registered people can be checked in.")
    with db:
        db.execute("UPDATE registration SET status = ? WHERE registration_id = ?",
                   ("attended" if present else "registered", registration_id))
    return participants.__wrapped__(user, event_id)


@bp.post("/club/events/<int:event_id>/participants/<int:registration_id>/award")
@login_required("club")
def award(user, event_id, registration_id):
    ev = own_event(user, event_id)
    rank = body().get("rank")
    if rank not in RANKS:
        fail("Pick a result from the list.")
    db = get_db()
    reg = row(db.execute("SELECT user_id, status FROM registration WHERE registration_id = ? AND event_id = ?",
                         (registration_id, event_id)))
    if not reg or reg["status"] != "attended":
        fail("Check the person in before giving a result.")
    with db:
        db.execute("INSERT INTO achievement (user_id, event_id, title, rank, awarded_at) VALUES (?,?,?,?,?) "
                   "ON CONFLICT (user_id, event_id) DO UPDATE SET rank = excluded.rank, title = excluded.title",
                   (reg["user_id"], event_id, f"{rank}, {ev['title']}", rank, now_iso()))
        notify(db, reg["user_id"], "achievement", f"New achievement: {rank} at {ev['title']}.")
    return participants.__wrapped__(user, event_id)
