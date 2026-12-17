"""Shared test fixtures. The clock is controllable so time-based rules (S5-S8) can be tested."""
from datetime import datetime

import pytest
from werkzeug.security import generate_password_hash

from clubevents import create_app
from clubevents.db import get_db, init_db

PASSWORD = "test-pass"
START_NOW = datetime(2027, 1, 10, 9, 0, 0)


class Clock:
    def __init__(self, value):
        self.value = value

    def __call__(self):
        return self.value


@pytest.fixture
def clock():
    return Clock(START_NOW)


@pytest.fixture
def app(tmp_path, clock):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"),
                      "CLOCK": clock, "CSRF_ENABLED": False, "SECRET_KEY": "test"})
    with app.app_context():
        init_db()
        db = get_db()
        db.execute("INSERT INTO club (name) VALUES ('Club A'), ('Club B')")
        pw = generate_password_hash(PASSWORD)
        for reg_no, name, club in [("COORDA", "Coordinator A", 1), ("COORDB", "Coordinator B", 2),
                                   ("S1", "Student One", None), ("S2", "Student Two", None)]:
            db.execute("INSERT INTO student (register_no, name, password_hash, coordinator_of_club_id)"
                       " VALUES (?, ?, ?, ?)", (reg_no, name, pw, club))
        db.commit()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, reg_no):
    client.post("/logout")
    return client.post("/login", data={"register_no": reg_no, "password": PASSWORD})


def create_event(client, title="Git Workshop", date="2027-01-12", start="10:00", end="12:00", seats="50"):
    login(client, "COORDA")
    return client.post("/coordinator/events/new", data={
        "title": title, "event_date": date, "start_time": start, "end_time": end,
        "venue": "Lab 101", "description": "Hands-on session.", "seat_limit": seats})
