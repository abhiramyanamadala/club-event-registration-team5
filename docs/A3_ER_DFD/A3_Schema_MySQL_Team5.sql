-- Club Event Registration (P5), Team 5
-- MySQL 8 schema for MySQL Workbench (File > Import > Reverse Engineer MySQL Create Script).
-- Entities: Student, Club, Event, Registration. Version: post-week8-waitlist (original requirements + CR1).

CREATE DATABASE IF NOT EXISTS club_event_registration;
USE club_event_registration;

CREATE TABLE club (
    club_id      INT          NOT NULL AUTO_INCREMENT,
    name         VARCHAR(100) NOT NULL,
    PRIMARY KEY (club_id),
    UNIQUE KEY uq_club_name (name)
) ENGINE = InnoDB;

-- A student who coordinates a club has coordinator_of_club_id set (S9, NFR4).
CREATE TABLE student (
    student_id             INT          NOT NULL AUTO_INCREMENT,
    register_no            VARCHAR(20)  NOT NULL,
    name                   VARCHAR(100) NOT NULL,
    password_hash          VARCHAR(255) NOT NULL,
    coordinator_of_club_id INT          NULL,
    PRIMARY KEY (student_id),
    UNIQUE KEY uq_student_register_no (register_no),
    CONSTRAINT fk_student_club FOREIGN KEY (coordinator_of_club_id) REFERENCES club (club_id)
) ENGINE = InnoDB;

-- FR1: title, date, time, venue, description. end_time is needed for S5, S6 and S8.
CREATE TABLE event (
    event_id     INT          NOT NULL AUTO_INCREMENT,
    club_id      INT          NOT NULL,
    title        VARCHAR(150) NOT NULL,
    event_date   DATE         NOT NULL,
    start_time   TIME         NOT NULL,
    end_time     TIME         NOT NULL,
    venue        VARCHAR(150) NOT NULL,
    description  TEXT         NOT NULL,
    seat_limit   INT          NOT NULL,                    -- CR1
    created_at   DATETIME     NOT NULL,
    PRIMARY KEY (event_id),
    KEY idx_event_date (event_date, start_time),
    CONSTRAINT fk_event_club FOREIGN KEY (club_id) REFERENCES club (club_id),
    CONSTRAINT chk_event_times CHECK (end_time > start_time),
    CONSTRAINT chk_event_seats CHECK (seat_limit > 0)
) ENGINE = InnoDB;

-- Registration states: registered, attended, cancelled, no_show, waitlisted (CR1).
-- Waiting-list order: registered_at, then registration_id (first come, first served).
-- uq_registration_student_event enforces NFR2 (no double registration).
CREATE TABLE registration (
    registration_id   INT      NOT NULL AUTO_INCREMENT,
    student_id        INT      NOT NULL,
    event_id          INT      NOT NULL,
    status            ENUM ('registered', 'attended', 'cancelled', 'no_show', 'waitlisted') NOT NULL DEFAULT 'registered',
    registered_at     DATETIME NOT NULL,
    status_changed_at DATETIME NULL,
    reminder_sent_at  DATETIME NULL,
    promoted_at       DATETIME NULL,                       -- CR1
    PRIMARY KEY (registration_id),
    UNIQUE KEY uq_registration_student_event (student_id, event_id),
    KEY idx_registration_event (event_id, status),
    CONSTRAINT fk_registration_student FOREIGN KEY (student_id) REFERENCES student (student_id),
    CONSTRAINT fk_registration_event FOREIGN KEY (event_id) REFERENCES event (event_id)
) ENGINE = InnoDB;
