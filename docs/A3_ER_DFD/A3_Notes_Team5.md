# Assessment 3 – Data model, context diagram and DFDs

Version: `post-week8-waitlist` (original requirements plus change request CR1: seat limit and waiting list). The pre-change versions of these files are on branch `week8-baseline` / tag `week8-baseline-v1.0`.

## Files

| File | Content | Editable source |
|---|---|---|
| `A3_ER_Diagram_Team5.png` | ER diagram, crow's foot notation | `.drawio`, `.dot`, `A3_Schema_MySQL_Team5.sql` |
| `A3_Schema_MySQL_Team5.sql` | MySQL 8 schema (MySQL Workbench: *File → Import → Reverse Engineer MySQL Create Script*) | – |
| `A3_Context_Diagram_Team5.png` | Context diagram (process 0) | `.drawio`, `.dot` |
| `A3_DFD_Level0_Team5.png` | Level 0 DFD (processes 1.0–5.0) | `.drawio`, `.dot` |
| `A3_DFD_Level1_P1…P5_*.png` | Level 1 DFD for each Level 0 process | `.drawio`, `.dot` |
| `A3_DFD_Level2_P2_2_*.png`, `A3_DFD_Level2_P2_4_*.png` | Level 2 DFDs for processes 2.2 and 2.4 | `.drawio`, `.dot` |

## Notation

- **ER diagram:** crow's foot. `||` = exactly one, `o|` = zero or one, `o<` = zero or many. PK = primary key, FK = foreign key.
- **DFDs:** Yourdon/DeMarco. Circle = process, rectangle = external entity, open-ended rectangle = data store (D1–D4), arrow = data flow.

## Entities, keys and relationships

| Entity | Primary key | Foreign keys | Traces to |
|---|---|---|---|
| Club | club_id | – | S1, S9, NFR4 |
| Student | student_id | coordinator_of_club_id → Club (nullable) | S2, S9, NFR4 |
| Event | event_id | club_id → Club | S1, FR1, S5, S6, S8 |
| Registration | registration_id | student_id → Student, event_id → Event | S2–S10, FR2–FR7, NFR2 |

| Relationship | Cardinality |
|---|---|
| Club *posts* Event | one club, zero or many events; each event belongs to exactly one club |
| Club *is coordinated by* Student | a student coordinates zero or one club; a club has zero or many coordinators |
| Student *makes* Registration | one student, zero or many registrations |
| Event *receives* Registration | one event, zero or many registrations |

The unique key (student_id, event_id) on Registration enforces NFR2. The status attribute holds the Registration states registered, attended, cancelled and no_show.

## Process numbering (same in every level)

| Level 0 | Level 1 | Level 2 | Requirement |
|---|---|---|---|
| 1.0 Manage events | 1.1 Verify coordinator, 1.2 Validate event details, 1.3 Store event | – | FR1 |
| 2.0 Manage registrations | 2.1 List upcoming events, 2.2 Validate registration, 2.3 Record registration, 2.4 Validate cancellation, 2.5 Record cancellation, 2.6 Fill seat from waiting list (CR1) | 2.2.1–2.2.4, 2.4.1–2.4.2 | FR2, FR3, NFR2, CR1 |
| 3.0 Send reminders | 3.1 Find events starting within one day, 3.2 Select registered students, 3.3 Issue reminder | – | FR6 |
| 4.0 Record attendance | 4.1 Verify event coordinator, 4.2 Mark attended, 4.3 Record no-shows at event end | – | FR5, NFR4 |
| 5.0 Provide lists and reports | 5.1 Verify event coordinator, 5.2 Prepare participant list, 5.3 Prepare event report | – | FR4, FR7, NFR4 |

## Modelling decisions to confirm with the team

These attributes go beyond the four data items named in the problem statement. Each is the smallest choice that lets a scenario work:

1. **Student fields:** register_no, name and password_hash only (sign-in is needed for NFR1). No email is stored.
2. **Coordinator:** a coordinator is a Student with `coordinator_of_club_id` set, so no fifth entity is added. This does not limit a club to one coordinator.
3. **Event end_time:** FR1 only says "time", but S5 (started), S6 (ended) and S8 (no-shows at the end) need both a start and an end time.
4. **Reminder channel:** the reminder is shown inside the system on the student's *My registrations* page and recorded in `reminder_sent_at`; no external email or messaging service is used, so the context diagram has no third external entity.
5. **Cancelled is final:** a student who cancels cannot register again for the same event (follows the SRS state rules and NFR2).

## Changes for CR1 (seat limit and waiting list)

| Artefact | Change |
|---|---|
| Event | new attribute `seat_limit` (INT, greater than 0) |
| Registration | new state value `waitlisted`; new attribute `promoted_at` |
| Schema | `chk_event_seats`; ENUM extended; waiting-list order = `registered_at`, then `registration_id` |
| Context diagram | flows now carry seat limit, waiting-list place, seat offered, waiting list |
| DFD Level 0 / Level 1 (2.0) | new process 2.6 *Fill seat from waiting list*; 2.1 shows free seats |
| DFD Level 2 (2.2) | new process 2.2.4 *Check free seats* |
