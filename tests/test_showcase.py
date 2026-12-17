"""API tests for the showcase site (VIT EventHub, showcase-website branch)."""
import pytest

from showcase import create_app, seed


@pytest.fixture(scope="module")
def eh_app(tmp_path_factory):
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "TODAY": "2026-12-17",
                      "DATABASE": str(tmp_path_factory.mktemp("eh") / "eh.sqlite")})
    seed.run(app)
    return app


def login(app, who, role):
    c = app.test_client()
    r = c.post("/api/auth/login", json={"login": who, "password": seed.PASSWORD, "role": role})
    assert r.status_code == 200, r.json
    return c


def event_id(c, title):
    return next(e["event_id"] for e in c.get("/api/events?when=all").json["events"] if e["title"] == title)


def test_public_pages(eh_app):
    c = eh_app.test_client()
    s = c.get("/api/stats").json
    assert s["clubs"] == 12 and s["events"] > 30
    evs = c.get("/api/events?category=Gaming").json["events"]
    assert evs and all(e["category"] == "Gaming" for e in evs)
    assert all(e["price"] == 0 for e in c.get("/api/events?price=free").json["events"])


def test_wrong_password_and_wrong_portal(eh_app):
    c = eh_app.test_client()
    assert c.post("/api/auth/login", json={"login": "23BCE0001", "password": "nope"}).status_code == 401
    assert c.post("/api/auth/login", json={"login": "coding", "password": seed.PASSWORD, "role": "student"}).status_code == 403


def test_student_cannot_use_club_api(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    assert c.get("/api/club/dashboard").status_code == 403
    assert eh_app.test_client().get("/api/student/dashboard").status_code == 401


def test_writes_must_be_json(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    assert c.post("/api/student/wallet/topup", data={"amount": "500"}).status_code == 415


def test_register_pays_from_wallet_and_cancel_refunds(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    eid = event_id(c, "Survival Showdown")
    before = c.get("/api/student/wallet").json["balance"]
    r = c.post(f"/api/events/{eid}/register", json={})
    assert r.status_code == 200 and r.json["event"]["my_status"] == "registered"
    assert r.json["wallet"] == before - 200
    assert c.post(f"/api/events/{eid}/register", json={}).status_code == 409
    r = c.post(f"/api/events/{eid}/cancel", json={})
    assert r.json["refunded"] == 200 and r.json["wallet"] == before


def test_not_enough_balance(eh_app):
    from showcase.db import get_db
    with eh_app.app_context():
        poor = get_db().execute("SELECT login FROM app_user u WHERE role='student' AND wallet < 100 AND NOT EXISTS (SELECT 1 FROM "
            "registration r JOIN event e USING (event_id) WHERE r.user_id = u.user_id AND e.title = 'Spartans Paintball Arena') LIMIT 1").fetchone()[0]
    c = login(eh_app, poor, "student")
    r = c.post(f"/api/events/{event_id(c, 'Spartans Paintball Arena')}/register", json={})
    assert r.status_code == 402 and "Not enough balance" in r.json["error"]


def test_past_event_refused(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    assert c.post(f"/api/events/{event_id(c, 'Autumn Code Sprint')}/register", json={}).status_code == 400


def test_topup_limits(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    assert c.post("/api/student/wallet/topup", json={"amount": 10}).status_code == 400
    r = c.post("/api/student/wallet/topup", json={"amount": 500})
    assert r.status_code == 200 and r.json["transactions"][0]["kind"] == "topup"


def test_profile_has_achievements_and_interests_update(eh_app):
    c = login(eh_app, "23BCE0001", "student")
    p = c.get("/api/student/profile").json
    assert {a["rank"] for a in p["achievements"]} >= {"Winner", "Runner-up"}
    assert c.put("/api/student/profile", json={"interests": ["Dance", "Nope"]}).status_code == 400
    assert c.put("/api/student/profile", json={"interests": ["Dance", "Music"]}).json["user"]["interests"] == ["Dance", "Music"]


def test_club_create_reschedule_notifies(eh_app):
    club = login(eh_app, "robotics", "club")
    r = club.post("/api/club/events", json={"title": "Drone Race", "category": "Tech", "description": "FPV race",
                                             "event_date": "2027-01-30", "start_time": "10:00", "end_time": "12:00",
                                             "venue": "Outdoor Stadium", "price": 100, "capacity": 2})
    assert r.status_code == 201
    eid = r.json["event"]["event_id"]
    stu = login(eh_app, "23BCE0001", "student")
    assert stu.post(f"/api/events/{eid}/register", json={}).status_code == 200
    r = club.put(f"/api/club/events/{eid}", json={"start_time": "14:00", "end_time": "16:00"})
    assert r.json["notified"] is True
    notes = stu.get("/api/student/dashboard").json["notifications"]
    assert "Drone Race has moved" in notes[0]["message"]
    assert club.put(f"/api/club/events/{eid}", json={"end_time": "09:00"}).status_code == 400
    assert club.put(f"/api/club/events/{eid}", json={"event_date": "2026-01-01"}).status_code == 400


def test_club_add_remove_checkin_award(eh_app):
    club = login(eh_app, "robotics", "club")
    eid = event_id(club, "Robo Sumo")
    # add a student complimentary, then remove with no refund
    r = club.post(f"/api/club/events/{eid}/participants", json={"login": "23BCE0001", "charge": False})
    assert r.status_code == 201
    reg = next(p for p in r.json["participants"] if p["login"] == "23BCE0001")
    assert reg["added_by_club"] == 1 and reg["amount_paid"] == 0
    assert club.post(f"/api/club/events/{eid}/participants", json={"login": "23BCE0001"}).status_code == 409
    r = club.post(f"/api/club/events/{eid}/participants/{reg['registration_id']}/attendance", json={"present": True})
    assert next(p for p in r.json["participants"] if p["login"] == "23BCE0001")["status"] == "attended"
    r = club.post(f"/api/club/events/{eid}/participants/{reg['registration_id']}/award", json={"rank": "Winner"})
    assert next(p for p in r.json["participants"] if p["login"] == "23BCE0001")["rank"] == "Winner"
    # paid registrant removed with refund
    p = next(p for p in r.json["participants"] if p["status"] == "registered" and p["amount_paid"] > 0)
    r = club.delete(f"/api/club/events/{eid}/participants/{p['registration_id']}", json={"refund": True})
    assert next(x for x in r.json["participants"] if x["registration_id"] == p["registration_id"])["status"] == "removed"


def test_club_cannot_touch_other_clubs(eh_app):
    club = login(eh_app, "robotics", "club")
    assert club.get(f"/api/club/events/{event_id(club, 'VGL x VALORANT')}/participants").status_code == 403


def test_cancel_event_refunds_and_revenue(eh_app):
    club = login(eh_app, "dance", "club")
    eid = event_id(club, "Dare2Duet")
    before = club.get("/api/club/dashboard").json["stats"]["revenue"]
    paid = club.get(f"/api/club/events/{eid}/participants").json["event"]["revenue"]
    r = club.post(f"/api/club/events/{eid}/cancel", json={})
    assert r.json["refunded"] == paid
    assert club.get("/api/club/dashboard").json["stats"]["revenue"] == before - paid
    board = club.get("/api/club/revenue").json["leaderboard"]
    assert len(board) == 12 and board == sorted(board, key=lambda c: -c["revenue"])
