-- VIT EventHub (showcase branch). Unofficial student project, mock data only.
DROP TABLE IF EXISTS notification;
DROP TABLE IF EXISTS achievement;
DROP TABLE IF EXISTS wallet_txn;
DROP TABLE IF EXISTS registration;
DROP TABLE IF EXISTS event;
DROP TABLE IF EXISTS app_user;
DROP TABLE IF EXISTS club;

CREATE TABLE club (
    club_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    slug        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL UNIQUE,
    category    TEXT NOT NULL,
    tagline     TEXT NOT NULL,
    color       TEXT NOT NULL,
    founded     INTEGER NOT NULL,
    members     INTEGER NOT NULL
);

-- role: 'student' or 'club' (a club account manages exactly one club)
CREATE TABLE app_user (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    login         TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'club')),
    password_hash TEXT NOT NULL,
    club_id       INTEGER NULL REFERENCES club (club_id),
    programme     TEXT NULL,
    year          INTEGER NULL,
    hostel        TEXT NULL,
    interests     TEXT NOT NULL DEFAULT '',
    wallet        INTEGER NOT NULL DEFAULT 0 CHECK (wallet >= 0),
    joined_at     TEXT NOT NULL
);

CREATE TABLE event (
    event_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    club_id     INTEGER NOT NULL REFERENCES club (club_id),
    title       TEXT NOT NULL,
    category    TEXT NOT NULL,
    tagline     TEXT NOT NULL,
    description TEXT NOT NULL,
    event_date  TEXT NOT NULL,
    start_time  TEXT NOT NULL,
    end_time    TEXT NOT NULL,
    venue       TEXT NOT NULL,
    price       INTEGER NOT NULL CHECK (price >= 0),
    capacity    INTEGER NOT NULL CHECK (capacity > 0),
    team_size   TEXT NOT NULL DEFAULT 'Solo',
    featured    INTEGER NOT NULL DEFAULT 0,
    status      TEXT NOT NULL DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'cancelled')),
    created_at  TEXT NOT NULL
);

-- status: registered, attended, cancelled (by student), removed (by club)
CREATE TABLE registration (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES app_user (user_id),
    event_id        INTEGER NOT NULL REFERENCES event (event_id),
    status          TEXT NOT NULL DEFAULT 'registered'
                    CHECK (status IN ('registered', 'attended', 'cancelled', 'removed')),
    amount_paid     INTEGER NOT NULL DEFAULT 0,
    added_by_club   INTEGER NOT NULL DEFAULT 0,
    ticket_code     TEXT NOT NULL UNIQUE,
    registered_at   TEXT NOT NULL,
    UNIQUE (user_id, event_id)
);

-- amount is from the student's point of view: +topup / +refund, -payment
CREATE TABLE wallet_txn (
    txn_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES app_user (user_id),
    event_id   INTEGER NULL REFERENCES event (event_id),
    kind       TEXT NOT NULL CHECK (kind IN ('topup', 'payment', 'refund')),
    amount     INTEGER NOT NULL,
    note       TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE achievement (
    achievement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES app_user (user_id),
    event_id       INTEGER NULL REFERENCES event (event_id),
    title          TEXT NOT NULL,
    rank           TEXT NOT NULL CHECK (rank IN ('Winner', 'Runner-up', 'Second runner-up', 'Special mention', 'Participant')),
    awarded_at     TEXT NOT NULL,
    UNIQUE (user_id, event_id)
);

CREATE TABLE notification (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES app_user (user_id),
    kind            TEXT NOT NULL,
    message         TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    read_at         TEXT NULL
);

CREATE INDEX idx_event_date ON event (event_date, start_time);
CREATE INDEX idx_reg_event ON registration (event_id, status);
CREATE INDEX idx_txn_event ON wallet_txn (event_id);
