-- Club Event Registration (P5), Team 5
-- SQLite schema used by the working slice (post-week8-waitlist: original requirements + CR1 seat limit and waiting list).
-- Entities: Student, Club, Event, Registration.

DROP TABLE IF EXISTS registration;
DROP TABLE IF EXISTS event;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS club;

CREATE TABLE club (
    club_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL UNIQUE
);

-- A student who coordinates a club has coordinator_of_club_id set (S9, NFR4).
CREATE TABLE student (
    student_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    register_no            TEXT    NOT NULL UNIQUE,
    name                   TEXT    NOT NULL,
    password_hash          TEXT    NOT NULL,
    coordinator_of_club_id INTEGER NULL REFERENCES club (club_id)
);

-- FR1: title, date, time, venue, description. end_time is needed for S5, S6 and S8.
CREATE TABLE event (
    event_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    club_id      INTEGER NOT NULL REFERENCES club (club_id),
    title        TEXT    NOT NULL,
    event_date   TEXT    NOT NULL,          -- YYYY-MM-DD
    start_time   TEXT    NOT NULL,          -- HH:MM
    end_time     TEXT    NOT NULL,          -- HH:MM
    venue        TEXT    NOT NULL,
    description  TEXT    NOT NULL,
    seat_limit   INTEGER NOT NULL CHECK (seat_limit > 0),   -- CR1
    created_at   TEXT    NOT NULL
);

-- Registration states: registered, attended, cancelled, no_show, and (CR1) waitlisted.
-- Waiting-list order is registered_at, then registration_id (first come, first served).
-- UNIQUE (student_id, event_id) enforces NFR2 at the database level.
CREATE TABLE registration (
    registration_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id        INTEGER NOT NULL REFERENCES student (student_id),
    event_id          INTEGER NOT NULL REFERENCES event (event_id),
    status            TEXT    NOT NULL DEFAULT 'registered'
                      CHECK (status IN ('registered', 'attended', 'cancelled', 'no_show', 'waitlisted')),
    registered_at     TEXT    NOT NULL,
    status_changed_at TEXT    NULL,
    reminder_sent_at  TEXT    NULL,
    promoted_at       TEXT    NULL,             -- CR1: when a waiting-list entry got a seat
    UNIQUE (student_id, event_id)
);

CREATE INDEX idx_event_date ON event (event_date, start_time);
CREATE INDEX idx_registration_event ON registration (event_id, status);
