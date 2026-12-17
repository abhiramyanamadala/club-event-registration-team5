"""CR1 (Week 8 change request): seat limit with a waiting list that fills cancelled seats.
These run together with tests/test_scenarios.py, which act as regression tests for S1-S10."""
from datetime import datetime

from werkzeug.security import generate_password_hash

from clubevents.db import get_db
from conftest import PASSWORD, create_event, login


def add_students(app, *reg_nos):
    with app.app_context():
        db = get_db()
        for r in reg_nos:
            db.execute("INSERT INTO student (register_no, name, password_hash) VALUES (?, ?, ?)",
                       (r, "Student " + r, generate_password_hash(PASSWORD)))
        db.commit()


def statuses(app):
    with app.app_context():
        return {r["register_no"]: r["status"] for r in get_db().execute(
            "SELECT s.register_no, r.status FROM registration r JOIN student s USING (student_id)")}


def register(client, reg_no, clock=None, minute=0):
    if clock:
        clock.value = datetime(2027, 1, 10, 9, minute, 0)
    login(client, reg_no)
    return client.post("/events/1/register", follow_redirects=True).get_data(as_text=True)


def test_cr1_seat_limit_required(client):
    resp = create_event(client, seats="")
    assert "Seat limit" in resp.get_data(as_text=True)
    resp = create_event(client, seats="0")
    assert "at least 1" in resp.get_data(as_text=True)


def test_cr1_full_event_puts_student_on_waiting_list(client, app, clock):
    add_students(app, "S3")
    create_event(client, seats="1")
    assert "You are registered" in register(client, "S1", clock, 1)
    page = register(client, "S2", clock, 2)
    assert "number 1 on the waiting list" in page
    page = register(client, "S3", clock, 3)
    assert "number 2 on the waiting list" in page
    assert statuses(app) == {"S1": "registered", "S2": "waitlisted", "S3": "waitlisted"}


def test_cr1_cancelled_seat_goes_to_first_on_waiting_list(client, app, clock):
    add_students(app, "S3")
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    register(client, "S3", clock, 3)
    login(client, "S1")
    client.post("/events/1/cancel")
    assert statuses(app) == {"S1": "cancelled", "S2": "registered", "S3": "waitlisted"}
    login(client, "S2")
    assert "A seat became free" in client.get("/my-registrations").get_data(as_text=True)
    login(client, "S3")
    assert "position 1" in client.get("/my-registrations").get_data(as_text=True)


def test_cr1_waitlisted_student_can_leave_without_freeing_a_seat(client, app, clock):
    add_students(app, "S3")
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    register(client, "S3", clock, 3)
    login(client, "S2")
    client.post("/events/1/cancel")
    assert statuses(app) == {"S1": "registered", "S2": "cancelled", "S3": "waitlisted"}


def test_cr1_no_promotion_after_start(client, app, clock):
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    clock.value = datetime(2027, 1, 12, 10, 1, 0)
    login(client, "S1")
    page = client.post("/events/1/cancel", follow_redirects=True).get_data(as_text=True)
    assert "Cancellation refused" in page  # S5 still holds
    assert statuses(app) == {"S1": "registered", "S2": "waitlisted"}


def test_cr1_full_and_started_refused(client, app, clock):
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    clock.value = datetime(2027, 1, 12, 10, 30, 0)
    login(client, "S2")
    page = client.post("/events/1/register", follow_redirects=True).get_data(as_text=True)
    assert "full and has already started" in page


def test_cr1_waitlisted_gets_no_reminder_and_no_no_show(client, app, clock):
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    clock.value = datetime(2027, 1, 11, 11, 0, 0)
    login(client, "S2")
    assert "Reminder:" not in client.get("/my-registrations").get_data(as_text=True)
    clock.value = datetime(2027, 1, 12, 13, 0, 0)
    client.get("/")
    assert statuses(app) == {"S1": "no_show", "S2": "waitlisted"}


def test_cr1_coordinator_sees_waiting_list_and_others_do_not(client, app, clock):
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    login(client, "COORDA")
    page = client.get("/coordinator/events/1").get_data(as_text=True)
    assert 'id="waitlist"' in page and "Student Two" in page
    csv = client.get("/coordinator/events/1/participants.csv").get_data(as_text=True)
    assert "S2,Student Two,Waitlisted" in csv and csv.strip().endswith(",1")
    report = client.get("/coordinator/events/1/report").get_data(as_text=True)
    assert 'id="count-waitlisted">1<' in report
    login(client, "COORDB")
    assert client.get("/coordinator/events/1").status_code == 403  # NFR4 unchanged


def test_cr1_cannot_mark_waitlisted_as_attended(client, app, clock):
    create_event(client, seats="1")
    register(client, "S1", clock, 1)
    register(client, "S2", clock, 2)
    clock.value = datetime(2027, 1, 12, 10, 5, 0)
    login(client, "COORDA")
    page = client.post("/coordinator/events/1/attend/2", follow_redirects=True).get_data(as_text=True)
    assert "Only a registered student" in page


def test_cr1_api_shows_free_seats(client, clock):
    create_event(client, seats="2")
    register(client, "S1", clock, 1)
    data = client.get("/api/events").get_json()
    assert data[0]["seat_limit"] == 2 and data[0]["seats_free"] == 1
