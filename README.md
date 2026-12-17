# Club Event Registration (P5) – Team 5

BCSE301P Software Engineering Lab project. A web system where a club coordinator posts events, students register and cancel, registered students get a reminder one day before, the coordinator marks attendance at the door and sees who registered and who attended.

## Branches and versions

| Branch / tag | What it holds |
|---|---|
| `week8-baseline` | **Version 1.** Original requirements only: S1–S10, FR1–FR7, NFR1–NFR4. All work up to the Week 8 demonstration goes here. No seat limit or waiting list. |
| `week8-baseline-v1.0` (tag) | The frozen baseline commit. Check it out to reproduce the Week 8 demonstration exactly. |
| `showcase-website` | Polished React showcase site (VIT EventHub) with mock data, branched from `post-week8-waitlist`. See [showcase/README.md](showcase/README.md). Unofficial student project, built with Claude Pro. |
| `post-week8-waitlist` | **Version 2.** Branched from the `week8-baseline-v1.0` tag; adds the seat limit and waiting list. Never merged back into `week8-baseline`. |

See [docs/VERSION_LOG.md](docs/VERSION_LOG.md) for commit hashes.

## Which version am I looking at?

This is **Version 2** (`post-week8-waitlist`): the original system plus change request CR1 – events have a seat limit, and a waiting list fills cancelled seats. The rules are in [docs/A6_Interaction_Architecture/A6_Change_Log_Team5.md](docs/A6_Interaction_Architecture/A6_Change_Log_Team5.md).

## Run a version

The steps are the same for both versions; only the checkout differs:

| Version | Checkout |
|---|---|
| Version 1 – Week 8 baseline | `git checkout week8-baseline` (or the tag `week8-baseline-v1.0`) |
| Version 2 – after Week 8 | `git checkout post-week8-waitlist` |

Always reseed after switching, because the two versions use different database tables.

## Run Version 2 (post-week8-waitlist)

Needs Python 3.10 or newer.

```bash
git checkout post-week8-waitlist
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
flask --app clubevents seed --load-students 200   # resets the database with demo data
flask --app clubevents run                       # open http://127.0.0.1:5000
```

All demo accounts use the password `demo1234` (dummy data only):

| Account | Role |
|---|---|
| `COORD001` | Coordinator, Coding Club |
| `COORD002` | Coordinator, Robotics Club |
| `STU001` … `STU010` | Students (event 3, *Line Follower Build Night*, has 2 seats taken by STU001 and STU002, with STU003 and STU004 on its waiting list) |
| `LOAD001` … `LOAD200` | Extra students for the load test |

Reminders (S7) and no-shows (S8) run automatically on every page request. They can also be run on their own with `flask --app clubevents run-jobs`.

## Tests

| Test | Command | Requirement |
|---|---|---|
| Unit and functional (PyTest) | `pytest` | S1–S10 (regression), CR1, NFR2, NFR4 |
| UI (Selenium WebDriver, Chrome) | start the server, then `pytest -m selenium testing/selenium` | S1–S10, NFR1 |
| Load (Apache JMeter 5.6) | `cd testing/jmeter` then `jmeter -n -t NFR_Load_Test.jmx -l results.jtl -e -o report` | NFR3, NFR1 |
| API (Postman) | import `testing/postman/ClubEvents_API.postman_collection.json` | FR2, NFR3, NFR4 |
| Security (OWASP ZAP) | ZAP → Automated Scan → `http://127.0.0.1:5000` | NFR4 |

Reseed the database (`flask --app clubevents seed --load-students 200`) before each Selenium or JMeter run. Test cases and the results template are in [testing/TEST_CASES.md](testing/TEST_CASES.md).

## Project layout

```
clubevents/        application (Flask + SQLite)
  services.py      business rules for S1–S10
  views.py         web pages and /api/events
  schema.sql       database schema
tests/             PyTest unit and functional tests
testing/           Selenium, JMeter, Postman scripts and test cases
docs/
  A2_WBS_Estimation/   WBS charts (4 views), estimate sheet, method guide
  A3_ER_DFD/           ER diagram, MySQL schema, context diagram, DFDs
  A4_UML/              state, use case and class diagrams, use case flows
  A5_Storyboard_UI/    wireframes (HTML source + PNG), storyboards, partner test plan
  A6_Interaction_Architecture/  sequence, package, component, deployment diagrams, change log
  tools/               scripts that regenerate the diagrams and the estimate sheet
```

## Demo script

Present Version 1 first, then Version 2. Reseed before each.

**Version 1 – Week 8 baseline** (`git checkout week8-baseline`)

| Step | Show | Account | Scenario |
|---|---|---|---|
| 1 | Create an event; it appears in Upcoming events | COORD001 | S1 |
| 2 | Register for *Intro to Git Workshop* | STU005 | S2 |
| 3 | Press Register again: refused | STU005 | S3 |
| 4 | Cancel the registration: removed from the list | STU005 | S4 |
| 5 | Run `pytest -k s5` to show the late-cancel refusal (needs a started event) | – | S5 |
| 6 | Open *Robotics Talk: Sensors* (ended), press Register: refused | STU005 | S6 |
| 7 | My registrations shows the reminder for the contest | STU001 | S7 |
| 8 | Participant list: Mark attended; `pytest -k s8` shows no-shows at the end | COORD001 | S8 |
| 9 | Download list (CSV); sign in as COORD002 and open the same list: Access denied | COORD001, COORD002 | S9 |
| 10 | Reports, then *Robotics Talk* report: 2 attended, 1 no-show, 1 cancelled | COORD002 | S10 |

**Version 2 – after Week 8** (`git checkout post-week8-waitlist`)

| Step | Show | Account | Rule |
|---|---|---|---|
| 1 | Repeat steps 1–10 quickly (regression: nothing changed) and run `pytest` | – | S1–S10 |
| 2 | Create event now asks for a seat limit | COORD001 | CR1.1 |
| 3 | Upcoming events shows *Line Follower Build Night* with 0 of 2 seats free | STU007 | CR1.2 |
| 4 | Register for it: "number 3 on the waiting list" | STU007 | CR1.3, CR1.4 |
| 5 | Coordinator's participant page shows the waiting list in order | COORD002 | CR1.8 |
| 6 | STU001 cancels; STU003 is now Registered and sees "A seat became free" | STU001, STU003 | CR1.5 |
| 7 | Report shows the Waitlisted count and seat limit | COORD002 | CR1.8 |
