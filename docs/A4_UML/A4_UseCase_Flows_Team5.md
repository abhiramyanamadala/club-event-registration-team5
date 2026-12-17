# Assessment 4 – Use case flows (post-week8-waitlist, includes CR1)

Changed or new steps for change request CR1 (seat limit and waiting list) are marked **[CR1]**. The pre-change flows are on branch `week8-baseline`.

Actors: **Student**, **Club Coordinator** (a student who coordinates one club) and **System Clock** (time trigger for S7 and S8). Every use case that changes data needs the actor to be signed in.

## UC1 Create event
- **Actors:** Club Coordinator
- **Traces to:** S1, FR1
- **Preconditions:** The coordinator is signed in and coordinates a club.
- **Main flow:**
  1. The coordinator opens *Create event*.
  2. The coordinator enters title, date, start time, end time, venue, description and **[CR1]** seat limit.
  3. The system checks that every field is filled, the end time is after the start time, the event starts in the future and **[CR1]** the seat limit is a whole number of at least 1.
  4. The system stores the event for the coordinator's club and confirms.
- **Alternative flows:**
  - 3a. A field is missing or a time is invalid: the system shows what is wrong and keeps the entered values.
  - 1a. The user is not a coordinator: the system refuses access.
- **Postconditions:** The event appears in the list of upcoming events.

## UC2 Browse upcoming events
- **Actors:** Student
- **Traces to:** FR2, NFR3
- **Preconditions:** The student is signed in.
- **Main flow:**
  1. The student opens *Upcoming events*.
  2. The system lists every event that has not ended, soonest first, with club, date, time and venue.
  3. The student selects an event to see its details.
- **Postconditions:** None (read only).

## UC3 Register for event
- **Actors:** Student
- **Traces to:** S2, S3, S6, FR2, NFR1, NFR2
- **Preconditions:** The student is signed in and has opened an event (UC2).
- **Main flow:**
  1. The student presses *Register*.
  2. The system checks that the event has not ended and that the student has no registration for it.
  3. **[CR1]** The system checks that a seat is free (seats taken < seat limit).
  4. The system records a Registration in state *Registered* and confirms.
- **Alternative flows:**
  - 2a. **S3** – the student already has a registration for this event: the system refuses ("already registered"); nothing changes.
  - 2b. **S6** – the event has ended: the system refuses ("event has already ended"); nothing changes.
  - 3a. **[CR1]** All seats are taken and the event has not started: continue with UC9 *Join waiting list*.
  - 3b. **[CR1]** All seats are taken and the event has started: the system refuses ("event is full and has already started").
- **Postconditions:** The student appears in the coordinator's participant list.

## UC4 Cancel registration
- **Actors:** Student
- **Traces to:** S4, S5, FR3
- **Preconditions:** The student is signed in and has a registration in state *Registered*.
- **Main flow:**
  1. The student opens the event and presses *Cancel registration*.
  2. The system checks that the event has not started.
  3. The system changes the registration to *Cancelled* and confirms.
  4. **[CR1]** If the cancelled registration held a seat, continue with UC10 *Fill seat from waiting list*.
- **Alternative flows:**
  - 2a. **S5** – the event has started: the system refuses ("event has already started"); the registration stays *Registered*.
  - 1a. The student has no active registration: the system says so.
  - 1b. **[CR1]** The student is on the waiting list: the entry is cancelled; no seat is freed.
- **Postconditions:** The student no longer appears in the participant list.

## UC5 Send reminder
- **Actors:** System Clock (primary), Student (receives)
- **Traces to:** S7, FR6
- **Preconditions:** An event starts within the next 24 hours.
- **Main flow:**
  1. The clock triggers the reminder job.
  2. The system finds every registration in state *Registered* for that event with no reminder yet.
  3. The system issues the reminder, records the time and shows it on the student's *My registrations* page.
- **Alternative flows:**
  - 2a. The registration is *Cancelled*: no reminder.
- **Postconditions:** Each registered student has exactly one reminder.

## UC6 Mark attendance
- **Actors:** Club Coordinator; System Clock (event end)
- **Traces to:** S8, FR5, NFR4
- **Preconditions:** The coordinator coordinates the event's club; the event has not ended.
- **Main flow:**
  1. At the door, the coordinator opens the participant list.
  2. For each student who comes, the coordinator presses *Mark attended*.
  3. The system changes that registration to *Attended*.
  4. When the event ends, the clock triggers the system to change every remaining *Registered* registration to *No-show*.
- **Alternative flows:**
  - 1a. The user is not this club's coordinator: the system refuses access (NFR4).
  - 2a. The event has ended: attendance is closed.
- **Postconditions:** Each registration is *Attended*, *Cancelled* or *No-show*.

## UC9 Join waiting list [CR1]
- **Actors:** Student
- **Traces to:** CR1 (extends UC3)
- **Preconditions:** UC3 found every seat taken; the event has not started.
- **Main flow:**
  1. The system records the Registration in state *Waitlisted* with the current time.
  2. The system shows the student's place on the waiting list (first come, first served).
- **Postconditions:** The student appears on the coordinator's waiting list; the student cannot register again (NFR2).

## UC10 Fill seat from waiting list [CR1]
- **Actors:** System (triggered by UC4); Student (receives)
- **Traces to:** CR1 (extends UC4)
- **Preconditions:** A registration holding a seat was cancelled before the event started.
- **Main flow:**
  1. The system finds the earliest *Waitlisted* registration for the event.
  2. The system changes it to *Registered* and records the promotion time.
  3. The student sees "A seat became free" on *My registrations*.
- **Alternative flows:**
  - 1a. The waiting list is empty: the seat stays free.
- **Postconditions:** Seats taken never exceed the seat limit.

## UC7 View and download participant list
- **Actors:** Club Coordinator
- **Traces to:** S9, FR4, NFR4
- **Preconditions:** The coordinator is signed in.
- **Main flow:**
  1. The coordinator opens an event of their club.
  2. The system verifies that the user coordinates the event's club.
  3. The system shows the registered students (register number, name, status) and **[CR1]** the waiting list in order.
  4. The coordinator presses *Download list*; the system returns a CSV file including **[CR1]** waiting-list positions.
- **Alternative flows:**
  - 2a. **S9** – another club's coordinator (or a student) asks for the list: the system refuses with "Access denied".
- **Postconditions:** None (read only).

## UC8 View event report
- **Actors:** Club Coordinator
- **Traces to:** S10, FR7, NFR4
- **Preconditions:** The coordinator is signed in.
- **Main flow:**
  1. The coordinator opens *Reports* (all events of the club) or the report of one event.
  2. The system verifies that the user coordinates the event's club.
  3. The system shows, for each event, the number of registrations and how many are Registered, Attended, Cancelled, No-show and **[CR1]** Waitlisted, with the seat limit.
- **Alternative flows:**
  - 2a. Another club's coordinator: the system refuses (NFR4).
- **Postconditions:** None (read only).

## Diagram files

| Diagram | Source | Image |
|---|---|---|
| Registration state diagram | `A4_State_Registration_Team5.puml` | `.png` |
| Event state diagram | `A4_State_Event_Team5.puml` | `.png` |
| Use case diagram | `A4_UseCase_Team5.puml` | `.png` |
| Class diagram | `A4_Class_Diagram_Team5.puml` | `.png` |

The class diagram uses the same four entity classes as the Assessment 3 ER diagram. The Registration state diagram adds the state *Waitlisted* for CR1.
