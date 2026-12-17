# Test cases – Version 1 (week8-baseline)

Derived from the use cases in `docs/A4_UML/A4_UseCase_Flows_Team5.md`. Demo data: `flask --app clubevents seed --load-students 200`. Password for all accounts: `demo1234`.

| ID | Use case | Scenario / requirement | Steps | Test data | Expected result | Automated in |
|---|---|---|---|---|---|---|
| TC01 | UC1 | S1, FR1 | Sign in as coordinator, Create event, fill all fields, Post event | COORD001; future date; 15:00–16:00 | "Event created"; event shown in Upcoming events | `test_s1_*`, Selenium TC01 |
| TC02 | UC3 | S2, FR2, NFR1 | Sign in as student, open event, Register | STU005, Intro to Git Workshop | "You are registered"; student in coordinator's list; under 30 s | `test_s2_*`, Selenium TC02, JMeter NFR1 |
| TC03 | UC3 | S3, NFR2 | Register again for the same event | STU005, same event | "Registration refused: already registered"; one row only | `test_s3_*`, Selenium TC03 |
| TC04 | UC4 | S4, FR3 | Cancel registration before start | STU005 | "Registration has been cancelled"; removed from list | `test_s4_*`, Selenium TC04 |
| TC05 | UC4 | S5, FR3 | Cancel after the event started | registration on a started event | "Cancellation refused: event has already started" | `test_s5_*` |
| TC06 | UC3 | S6, FR2 | Register for an ended event | any student, event 4 (ended) | "Registration refused: event has already ended" | `test_s6_*`, Selenium TC06 |
| TC07 | UC5 | S7, FR6 | Open My registrations within 24 h of an event | STU001 (registered for event 2) | Reminder banner shown; sent once only | `test_s7_*`, `test_reminder_sent_once`, Selenium TC07 |
| TC08 | UC6 | S8, FR5 | During event, Mark attended for one student; let event end | COORD001, event in progress | Marked student = Attended; others = No-show after end | `test_s8_*`, Selenium TC08 |
| TC09 | UC7 | S9, FR4 | Download participant list | COORD001, event 1 | CSV with register number, name, status | `test_s9_download_list`, Selenium TC09 |
| TC10 | UC7 | S9, NFR4 | Another club's coordinator opens the list | COORD002, event 1 | "Access denied" (HTTP 403) | `test_s9_other_club_*`, Selenium TC09, Postman |
| TC11 | UC8 | S10, FR7 | Open event report | COORD002, event 4 | Attended 2, No-show 1, Cancelled 1, Total 4 | `test_s10_*`, Selenium TC10 |
| TC12 | UC2 | NFR3 | 200 users load the event list at once | JMeter, 200 threads | Every response within 2 s, no errors | JMeter NFR3 |
| TC13 | all | NFR4 | OWASP ZAP automated scan | http://127.0.0.1:5000 | No high-risk alerts | ZAP |

## Results – Version 1 (week8-baseline)

Fill in after running each test on the demonstration machine.

| ID | Date | Tester | Tool | Actual result | Pass / Fail | Evidence (file / screenshot) |
|---|---|---|---|---|---|---|
| TC01 | | | | | | |
| TC02 | | | | | | |
| TC03 | | | | | | |
| TC04 | | | | | | |
| TC05 | | | | | | |
| TC06 | | | | | | |
| TC07 | | | | | | |
| TC08 | | | | | | |
| TC09 | | | | | | |
| TC10 | | | | | | |
| TC11 | | | | | | |
| TC12 | | | | | | |
| TC13 | | | | | | |
