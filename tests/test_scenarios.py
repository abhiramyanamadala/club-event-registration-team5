"""Functional tests for scenarios S1-S10 (week8-baseline, original requirements)."""
from datetime import datetime

from clubevents.db import get_db
from conftest import create_event, login


def status_of(app, reg_no, event_id=1):
    with app.app_context():
        row = get_db().execute(
            "SELECT r.status FROM registration r JOIN student s ON s.student_id = r.student_id"
            " WHERE s.register_no = ? AND r.event_id = ?", (reg_no, event_id)).fetchone()
        return row["status"] if row else None


def test_s1_create_event_appears_in_upcoming_list(client):          # S1, FR1
    resp = create_event(client)
    assert resp.status_code == 302
    login(client, "S1")
    page = client.get("/").get_data(as_text=True)
    assert "Git Workshop" in page and "Lab 101" in page


def test_s1_student_cannot_create_event(client):                   # S1, FR1
    login(client, "S1")
    assert client.get("/coordinator/events/new").status_code == 403


def test_s1_event_validation(client):                              # FR1
    resp = create_event(client, end="09:00")
    assert resp.status_code == 200 and "end time must be after" in resp.get_data(as_text=True)
    resp = create_event(client, date="2027-01-01")
    assert "must start in the future" in resp.get_data(as_text=True)


def test_s2_register_and_appear_in_coordinator_list(client, app):  # S2, FR2, FR4
    create_event(client)
    login(client, "S1")
    resp = client.post("/events/1/register", follow_redirects=True)
    assert "You are registered" in resp.get_data(as_text=True)
    login(client, "COORDA")
    assert "Student One" in client.get("/coordinator/events/1").get_data(as_text=True)
    assert status_of(app, "S1") == "registered"


def test_s3_register_twice_refused(client, app):                    # S3, FR2, NFR2
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    resp = client.post("/events/1/register", follow_redirects=True)
    assert "already registered" in resp.get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM registration").fetchone()[0] == 1


def test_s4_cancel_before_start_leaves_list(client, app):           # S4, FR3
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    resp = client.post("/events/1/cancel", follow_redirects=True)
    assert "has been cancelled" in resp.get_data(as_text=True)
    assert status_of(app, "S1") == "cancelled"
    login(client, "COORDA")
    assert "Student One" not in client.get("/coordinator/events/1").get_data(as_text=True)


def test_s5_late_cancel_refused(client, app, clock):                # S5, FR3
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    clock.value = datetime(2027, 1, 12, 10, 0, 0)  # event has started
    resp = client.post("/events/1/cancel", follow_redirects=True)
    assert "Cancellation refused" in resp.get_data(as_text=True)
    assert status_of(app, "S1") == "registered"


def test_s6_register_for_ended_event_refused(client, app, clock):    # S6, FR2
    create_event(client)
    clock.value = datetime(2027, 1, 12, 12, 0, 0)  # event has ended
    login(client, "S1")
    resp = client.post("/events/1/register", follow_redirects=True)
    assert "has already ended" in resp.get_data(as_text=True)
    assert status_of(app, "S1") is None
    assert "Git Workshop" not in client.get("/").get_data(as_text=True)


def test_s7_reminder_one_day_before(client, app, clock):            # S7, FR6
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    clock.value = datetime(2027, 1, 11, 9, 0, 0)   # 25 hours before: not yet
    assert "Reminder:" not in client.get("/my-registrations").get_data(as_text=True)
    clock.value = datetime(2027, 1, 11, 10, 0, 0)  # exactly one day before
    assert "Reminder:" in client.get("/my-registrations").get_data(as_text=True)
    with app.app_context():
        assert get_db().execute("SELECT reminder_sent_at FROM registration").fetchone()[0] == "2027-01-11 10:00:00"


def test_s7_no_reminder_for_cancelled(client, app, clock):          # S7, FR6
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    client.post("/events/1/cancel")
    clock.value = datetime(2027, 1, 11, 11, 0, 0)
    assert "Reminder:" not in client.get("/my-registrations").get_data(as_text=True)


def test_s8_attendance_and_no_show(client, app, clock):             # S8, FR5
    create_event(client)
    for s in ("S1", "S2"):
        login(client, s)
        client.post("/events/1/register")
    clock.value = datetime(2027, 1, 12, 10, 5, 0)
    login(client, "COORDA")
    client.post("/coordinator/events/1/attend/1")
    assert status_of(app, "S1") == "attended"
    assert status_of(app, "S2") == "registered"
    clock.value = datetime(2027, 1, 12, 12, 0, 0)  # event ends
    client.get("/coordinator")
    assert status_of(app, "S2") == "no_show"
    assert status_of(app, "S1") == "attended"


def test_s8_other_coordinator_cannot_mark(client, app, clock):       # S8, NFR4
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    login(client, "COORDB")
    assert client.post("/coordinator/events/1/attend/1").status_code == 403
    assert status_of(app, "S1") == "registered"


def test_s9_download_list(client):                                  # S9, FR4
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    login(client, "COORDA")
    resp = client.get("/coordinator/events/1/participants.csv")
    assert resp.status_code == 200 and resp.mimetype == "text/csv"
    body = resp.get_data(as_text=True)
    assert "Register number,Name,Status" in body and "S1,Student One,Registered" in body


def test_s9_other_club_coordinator_denied(client):                  # S9, NFR4
    create_event(client)
    login(client, "COORDB")
    assert client.get("/coordinator/events/1").status_code == 403
    assert client.get("/coordinator/events/1/participants.csv").status_code == 403
    assert client.get("/coordinator/events/1/report").status_code == 403
    login(client, "S1")
    assert client.get("/coordinator/events/1/participants.csv").status_code == 403


def test_s10_event_report(client, clock):                           # S10, FR7
    create_event(client)
    for s in ("S1", "S2"):
        login(client, s)
        client.post("/events/1/register")
    clock.value = datetime(2027, 1, 12, 10, 5, 0)
    login(client, "COORDA")
    client.post("/coordinator/events/1/attend/1")
    clock.value = datetime(2027, 1, 12, 13, 0, 0)
    page = client.get("/coordinator/events/1/report").get_data(as_text=True)
    assert 'id="count-attended">1<' in page and 'id="count-no_show">1<' in page
    assert 'id="count-total">2<' in page
    reports = client.get("/coordinator/reports").get_data(as_text=True)
    assert "Git Workshop" in reports


def test_login_required(client):
    assert client.get("/").status_code == 302
    assert client.get("/coordinator/events/1/participants.csv").status_code == 302


def test_api_events(client):                                        # FR2, NFR3 endpoint
    create_event(client)
    data = client.get("/api/events").get_json()
    assert data[0]["title"] == "Git Workshop"
