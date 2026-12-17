"""Mock data for VIT EventHub.

Event names, categories and prices for 11-14 Feb 2027 are taken from the public
Riviera'27 events list (riviera.vit.ac.in) and used here only as mock data.
Clubs, students, venues, registrations, payments and results are made up.
"""
import hashlib
import random
from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

from .db import get_db, init_schema

PASSWORD = "demo1234"

CLUBS = [
    # slug, name, category, tagline, colour, founded, members
    ("vgl", "VIT Gaming League", "Gaming", "Squad up. Clutch up. Repeat.", "#7c3aed", 2015, 640),
    ("dance", "Dance Club", "Dance", "Seven crews, one stage.", "#ec4899", 2009, 410),
    ("dramatics", "Dramatics Club", "Theatre", "Street plays, monologues and everything in between.", "#f97316", 2008, 220),
    ("spartans", "Spartans Adventure Club", "Adventure", "Paintball, carnivals and controlled chaos.", "#ef4444", 2016, 300),
    ("finearts", "Fine Arts & Crafts Club", "Arts", "Clay, paint, paper and patience.", "#14b8a6", 2010, 260),
    ("mystery", "Mystery & Puzzles Society", "Informal", "Follow the clues. Unmask the culprit.", "#6366f1", 2017, 340),
    ("mun", "Model United Nations Society", "Literary", "Diplomacy, debate and the Security Council.", "#0ea5e9", 2012, 180),
    ("tamil", "Tamil Literary Association", "Literary", "Poetry, quiz and the joy of Tamil.", "#eab308", 2006, 290),
    ("music", "Music Club", "Music", "From dhol to DJ sets.", "#f43f5e", 2007, 380),
    ("coding", "Coding Club", "Tech", "Ship it before the chai gets cold.", "#22c55e", 2011, 720),
    ("robotics", "Robotics Club", "Tech", "Build, break, rebuild.", "#06b6d4", 2013, 250),
    ("sports", "Sports Council", "Sports", "Every sport, every hostel, every weekend.", "#84cc16", 2005, 900),
]

VENUES = ["Anna Auditorium", "SJT 8th Floor Hall", "TT Gallery 1", "MGB Seminar Hall", "Outdoor Stadium",
          "Greenos Lawn", "Kamaraj Auditorium", "Library Plaza", "SMV Lab 301", "Swimming Pool Arena",
          "Main Building Quadrangle", "Foodys Courtyard"]

R27 = date(2027, 2, 11)  # Riviera'27 day 1

# club, title, category, tagline, description, day offset or date, start, end, venue idx, price, capacity, team, featured
UPCOMING = [
    ("mystery", "The Open Mystery Games", "Informal", "Memes, a murder and the minds of the crowd.",
     "Decode VIT-themed memes, crack a fictional murder mystery from interconnected clues, then predict the most popular answers to everyday scenarios. Teamwork and lateral thinking win the day.",
     0, "10:00", "13:00", 3, 199, 120, "Team of 3-4", 1),
    ("mystery", "The Missing Piece", "Informal", "The clues are hidden all around you.",
     "Explore, investigate and connect the dots across campus to uncover the truth. Do you have what it takes to find The Missing Piece?",
     1, "14:00", "17:00", 10, 170, 100, "Team of 2-4", 0),
    ("vgl", "VGL x VALORANT", "Gaming", "Tactical shooter showdown.",
     "Assemble your squad, sharpen your aim and execute your strategies. Only the team with the right blend of skill, coordination and game sense takes the trophy.",
     0, "09:00", "20:00", 8, 400, 160, "Team of 5", 1),
    ("vgl", "VGL x BGMI", "Gaming", "Drop in. Loot up. Last squad standing.",
     "The ultimate battle royale at Riviera. Drop into the battleground, gear up, outsmart your opponents and fight for the chicken dinner.",
     2, "10:00", "18:00", 8, 300, 200, "Squad of 4", 0),
    ("spartans", "Survival Showdown", "Adventure", "Steal the artefact. Escape the museum.",
     "An immersive escape room where teams infiltrate a high-security museum, steal a priceless artefact and race to escape before time runs out.",
     1, "11:00", "19:00", 7, 200, 90, "Team of 3-5", 0),
    ("dramatics", "Khalbali", "Theatre", "Street plays that start conversations.",
     "A street play competition that uses powerful performances to highlight social issues, spread awareness and inspire change.",
     2, "16:00", "20:00", 10, 324, 60, "Team of 8-20", 1),
    ("mystery", "The Fear Chronicles", "Informal", "A haunted house you have to think your way out of.",
     "An immersive haunted-house and escape-room experience combining suspense, mystery and problem-solving. Bring your courage and your best puzzle-solver.",
     3, "18:00", "22:00", 7, 220, 80, "Team of 2-4", 0),
    ("finearts", "Claytopia 3.0", "Arts", "Shape, spin, create.",
     "Fun, step-by-step pottery lessons from expert potters. No experience needed, and you take your piece home.",
     0, "14:00", "16:30", 5, 170, 40, "Solo", 0),
    ("mystery", "Beyond the Forbidden Forest", "Informal", "Four rounds to defeat the Dark Lord.",
     "Team up with your friends, show off your wizarding skills and take on four thrilling rounds to make your house proud.",
     1, "10:00", "14:00", 5, 200, 120, "Team of 4", 0),
    ("finearts", "CosmoLab", "Arts", "A hands-on cosmetic science workshop.",
     "Learn the chemistry behind everyday cosmetics and make your own lip balm and body scrub to take home.",
     2, "10:00", "12:00", 8, 250, 50, "Solo", 0),
    ("sports", "Campus Conquest", "Sports", "Monopoly, but the campus is the board.",
     "Race across campus, buy landmarks, pay rent and bankrupt your rivals in a real-world game of monopoly.",
     1, "08:00", "12:00", 10, 150, 150, "Team of 3", 0),
    ("sports", "Aqua Clash", "Sports", "Water balloon tournament.",
     "Teams of four go head to head in fast water balloon battles that test accuracy, strategy and teamwork.",
     3, "15:00", "18:00", 9, 160, 96, "Team of 4", 0),
    ("mun", "The Conclave", "Literary", "Three committees. One Security Council.",
     "A high-stakes diplomatic simulation where three specialised UN committees converge into a single Security Council to address an unfolding crisis.",
     0, "09:30", "18:00", 3, 450, 90, "Solo", 1),
    ("music", "Glow in the Dark", "Music", "UV paint, bass drops and a sea of glow sticks.",
     "An electrifying DJ night that brings music, rhythm and high-energy entertainment to Riviera's biggest open-air dance floor.",
     3, "20:00", "23:30", 4, 349, 1200, "Solo", 1),
    ("dramatics", "Monodrasis", "Theatre", "One actor. One spotlight.",
     "A monologue competition where performers showcase acting and storytelling through powerful solo performances.",
     1, "14:00", "17:00", 6, 120, 40, "Solo", 0),
    ("music", "Echoes of Dhol", "Music", "Feel the Dhol-Tasha thunder.",
     "Learn the rich tradition of Maharashtra's Dhol-Tasha folk percussion and perform as one group by the end of the session.",
     2, "17:00", "19:00", 4, 180, 60, "Solo", 0),
    ("mystery", "Escape Room", "Informal", "Riddles, locks and a ticking clock.",
     "Solve riddles and use every clue in the room to break out before the timer hits zero.",
     0, "12:00", "20:00", 7, 220, 72, "Team of 3-4", 0),
    ("finearts", "Fold In Motion", "Arts", "Origami meets stop-motion.",
     "A workshop on making stop-motion animation using origami characters. Phones welcome, paper provided.",
     -5, "15:00", "17:30", 5, 170, 40, "Solo", 0),
    ("robotics", "Just Lego It", "Tech", "Build the brief. Beat the clock.",
     "A timed Lego build challenge with surprise briefs, judged on creativity, stability and storytelling.",
     2, "11:00", "13:00", 8, 179, 60, "Team of 2", 0),
    ("dance", "Get Set Dance: Eastern", "Dance", "Classical, semi-classical and folk solos.",
     "A solo dance competition celebrating the beauty, diversity and richness of India's classical, semi-classical and folk forms.",
     1, "10:00", "14:00", 6, 199, 50, "Solo", 0),
    ("dance", "Dare2Duet", "Dance", "Chemistry, creativity and a surprise track.",
     "A two-round duet competition that tests your chemistry with your partner and how fast you can improvise to a surprise track.",
     2, "15:00", "19:00", 6, 249, 40, "Duo", 0),
    ("dance", "Dance It Out", "Dance", "Learn signature choreographies from all seven crews.",
     "A workshop where all seven crews of the Dance Club teach their signature routines. Come for one, stay for all seven.",
     3, "10:00", "13:00", 0, 299, 200, "Solo", 1),
    ("spartans", "Spartans Paintball Arena", "Adventure", "Strategy, teamwork and a lot of paint.",
     "A safe, refereed paintball arena with capture-the-flag and last-team-standing modes. Gear included.",
     0, "09:00", "17:00", 10, 499, 120, "Team of 5", 1),
    ("spartans", "Nerf Wars", "Adventure", "Capture and hold the domination zone.",
     "Teams of 3 to 5 compete to capture and defend a central domination zone. Speed, strategy and good aim required.",
     3, "11:00", "16:00", 4, 199, 100, "Team of 3-5", 0),
    ("mun", "Bid to Assemble", "Literary", "Draft your Marvel squad on a $10M budget.",
     "A character auction and face-off. Assemble your dream squad within budget, then argue why it would win.",
     -10, "17:00", "20:00", 3, 150, 80, "Team of 2", 0),
    ("mystery", "Phantom Files 3.0", "Informal", "Follow the clues. Unmask the Phantom.",
     "A detective trail across campus with forensic puzzles, witness statements and one final reveal.",
     2, "10:00", "13:00", 3, 154, 100, "Team of 3", 0),
    ("mystery", "GeoGuessr Live", "Informal", "One minute. One pin. Where on Earth?",
     "A live GeoGuessr tournament on the big screen. Fastest accurate pin wins each round.",
     1, "18:00", "20:00", 2, 170, 80, "Solo", 0),
    ("tamil", "Sorkalam", "Literary", "Poetry meets powerful speech.",
     "A celebration of Tamil creativity with spontaneous poetry and speech challenges judged by guest poets.",
     0, "14:00", "17:00", 2, 100, 60, "Solo", 0),
    ("tamil", "Thamizhodu Vilayadu", "Literary", "A three-round Tamil quiz.",
     "Word guessing, rapid fire and Thirukkural-based dumb charades in a three-round Tamil quiz.",
     2, "10:00", "12:30", 2, 100, 60, "Team of 2", 0),
    ("dramatics", "Wordsmiths at Work", "Literary", "A competitive writing quest.",
     "Prompt-driven creative writing rounds, from six-word stories to a final short piece read aloud.",
     3, "10:00", "12:00", 11, 169, 60, "Solo", 0),
    ("coding", "Riviera Hack Night", "Tech", "Four hours. One problem statement. Unlimited chai.",
     "An evening build sprint for campus problems: hostel booking, mess feedback, lost-and-found and more. Mentors on call all night.",
     0, "20:00", "23:59", 1, 149, 240, "Team of 2-4", 1),
    ("robotics", "Robo Sumo", "Tech", "Push your rival out of the ring.",
     "Autonomous and RC bots battle in a sumo ring. Weight and size limits apply; the rulebook is in the event brief.",
     3, "13:00", "18:00", 4, 350, 64, "Team of 2-4", 0),
    # Before Riviera
    ("coding", "Winter of Code Kickoff", "Tech", "Your first open-source PR, guided.",
     "A hands-on session on Git, GitHub and finding good first issues, followed by a month of mentored contributions.",
     date(2026, 12, 20), "15:00", "18:00", 1, 0, 150, "Solo", 0),
    ("music", "Unplugged Evening", "Music", "Acoustic sets under the stars.",
     "An open-mic acoustic night. Sign up to perform or just come to listen.",
     date(2026, 12, 22), "18:30", "21:00", 5, 50, 300, "Solo", 0),
    ("sports", "Inter-hostel Futsal Cup", "Sports", "Five-a-side. Floodlights. Bragging rights.",
     "Knockout futsal between hostel blocks. Register your team of five plus two substitutes.",
     date(2027, 1, 9), "17:00", "21:00", 4, 250, 160, "Team of 5-7", 0),
    ("robotics", "Line Follower Workshop", "Tech", "Build a bot that never loses its way.",
     "Build and tune a PID line-follower in an afternoon. Kits provided, take-home option available.",
     date(2027, 1, 16), "14:00", "17:30", 8, 399, 40, "Team of 2", 0),
    ("finearts", "Potflix & Chill", "Arts", "Paint a pot. Watch a film.",
     "Decorate your own pot while a feel-good film plays. Take home a little masterpiece.",
     date(2027, 1, 23), "16:00", "19:00", 5, 150, 60, "Solo", 0),
]

PAST = [
    ("coding", "Autumn Code Sprint", "Tech", "24-hour campus hackathon.", "Build anything that helps campus life in 24 hours.",
     date(2026, 9, 20), "09:00", "21:00", 1, 149, 200, "Team of 2-4"),
    ("vgl", "VGL Valorant Scrims S3", "Gaming", "Season 3 scrims.", "Weekly scrims and a final bracket.",
     date(2026, 10, 4), "10:00", "19:00", 8, 200, 120, "Team of 5"),
    ("dance", "Freshers Dance-off", "Dance", "First-years take the stage.", "Solo and crew categories for freshers.",
     date(2026, 9, 12), "17:00", "20:00", 0, 99, 120, "Solo"),
    ("mun", "VIT MUN 2026", "Literary", "Three days of debate.", "Annual Model UN conference with five committees.",
     date(2026, 10, 18), "09:00", "18:00", 3, 400, 150, "Solo"),
    ("tamil", "Kavithai Night", "Literary", "An evening of Tamil poetry.", "Open-mic Tamil poetry with guest poets.",
     date(2026, 11, 7), "18:00", "20:30", 2, 0, 80, "Solo"),
    ("robotics", "Robo Wars Qualifier", "Tech", "Qualify for the big arena.", "Combat robot qualifier round.",
     date(2026, 11, 15), "10:00", "17:00", 4, 300, 64, "Team of 2-4"),
    ("finearts", "Sketch Marathon", "Arts", "Six hours, one sketchbook.", "Prompt-based sketching marathon.",
     date(2026, 10, 25), "10:00", "16:00", 5, 80, 60, "Solo"),
    ("sports", "Monsoon Badminton Open", "Sports", "Singles and doubles.", "Open badminton tournament.",
     date(2026, 8, 30), "08:00", "18:00", 4, 150, 96, "Solo"),
    ("mystery", "Murder at the Mess", "Informal", "Who poisoned the sambar?", "A campus-wide murder mystery.",
     date(2026, 11, 29), "15:00", "18:00", 3, 120, 100, "Team of 3"),
    ("music", "Battle of Bands Prelims", "Music", "Eight bands, one slot.", "Prelims for Riviera's band showcase.",
     date(2026, 12, 6), "17:00", "21:00", 4, 200, 160, "Team of 4-6"),
    ("dramatics", "Nukkad Natak Night", "Theatre", "Street plays at the quad.", "Inter-school street play contest.",
     date(2026, 2, 13), "16:00", "20:00", 10, 250, 80, "Team of 8-20"),
    ("spartans", "Spartans Carnival 2026", "Adventure", "Games, stalls and paint.", "Riviera'26 carnival zone.",
     date(2026, 2, 14), "10:00", "20:00", 10, 150, 300, "Solo"),
    ("coding", "Riviera'26 Hack Night", "Tech", "Last year's overnight build.", "Overnight hackathon at Riviera'26.",
     date(2026, 2, 12), "20:00", "23:59", 1, 99, 200, "Team of 2-4"),
]

FIRST = ["Aarav", "Ananya", "Vihaan", "Diya", "Arjun", "Isha", "Reyansh", "Saanvi", "Kabir", "Meera", "Rohan",
         "Priya", "Aditya", "Kavya", "Karthik", "Nithya", "Siddharth", "Sneha", "Harish", "Lakshmi", "Yash",
         "Tanvi", "Rahul", "Aditi", "Varun", "Pooja", "Nikhil", "Shreya", "Manav", "Divya", "Pranav", "Riya",
         "Akash", "Neha", "Sai", "Keerthana", "Abhiram", "Yatin", "Gautham", "Swathi"]
LAST = ["Sharma", "Iyer", "Reddy", "Nair", "Menon", "Gupta", "Rao", "Krishnan", "Patel", "Das", "Singh",
        "Kumar", "Pillai", "Verma", "Joshi", "Bhat", "Subramanian", "Chopra", "Mehta", "Raman"]
PROGRAMMES = [("BCE", "B.Tech CSE"), ("BEC", "B.Tech ECE"), ("BME", "B.Tech Mechanical"),
              ("BIT", "B.Tech IT"), ("BAI", "B.Tech CSE (AI & ML)"), ("BEE", "B.Tech EEE")]
HOSTELS = ["A Block", "B Block", "C Block", "D Block", "G Block", "H Block", "J Block", "Q Block"]
INTERESTS = ["Gaming", "Dance", "Theatre", "Adventure", "Arts", "Informal", "Literary", "Music", "Tech", "Sports"]
RANKS = ["Winner", "Runner-up", "Second runner-up"]


def ticket(user_id, event_id):
    return "EH-" + hashlib.sha1(f"{user_id}:{event_id}".encode()).hexdigest()[:8].upper()


def ts(d, hour=10, minute=0):
    return datetime(d.year, d.month, d.day, hour, minute).isoformat(timespec="seconds")


def run(app, n_students=80):
    rnd = random.Random(27)
    with app.app_context():
        db = get_db()
        init_schema(db)
        today = date(2026, 12, 17)
        pw = generate_password_hash(PASSWORD)

        club_ids = {}
        for slug, name, cat, tag, color, founded, members in CLUBS:
            cur = db.execute("INSERT INTO club (slug, name, category, tagline, color, founded, members) VALUES (?,?,?,?,?,?,?)",
                             (slug, name, cat, tag, color, founded, members))
            club_ids[slug] = cur.lastrowid
            db.execute("INSERT INTO app_user (login, name, role, password_hash, club_id, joined_at) VALUES (?,?,?,?,?,?)",
                       (slug, f"{name} Admin", "club", pw, cur.lastrowid, ts(date(2025, 7, 1))))

        # Students. 23BCE0001 is the rich demo account.
        students = []
        for i in range(n_students):
            code, prog = PROGRAMMES[i % len(PROGRAMMES)] if i else PROGRAMMES[0]
            yr = 23 if i == 0 else rnd.choice([23, 24, 25, 26])
            login = f"{yr}{code}{1000 + i:04d}" if i else "23BCE0001"
            name = "Yatin Rao" if i == 0 else f"{rnd.choice(FIRST)} {rnd.choice(LAST)}"
            interests = ["Tech", "Gaming", "Informal", "Music"] if i == 0 else rnd.sample(INTERESTS, rnd.randint(2, 4))
            cur = db.execute(
                "INSERT INTO app_user (login, name, role, password_hash, programme, year, hostel, interests, wallet, joined_at) "
                "VALUES (?,?,?,?,?,?,?,?,0,?)",
                (login, name, "student", pw, prog, 27 - yr, rnd.choice(HOSTELS),
                 ",".join(interests), ts(date(2000 + yr, 7, 20))))
            students.append({"id": cur.lastrowid, "interests": interests, "spent": 0})
        demo = students[0]

        def add_event(club, title, cat, tag, desc, d, start, end, venue, price, cap, team, featured=0, created=None):
            cur = db.execute(
                "INSERT INTO event (club_id, title, category, tagline, description, event_date, start_time, end_time, venue, "
                "price, capacity, team_size, featured, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (club_ids[club], title, cat, tag, desc, d.isoformat(), start, end, VENUES[venue], price, cap, team,
                 featured, ts(created or d - timedelta(days=30))))
            return cur.lastrowid

        events = []
        for club, title, cat, tag, desc, d, start, end, v, price, cap, team in PAST:
            events.append((add_event(club, title, cat, tag, desc, d, start, end, v, price, cap, team), d, price, cap, cat, True))
        for club, title, cat, tag, desc, d, start, end, v, price, cap, team, feat in UPCOMING:
            d = d if isinstance(d, date) else R27 + timedelta(days=d)
            created = min(d - timedelta(days=20), today - timedelta(days=rnd.randint(3, 40)))
            events.append((add_event(club, title, cat, tag, desc, d, start, end, v, price, cap, team, feat, created),
                           d, price, cap, cat, d < today))

        txns = []  # (user, event, kind, amount, note, when)
        regs = []
        for ev_id, d, price, cap, cat, is_past in events:
            fill = rnd.uniform(0.55, 0.95) if is_past else rnd.uniform(0.15, 0.7)
            target = min(int(cap * fill), len(students) - 1)
            likes = [s for s in students[1:] if cat in s["interests"]]
            others = [s for s in students[1:] if cat not in s["interests"]]
            rnd.shuffle(likes)
            rnd.shuffle(others)
            chosen = (likes + others)[:target]
            for s in chosen:
                when = d - timedelta(days=rnd.randint(2, 25))
                when = min(when, today - timedelta(days=1))
                if is_past:
                    status = "attended" if rnd.random() < 0.88 else "registered"
                else:
                    status = "cancelled" if rnd.random() < 0.06 else "registered"
                regs.append((s, ev_id, status, price, when))
        # Demo account: a curated history
        by_title = {r["title"]: r["event_id"] for r in db.execute("SELECT event_id, title FROM event")}
        ev_meta = {e[0]: e for e in events}
        demo_plan = {"Autumn Code Sprint": "attended", "VGL Valorant Scrims S3": "attended", "Murder at the Mess": "attended",
                     "Robo Wars Qualifier": "attended", "Battle of Bands Prelims": "attended", "Riviera'26 Hack Night": "attended",
                     "VGL x VALORANT": "registered", "The Open Mystery Games": "registered", "Riviera Hack Night": "registered",
                     "Glow in the Dark": "registered", "Winter of Code Kickoff": "registered"}
        regs = [r for r in regs if r[0] is not demo]
        for title, status in demo_plan.items():
            ev = ev_meta[by_title[title]]
            regs.append((demo, ev[0], status, ev[2], min(ev[1] - timedelta(days=9), today - timedelta(days=2))))

        for s, ev_id, status, price, when in regs:
            cur = db.execute(
                "INSERT INTO registration (user_id, event_id, status, amount_paid, ticket_code, registered_at) VALUES (?,?,?,?,?,?)",
                (s["id"], ev_id, status, price, ticket(s["id"], ev_id), ts(when, rnd.randint(8, 22), rnd.randint(0, 59))))
            if price:
                txns.append((s["id"], ev_id, "payment", -price, "Registration", ts(when, 12)))
                s["spent"] += price
                if status == "cancelled":
                    txns.append((s["id"], ev_id, "refund", price, "Refund: you cancelled", ts(when + timedelta(days=1), 9)))
                    s["spent"] -= price

        # Wallet top-ups: enough to cover spending plus a balance.
        for s in students:
            balance = 1850 if s is demo else rnd.choice([0, 150, 300, 500, 750, 1200, 2000])
            need = s["spent"] + balance
            t = date(2026, 7, 25)
            chunks = []
            while need > 0:
                amt = min(need, rnd.choice([500, 1000, 1500, 2000]))
                chunks.append(amt)
                need -= amt
            for amt in chunks:
                txns.append((s["id"], None, "topup", amt, "Added via UPI", ts(t, 20)))
                t += timedelta(days=rnd.randint(10, 30))
                if t >= today:
                    t = today - timedelta(days=1)
            db.execute("UPDATE app_user SET wallet = ? WHERE user_id = ?", (balance, s["id"]))
        db.executemany("INSERT INTO wallet_txn (user_id, event_id, kind, amount, note, created_at) VALUES (?,?,?,?,?,?)",
                       sorted(txns, key=lambda t: t[5]))

        # Results for past competitive events
        for ev_id, d, price, cap, cat, is_past in events:
            if not is_past:
                continue
            attended = [r["user_id"] for r in db.execute(
                "SELECT user_id FROM registration WHERE event_id = ? AND status = 'attended' ORDER BY registration_id", (ev_id,))]
            title = db.execute("SELECT title FROM event WHERE event_id = ?", (ev_id,)).fetchone()["title"]
            fixed = {"Autumn Code Sprint": "Winner", "Robo Wars Qualifier": "Runner-up", "Murder at the Mess": "Special mention"}
            podium = rnd.sample([u for u in attended if u != demo["id"]], min(3, len(attended) - 1))
            for rank, uid in zip(RANKS, podium):
                if fixed.get(title) == rank:
                    uid = demo["id"]
                db.execute("INSERT OR IGNORE INTO achievement (user_id, event_id, title, rank, awarded_at) VALUES (?,?,?,?,?)",
                           (uid, ev_id, f"{rank}, {title}", rank, ts(d, 21)))
            if title in fixed and fixed[title] not in RANKS:
                db.execute("INSERT OR IGNORE INTO achievement (user_id, event_id, title, rank, awarded_at) VALUES (?,?,?,?,?)",
                           (demo["id"], ev_id, f"{fixed[title]}, {title}", fixed[title], ts(d, 21)))

        db.executemany("INSERT INTO notification (user_id, kind, message, created_at) VALUES (?,?,?,?)", [
            (demo["id"], "welcome", "Riviera'27 registrations are open. 37 events are waiting for you.", ts(today - timedelta(days=3), 9)),
            (demo["id"], "achievement", "You placed Runner-up at Robo Wars Qualifier. Certificate added to your profile.", ts(date(2026, 11, 15), 21)),
        ])
        db.commit()
