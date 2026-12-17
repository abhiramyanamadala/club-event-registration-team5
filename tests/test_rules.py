"""Unit tests for the Registration state rules and NFR2 at the database level."""
import sqlite3

import pytest

from clubevents import services as svc
from clubevents.db import get_db
from conftest import create_event, login


def test_db_unique_constraint_blocks_duplicate(app, client):        # NFR2
    create_event(client)
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO registration (student_id, event_id, registered_at) VALUES (3, 1, 'x')")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO registration (student_id, event_id, registered_at) VALUES (3, 1, 'y')")


def test_status_check_constraint(app, client):
    create_event(client)
    with app.app_context():
        with pytest.raises(sqlite3.IntegrityError):
            get_db().execute("INSERT INTO registration (student_id, event_id, status, registered_at)"
                             " VALUES (3, 1, 'waiting', 'x')")


def test_cancelled_is_final(app, client):                           # state rules
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    client.post("/events/1/cancel")
    resp = client.post("/events/1/register", follow_redirects=True)
    assert "already registered" in resp.get_data(as_text=True)


def test_cannot_mark_cancelled_as_attended(app, client):
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    client.post("/events/1/cancel")
    with app.test_request_context():
        coord = get_db().execute("SELECT * FROM student WHERE register_no='COORDA'").fetchone()
        with pytest.raises(svc.RuleError):
            svc.mark_attended(coord, 1, 1)


def test_reminder_sent_once(app, client, clock):                    # FR6
    from datetime import datetime
    create_event(client)
    login(client, "S1")
    client.post("/events/1/register")
    clock.value = datetime(2027, 1, 11, 12, 0, 0)
    with app.test_request_context():
        assert len(svc.send_reminders()) == 1
        assert len(svc.send_reminders()) == 0
