"""Builds Assessment 5: low-fidelity wireframes (HTML source + one PNG per screen) and
storyboards (one PNG per user task) from the same frames.

Usage: python build_a5.py   (needs Google Chrome and Node.js with puppeteer-core; see README)
Set VARIANT=waitlist to build the post-Week-8 wireframes."""
import json
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VARIANT = os.environ.get("VARIANT", "baseline")
OUT = Path(__file__).resolve().parents[1] / "A5_Storyboard_UI"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

STUDENT_NAV = ["Upcoming events", "My registrations", "Sign out"]
COORD_NAV = ["Upcoming events", "My registrations", "My club", "Reports", "Sign out"]


def btn(t, kind=""):
    return f'<span class="btn {kind}">{t}</span>'


def msg(t, kind):
    return f'<div class="msg {kind}">{t}</div>'


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def field(label, value="", tall=False):
    return f'<div class="field"><div class="lbl">{label}</div><div class="box{" tall" if tall else ""}">{value}</div></div>'


EVENT_CARD = ("<div class='card'><p><b>Club:</b> [club]</p><p><b>Date:</b> [date] &nbsp; <b>Time:</b> "
              "[start]–[end]</p><p><b>Venue:</b> [venue]</p><p>[description]</p>{status}<p>"
              + btn("Register") + " " + btn("Cancel registration", "grey") + "</p></div>")
WAIT = VARIANT == "waitlist"
SEATS = "<p><b>Seats:</b> [taken] / [limit]</p>" if WAIT else ""
EVENT_CARD = EVENT_CARD.replace("<p><b>Venue:</b> [venue]</p>", "<p><b>Venue:</b> [venue]</p>" + SEATS)

FRAMES = [
    ("W01", "Sign in", "NFR1", None,
     "<h1>Sign in</h1><div class='card narrow'>" + field("Register number") + field("Password")
     + btn("Sign in") + "</div>"),
    ("W02", "Upcoming events", "FR2, NFR3", STUDENT_NAV,
     "<h1>Upcoming events</h1>" + table(["Event", "Club", "Date", "Time", "Venue"] + (["Seats"] if WAIT else []),
                                        [["<u>[event title]</u>", "[club]", "[date]", "[time]", "[venue]"]
                                         + (["[free] free"] if WAIT else [])] * 4)),
    ("W03", "Event details", "S2, S4, FR2, FR3", STUDENT_NAV,
     "<h1>[Event title]</h1>" + EVENT_CARD.format(status="")),
    ("W04", "Registration confirmed", "S2, FR2", STUDENT_NAV,
     msg("You are registered for this event.", "ok") + "<h1>[Event title]</h1>"
     + EVENT_CARD.format(status="<p><b>Your registration:</b> Registered</p>")),
    ("W05", "Refusal: already registered", "S3, NFR2", STUDENT_NAV,
     msg("Registration refused: you have already registered for this event.", "err") + "<h1>[Event title]</h1>"
     + EVENT_CARD.format(status="<p><b>Your registration:</b> Registered</p>")),
    ("W06", "Refusal: event already started", "S5, FR3", STUDENT_NAV,
     msg("Cancellation refused: this event has already started.", "err") + "<h1>[Event title]</h1>"
     + EVENT_CARD.format(status="<p><b>Your registration:</b> Registered</p>")),
    ("W07", "Refusal: event has ended", "S6, FR2", STUDENT_NAV,
     msg("Registration refused: this event has already ended.", "err") + "<h1>[Event title]</h1>"
     + EVENT_CARD.format(status="")),
    ("W08", "Cancellation confirmed", "S4, FR3", STUDENT_NAV,
     msg("Your registration has been cancelled.", "ok") + "<h1>[Event title]</h1>"
     + EVENT_CARD.format(status="<p><b>Your registration:</b> Cancelled</p>")),
    ("W09", "My registrations with reminder", "S7, FR6", STUDENT_NAV,
     "<h1>My registrations</h1>" + msg("Reminder: <b>[event title]</b> starts on [date] at [time], [venue].", "rem")
     + table(["Event", "Club", "Date", "Time", "Status"],
             [["<u>[event title]</u>", "[club]", "[date]", "[time]", "Registered"],
              ["<u>[event title]</u>", "[club]", "[date]", "[time]", "Attended"]])),
    ("W10", "Coordinator: club events", "FR1, FR4, FR7", COORD_NAV,
     "<h1>[Club name]</h1><p>" + btn("Create event") + "</p>"
     + table(["Event", "Date", "Time", "Venue", ""],
             [["[event title]", "[date]", "[time]", "[venue]", "<u>Participants</u> · <u>Report</u>"]] * 3)),
    ("W11", "Create event", "S1, FR1", COORD_NAV,
     "<h1>Create event</h1><div class='card narrow'>" + field("Title") + field("Date") + field("Start time")
     + field("End time") + field("Venue") + (field("Seat limit") if WAIT else "") + field("Description", tall=True)
     + btn("Post event") + "</div>"),
    ("W12", "Participant list and attendance", "S8, S9, FR4, FR5", COORD_NAV,
     "<h1>Participants: [event title]</h1><p>[date], [time], [venue]</p><p>" + btn("Download list (CSV)") + " "
     + btn("Event report", "grey") + "</p>"
     + table(["Register number", "Name", "Status", "Attendance"],
             [["[reg. no]", "[name]", "Registered", btn("Mark attended")],
              ["[reg. no]", "[name]", "Attended", ""],
              ["[reg. no]", "[name]", "Registered", btn("Mark attended")]])
     + ("<h2>Waiting list</h2>" + table(["Position", "Register number", "Name"],
                                         [["1", "[reg. no]", "[name]"], ["2", "[reg. no]", "[name]"]])
        if WAIT else "")),
    ("W13", "Event report", "S10, FR7", COORD_NAV,
     "<h1>Report: [event title]</h1><p>[date], [time] · Ended</p>"
     + table(["Status", "Students"], [["Registered", "[n]"], ["Attended", "[n]"], ["Cancelled", "[n]"],
                                      ["No-show", "[n]"]] + ([["Waitlisted", "[n]"]] if WAIT else [])
             + [["<b>Total registrations</b>", "<b>[n]</b>"]])),
    ("W14", "Reports overview", "S10, FR7", COORD_NAV,
     "<h1>Event reports</h1>" + table(["Event", "Date", "Total", "Registered", "Attended", "Cancelled", "No-show"]
                                      + (["Waitlisted"] if WAIT else []),
                                      [["<u>[event title]</u>", "[date]"] + ["[n]"] * (6 if WAIT else 5)] * 3)),
    ("W15", "Access denied", "S9, NFR4", COORD_NAV,
     "<h1>Access denied</h1>" + msg("Access denied: only this event's club coordinator can see this.", "err")),
]
if WAIT:
    FRAMES += [
        ("W16", "Event full: joined waiting list", "CR1", STUDENT_NAV,
         msg("This event is full. You are number [n] on the waiting list.", "rem") + "<h1>[Event title]</h1>"
         + EVENT_CARD.format(status="<p><b>Your registration:</b> Waitlisted (position [n])</p>")),
        ("W17", "Seat offered from waiting list", "CR1", STUDENT_NAV,
         "<h1>My registrations</h1>" + msg("A seat became free: you are now registered for <b>[event title]</b>.",
                                            "ok")
         + table(["Event", "Club", "Date", "Time", "Status"],
                 [["<u>[event title]</u>", "[club]", "[date]", "[time]", "Registered"]])),
    ]

STORYBOARDS = [
    ("SB1", "Create an event (S1, FR1)", ["W01", "W10", "W11", "W12", "W02"],
     ["Coordinator signs in", "Opens own club, presses Create event", "Fills title, date, time, venue, description",
      "Event is created; participant list opens", "Event appears in upcoming events"]),
    ("SB2", "Browse and register (S2, S3, S6, FR2)", ["W02", "W03", "W04", "W05", "W07"],
     ["Student browses upcoming events", "Opens an event", "Presses Register: confirmed (S2)",
      "Presses Register again: refused (S3)", "Ended event: refused (S6)"]),
    ("SB3", "Cancel (S4, S5, FR3)", ["W09", "W03", "W08", "W06"],
     ["Student opens My registrations", "Opens the event, presses Cancel", "Before start: cancelled (S4)",
      "After start: refused (S5)"]),
    ("SB4", "Receive a reminder (S7, FR6)", ["W01", "W09"],
     ["One day before, student signs in", "Reminder shown on My registrations"]),
    ("SB5", "Mark attendance (S8, FR5)", ["W10", "W12", "W13"],
     ["Coordinator opens club events at the door", "Marks each arriving student as attended",
      "After the end, the rest show as no-shows"]),
    ("SB6", "Download the participant list (S9, FR4, NFR4)", ["W10", "W12", "W15"],
     ["Coordinator opens Participants", "Presses Download list (CSV)", "Another club's coordinator: access denied"]),
    ("SB7", "View the event report (S10, FR7)", ["W10", "W14", "W13"],
     ["Coordinator opens Reports", "Sees every event's numbers", "Opens one event's report"]),
]
if WAIT:
    STORYBOARDS += [
        ("SB8", "Register for a full event, then get a seat (CR1)", ["W02", "W03", "W16", "W08", "W17"],
         ["Student sees 0 seats free", "Opens the event, presses Register", "Placed on the waiting list",
          "A registered student cancels (S4)", "First on the waiting list is registered"]),
    ]

CSS = """
body{font-family:Helvetica,Arial,sans-serif;background:#ddd;margin:0;padding:20px;color:#222}
.frame{width:760px;height:480px;background:#fff;border:2px solid #444;margin:0 0 30px 0;position:relative;overflow:hidden}
.cap{background:#444;color:#fff;font-size:13px;padding:4px 8px}
.bar{background:#888;color:#fff;font-size:13px;padding:8px 12px;display:flex;justify-content:space-between}
.bar span{margin-left:12px;text-decoration:underline}
.main{padding:12px 24px}
h1{font-size:20px;margin:6px 0 10px}h2{font-size:15px;margin:10px 0 6px}
p{margin:5px 0;font-size:12px}
.card{border:1px solid #888;padding:8px 14px}.narrow{width:300px}
.field{margin-bottom:7px}.lbl{font-size:11px;font-weight:bold}.box{border:1px solid #888;height:20px;background:#f6f6f6}
.tall{height:38px}
.btn{display:inline-block;border:1px solid #333;background:#bbb;padding:3px 10px;font-size:12px;border-radius:3px}
.btn.grey{background:#e4e4e4}
table{border-collapse:collapse;width:100%;font-size:11px}th,td{border:1px solid #999;padding:4px 6px;text-align:left}
th{background:#eee}
.msg{border:1px dashed #333;padding:6px 10px;font-size:12px;margin-bottom:6px}
.ok{background:#e8e8e8}.err{background:#d0d0d0;font-weight:bold}.rem{background:#f0f0f0;font-style:italic}
"""


def html():
    parts = [f"<!doctype html><html><head><meta charset='utf-8'><title>Wireframes - Club Event Registration"
             f"</title><style>{CSS}</style></head><body>"]
    for fid, title, refs, nav, body in FRAMES:
        bar = ""
        if nav:
            bar = ("<div class='bar'><b>Club Event Registration</b><div>"
                   + "".join(f"<span>{n}</span>" for n in nav) + "</div></div>")
        parts.append(f"<div class='frame' id='{fid}'><div class='cap'>{fid} {title} &nbsp;|&nbsp; {refs}</div>"
                     f"{bar}<div class='main'>{body}</div></div>")
    parts.append("</body></html>")
    return "".join(parts)


SHOT_JS = """
const puppeteer = require('puppeteer-core');
(async () => {
  const [src, out, ids] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4])];
  const br = await puppeteer.launch({executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox']});
  const p = await br.newPage();
  await p.setViewport({width: 820, height: 600, deviceScaleFactor: 2});
  await p.goto('file://' + src);
  for (const id of ids) { const el = await p.$('#' + id); await el.screenshot({path: out + '/' + id + '.png'}); }
  await br.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def storyboard(sid, title, frames, captions, tmp):
    imgs = [Image.open(tmp / f"{f}.png") for f in frames]
    tw, th = 520, int(520 * imgs[0].height / imgs[0].width)
    cols = min(3, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    gap, cap_h, head = 60, 70, 80
    W = cols * tw + (cols + 1) * gap
    H = head + rows * (th + cap_h + 40) + 20
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)
    d.text((gap, 25), f"Storyboard {sid}: {title}", font=ImageFont.truetype(FB, 30), fill="#111")
    f = ImageFont.truetype(FR, 19)
    fb = ImageFont.truetype(FB, 19)
    for i, (img, cap) in enumerate(zip(imgs, captions)):
        r, c = divmod(i, cols)
        x = gap + c * (tw + gap)
        y = head + r * (th + cap_h + 40)
        sheet.paste(img.resize((tw, th)), (x, y))
        d.rectangle([x, y, x + tw, y + th], outline="#333", width=2)
        d.text((x, y + th + 8), f"{i + 1}. {frames[i]}", font=fb, fill="#111")
        words, line, ly = cap.split(), "", y + th + 32
        for w in words:
            if d.textlength(line + " " + w, font=f) > tw:
                d.text((x, ly), line.strip(), font=f, fill="#333")
                line, ly = w, ly + 22
            else:
                line += " " + w
        d.text((x, ly), line.strip(), font=f, fill="#333")
        if i + 1 < len(imgs) and c + 1 < cols:
            ax, ay = x + tw + 8, y + th // 2
            d.line([ax, ay, ax + gap - 16, ay], fill="#111", width=4)
            d.polygon([(ax + gap - 16, ay - 10), (ax + gap - 4, ay), (ax + gap - 16, ay + 10)], fill="#111")
    sheet.save(OUT / f"A5_Storyboard_{sid}_Team5.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wf = OUT / "wireframes"
    wf.mkdir(exist_ok=True)
    src = OUT / "A5_Wireframes_Team5.html"
    src.write_text(html(), encoding="utf-8")
    js = Path(os.environ.get("PUPPETEER_DIR", "/tmp/pp")) / "a5shot.js"
    js.write_text(SHOT_JS)
    subprocess.run(["node", str(js), str(src), str(wf), json.dumps([f[0] for f in FRAMES])], check=True,
                   cwd=js.parent)
    for fid, title, *_ in FRAMES:
        p = wf / f"{fid}.png"
        p.rename(wf / f"A5_{fid}_{title.replace(':', '').replace(' ', '_')}_Team5.png")
    tmp = {f[0]: next(wf.glob(f"A5_{f[0]}_*")) for f in FRAMES}
    for sid, title, frames, caps in STORYBOARDS:
        for fr in frames:
            (wf / f"{fr}.png").write_bytes(tmp[fr].read_bytes())
        storyboard(sid, title, frames, caps, wf)
    for f in wf.glob("W*.png"):
        f.unlink()


if __name__ == "__main__":
    main()
