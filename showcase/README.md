# VIT EventHub (showcase branch)

A polished, usable version of the Team 5 club event registration project: a VIT landing page plus a **Student portal**
and a **Club portal**, running on mock data.

> **Unofficial student project.** Not affiliated with or endorsed by VIT or Riviera. Event names, categories and some
> prices for Riviera'27 (11–14 Feb 2027) were taken from the public events list at riviera.vit.ac.in and are used only
> as sample data. No VIT logos or images are used. Every student, payment and result is made up.
>
> **Built with Claude Pro.** The backend, mock data, React frontend and tests were designed and written with Claude.

This branch (`showcase-website`) starts from `post-week8-waitlist` and leaves the coursework app in `clubevents/`
untouched. The new site lives entirely in `showcase/`.

## What you can do

**Students** (`/student`)
- Personal dashboard: wallet balance, next event, booked events, picks based on interests, notifications, recent wins
- Explore every event with search, category chips, club and price filters, card or table view
- Register and pay from the wallet in one tap, get a ticket with a scannable-style code, cancel for an instant refund
- Wallet: add money (demo top-up), see every payment, refund and top-up
- Profile: edit interests, see what you actually attend, clubs you follow, achievements (medals) and past events

**Clubs** (`/club`)
- Dashboard: total revenue, rank among all clubs, registrations, seat fill, monthly revenue chart, latest sign-ups
- Create and edit events; change the date, time or venue and every registered student is notified
- Participant list per event: search, filter, add a person (complimentary or charged), remove (with or without refund),
  check people in, give results (Winner, Runner-up, ...) that appear on the student's profile, export CSV
- Cancel an event: everyone is refunded and notified
- Revenue page: total revenue for every club (chart and leaderboard) and revenue per event for your club

## Run it

Needs Python 3.10+. The built frontend is committed in `showcase/web/dist`, so Node is only needed to change the UI.

```bash
git checkout showcase-website
pip install -r requirements.txt
flask --app showcase seed        # resets the database with mock data
flask --app showcase run         # open http://127.0.0.1:5000
```

Demo accounts (password `demo1234`):

| Login | Portal | Notes |
|---|---|---|
| `23BCE0001` | Student | Rich demo profile: bookings, history, 3 achievements, ₹1,850 wallet |
| `25BEC1001` | Student | Ordinary student |
| `vgl`, `coding`, `mystery`, `dance`, `robotics`, `music`, ... | Club | One account per club (club slug) |

The login page has one-click buttons for these.

## Develop the frontend

```bash
cd showcase/web
npm install
npm run dev          # http://localhost:5173, proxies /api to the Flask app on :5000
npm run build        # writes showcase/web/dist, which Flask serves
```

## Tests

`pytest tests/test_showcase.py` covers sign-in and roles, wallet payments and refunds, sold-out / balance / past-event
rules, interests, and the club actions (create, reschedule with notifications, add, remove, check-in, results,
cancel with refunds, revenue leaderboard). `pytest` runs these together with the coursework tests.

## Layout

```
showcase/
  __init__.py     Flask app factory, `flask --app showcase seed`, serves the React build
  api.py          JSON API (/api/...), session-cookie auth, student and club scopes
  schema.sql      club, app_user, event, registration, wallet_txn, achievement, notification
  seed.py         mock data (12 clubs, 50 events, 80 students, ~2,200 registrations)
  web/            React 18 + Vite + React Router frontend
  screenshots/    screenshots of every main page
```

## Screenshots

| | |
|---|---|
| ![Landing](screenshots/01_landing.png) | ![Student home](screenshots/04_student_home.png) |
| ![Ticket](screenshots/05_event_registered.png) | ![Profile](screenshots/08_profile.png) |
| ![Club dashboard](screenshots/09_club_home.png) | ![Participants](screenshots/11_manage.png) |
| ![Revenue](screenshots/14_revenue.png) | ![Wallet](screenshots/07_wallet.png) |
