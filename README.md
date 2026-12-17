# Club Event Registration (P5) – Team 5

BCSE301P Software Engineering Lab project. A web system where a club coordinator posts events, students register and cancel, registered students get a reminder one day before, the coordinator marks attendance at the door and sees who registered and who attended.

## Branches and versions

| Branch / tag | What it holds |
|---|---|
| `week8-baseline` | **Version 1.** Original requirements only: S1–S10, FR1–FR7, NFR1–NFR4. All work up to the Week 8 demonstration goes here. No seat limit or waiting list. |
| `week8-baseline-v1.0` (tag, created at the Week 8 demonstration) | The frozen baseline commit. |
| `post-week8-waitlist` (created after the change request is approved) | **Version 2.** Branched from the `week8-baseline-v1.0` tag; adds the seat limit and waiting list. Never merged back into `week8-baseline`. |

See [docs/VERSION_LOG.md](docs/VERSION_LOG.md) for commit hashes.

## Run Version 1 (week8-baseline)

Needs Python 3.10 or newer.

```bash
git checkout week8-baseline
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
| `STU001` … `STU010` | Students |
| `LOAD001` … `LOAD200` | Extra students for the load test |

Reminders (S7) and no-shows (S8) run automatically on every page request. They can also be run on their own with `flask --app clubevents run-jobs`.

## Tests

| Test | Command | Requirement |
|---|---|---|
| Unit and functional (PyTest) | `pytest` | S1–S10, NFR2, NFR4 |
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
  tools/               scripts that regenerate the diagrams and the estimate sheet
```
