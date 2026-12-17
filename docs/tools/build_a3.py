"""Builds Assessment 3 diagrams: ER diagram (crow's foot), context diagram and DFDs
(Yourdon/DeMarco notation: circles = processes, squares = external entities,
open-ended rectangles = data stores, arrows = data flows)."""
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from diagram import build

OUT = Path(__file__).resolve().parents[1] / "A3_ER_DFD"

# ------------------------------------------------------------------ ER diagram
ENTITIES = {
    "Club": [("PK", "club_id", "INT"), ("", "name", "VARCHAR(100), unique")],
    "Student": [("PK", "student_id", "INT"), ("", "register_no", "VARCHAR(20), unique"),
                ("", "name", "VARCHAR(100)"), ("", "password_hash", "VARCHAR(255)"),
                ("FK", "coordinator_of_club_id", "INT, nullable")],
    "Event": [("PK", "event_id", "INT"), ("FK", "club_id", "INT"), ("", "title", "VARCHAR(150)"),
              ("", "event_date", "DATE"), ("", "start_time", "TIME"), ("", "end_time", "TIME"),
              ("", "venue", "VARCHAR(150)"), ("", "description", "TEXT"), ("", "seat_limit", "INT, > 0 (CR1)"),
              ("", "created_at", "DATETIME")],
    "Registration": [("PK", "registration_id", "INT"), ("FK", "student_id", "INT"), ("FK", "event_id", "INT"),
                     ("", "status", "ENUM(registered, attended,\ncancelled, no_show, waitlisted)"),
                     ("", "registered_at", "DATETIME"), ("", "status_changed_at", "DATETIME, nullable"),
                     ("", "reminder_sent_at", "DATETIME, nullable"),
                     ("", "promoted_at", "DATETIME, nullable (CR1)")],
}
# (parent, child, parent end, child end, label) - crow's foot ends
RELS = [
    ("Club", "Event", "one", "zero_many", "posts"),
    ("Club", "Student", "zero_one", "zero_many", "is coordinated by"),
    ("Student", "Registration", "one", "zero_many", "makes"),
    ("Event", "Registration", "one", "zero_many", "receives"),
]
GV_END = {"one": "teetee", "zero_one": "teeodot", "zero_many": "crowodot"}
DRAWIO_END = {"one": "ERmandOne", "zero_one": "ERzeroToOne", "zero_many": "ERzeroToMany"}


def er_png(base):
    lines = ['digraph ER {', '  graph [rankdir=LR, fontname="Helvetica", nodesep=1.0, ranksep=1.6, pad=0.4,'
             ' labelloc=t, fontsize=16, label="ER Diagram - Club Event Registration, post-Week 8 (crow\'s foot notation)"];',
             '  node [shape=plaintext, fontname="Helvetica", fontsize=11];',
             '  edge [fontname="Helvetica", fontsize=10, dir=both, color="#333333"];']
    for name, attrs in ENTITIES.items():
        rows = "".join(
            f'<tr><td align="left" width="30">{"<b>" + k + "</b>" if k else " "}</td><td align="left">'
            f'{"<u>" + a + "</u>" if k == "PK" else a}</td><td align="left">'
            f'<font color="#555555">{escape(t).replace(chr(10), "<br/>")}</font></td></tr>'
            for k, a, t in attrs)
        lines.append(f'  {name} [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" '
                     f'color="#335a8c"><tr><td colspan="3" bgcolor="#c9daf5"><b>{name}</b></td></tr>{rows}'
                     f'</table>>];')
    lines.append("  { rank=same; Club; Student; }")
    lines.append("  { rank=same; Event; Registration; }")
    for p, c, pe, ce, label in RELS:
        lines.append(f'  {p} -> {c} [arrowtail={GV_END[pe]}, arrowhead={GV_END[ce]}, label="{label}"];')
    lines.append("}")
    src = "\n".join(lines)
    (base.with_suffix(".dot")).write_text(src, encoding="utf-8")
    subprocess.run(["dot", "-Tpng", "-Gdpi=150", "-o", str(base.with_suffix(".png"))], input=src.encode(),
                   check=True)


def er_drawio(base):
    pos = {"Club": (40, 60), "Event": (520, 60), "Student": (40, 400), "Registration": (520, 400)}
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    ids = {}
    for name, attrs in ENTITIES.items():
        x, y = pos[name]
        h = 30 + 26 * len(attrs) + 10 * sum(t.count("\n") for _, _, t in attrs)
        ids[name] = name.lower()
        cells.append(f'<mxCell id="{ids[name]}" value="{name}" style="swimlane;fontStyle=1;childLayout=stackLayout;'
                     'horizontal=1;startSize=30;fillColor=#c9daf5;strokeColor=#335a8c;horizontalStack=0;'
                     'resizeParent=1;resizeLast=0;collapsible=0;html=1;" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="330" height="{h}" as="geometry"/></mxCell>')
        for i, (k, a, t) in enumerate(attrs):
            label = escape(f"{k + '  ' if k else '      '}{a} : {t.replace(chr(10), ' ')}")
            style = "text;html=0;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" + (
                "fontStyle=5;" if k == "PK" else "")
            cells.append(f'<mxCell id="{ids[name]}_{i}" value="{label}" style="{style}" vertex="1" '
                         f'parent="{ids[name]}"><mxGeometry y="{30 + 26 * i}" width="330" height="26" '
                         'as="geometry"/></mxCell>')
    for i, (p, c, pe, ce, label) in enumerate(RELS):
        cells.append(f'<mxCell id="r{i}" value="{label}" style="edgeStyle=orthogonalEdgeStyle;html=1;fontSize=11;'
                     f'startArrow={DRAWIO_END[pe]};endArrow={DRAWIO_END[ce]};startFill=0;endFill=0;'
                     f'labelBackgroundColor=#ffffff;" edge="1" parent="1" source="{ids[p]}" target="{ids[c]}">'
                     '<mxGeometry relative="1" as="geometry"/></mxCell>')
    cells.append('<mxCell id="title" value="ER Diagram - Club Event Registration, post-Week 8 (crow\'s foot notation)" '
                 'style="text;html=1;fontSize=16;fontStyle=1;" vertex="1" parent="1">'
                 '<mxGeometry x="40" y="10" width="700" height="30" as="geometry"/></mxCell>')
    base.with_suffix(".drawio").write_text(
        '<mxfile host="drawio"><diagram name="ER"><mxGraphModel grid="1" gridSize="10" page="1" '
        'pageWidth="1169" pageHeight="827"><root>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>\n",
        encoding="utf-8")


# ------------------------------------------------------------------ DFDs
STU = ("student", "Student", "entity")
COO = ("coord", "Club\nCoordinator", "entity")
D1 = ("d1", "D1  Students", "store")
D2 = ("d2", "D2  Clubs", "store")
D3 = ("d3", "D3  Events", "store")
D4 = ("d4", "D4  Registrations", "store")

DIAGRAMS = {
    "A3_Context_Diagram_Team5": dict(
        title="Context Diagram - Club Event Registration System",
        rankdir="LR", graph_attrs="ranksep=2.4, nodesep=0.8",
        nodes=[STU, ("p0", "0\nClub Event\nRegistration\nSystem", "bigprocess"), COO],
        edges=[
            ("student", "p0", "event selection\nregistration request\ncancellation request"),
            ("p0", "student", "upcoming events list\nregistration / cancellation result\nwaiting-list place, seat offered\nreminder"),
            ("coord", "p0", "event details with seat limit\nattendance marks\nlist and report requests"),
            ("p0", "coord", "event confirmation\nparticipant list and waiting list\nevent report"),
        ]),
    "A3_DFD_Level0_Team5": dict(
        title="DFD Level 0 - Club Event Registration System",
        rankdir="TB",
        nodes=[STU, COO, ("p1", "1.0\nManage\nevents", "process"), ("p2", "2.0\nManage\nregistrations", "process"),
               ("p3", "3.0\nSend\nreminders", "process"), ("p4", "4.0\nRecord\nattendance", "process"),
               ("p5", "5.0\nProvide lists\nand reports", "process"), D1, D2, D3, D4],
        edges=[
            ("coord", "p1", "event details (FR1)"), ("p1", "coord", "event confirmation"),
            ("d1", "p1", "coordinator's club"), ("p1", "d3", "new event"),
            ("student", "p2", "event selection\nregistration / cancellation\nrequest (FR2, FR3)"),
            ("p2", "student", "upcoming events and free seats\nresult, refusal or waiting-list place\nseat offered (CR1)"),
            ("d3", "p2", "event details, times\nand seat limit"), ("d2", "p2", "club name"),
            ("p2", "d4", "registration status\n(incl. waitlisted, promoted)"), ("d4", "p2", "existing\nregistration"),
            ("d3", "p3", "event start time"), ("d4", "p3", "registered students"),
            ("p3", "d4", "reminder sent time"), ("p3", "student", "reminder (FR6)"),
            ("coord", "p4", "attendance marks (FR5)"), ("p4", "coord", "attendance confirmation"),
            ("d3", "p4", "event end time"), ("p4", "d4", "attended / no-show"),
            ("coord", "p5", "list / report request\n(FR4, FR7)"), ("p5", "coord", "participant list\nevent report"),
            ("d1", "p5", "student details"), ("d3", "p5", "event details"), ("d4", "p5", "registrations"),
        ]),
    "A3_DFD_Level1_P1_Manage_Events_Team5": dict(
        title="DFD Level 1 - Process 1.0 Manage events",
        rankdir="LR",
        nodes=[COO, ("p11", "1.1\nVerify\ncoordinator", "process"), ("p12", "1.2\nValidate event\ndetails", "process"),
               ("p13", "1.3\nStore event", "process"), D1, D3],
        edges=[
            ("coord", "p11", "event details\nand seat limit"), ("d1", "p11", "coordinator's club"),
            ("p11", "p12", "event details\n+ club"), ("p12", "coord", "validation error"),
            ("p12", "p13", "valid event"), ("p13", "d3", "new event"), ("p13", "coord", "event confirmation"),
        ]),
    "A3_DFD_Level1_P2_Manage_Registrations_Team5": dict(
        title="DFD Level 1 - Process 2.0 Manage registrations",
        rankdir="LR",
        nodes=[STU, ("p21", "2.1\nList upcoming\nevents", "process"),
               ("p22", "2.2\nValidate\nregistration", "process"), ("p23", "2.3\nRecord\nregistration", "process"),
               ("p24", "2.4\nValidate\ncancellation", "process"), ("p25", "2.5\nRecord\ncancellation", "process"),
               ("p26", "2.6\nFill seat from\nwaiting list", "process"), D2, D3, D4],
        edges=[
            ("d3", "p21", "events not yet ended"), ("d2", "p21", "club name"),
            ("d4", "p21", "seats taken"), ("p21", "student", "upcoming events list\nwith free seats"),
            ("student", "p22", "registration request"), ("d3", "p22", "event times"),
            ("d4", "p22", "existing registration"), ("p22", "student", "refusal (S3, S6)"),
            ("p22", "p23", "valid request\n+ seat available?"), ("p23", "d4", "status = registered\nor waitlisted"),
            ("p23", "student", "confirmation or\nwaiting-list place (CR1)"),
            ("student", "p24", "cancellation request"), ("d3", "p24", "event start time"),
            ("d4", "p24", "current status"), ("p24", "student", "refusal (S5)"),
            ("p24", "p25", "valid request"), ("p25", "d4", "status = cancelled"),
            ("p25", "student", "cancellation confirmation"),
            ("p25", "p26", "freed seat"), ("d4", "p26", "first waitlisted"), ("p26", "d4", "status = registered\npromoted time"),
            ("p26", "student", "seat offered (CR1)"),
        ]),
    "A3_DFD_Level1_P3_Send_Reminders_Team5": dict(
        title="DFD Level 1 - Process 3.0 Send reminders",
        rankdir="LR",
        nodes=[("p31", "3.1\nFind events\nstarting within\none day", "process"),
               ("p32", "3.2\nSelect registered\nstudents", "process"), ("p33", "3.3\nIssue reminder", "process"),
               STU, D3, D4],
        edges=[
            ("d3", "p31", "event start times"), ("p31", "p32", "events due"), ("d4", "p32", "registered,\nnot yet reminded"),
            ("p32", "p33", "students to remind"), ("p33", "student", "reminder"), ("p33", "d4", "reminder sent time"),
        ]),
    "A3_DFD_Level1_P4_Record_Attendance_Team5": dict(
        title="DFD Level 1 - Process 4.0 Record attendance",
        rankdir="LR",
        nodes=[COO, ("p41", "4.1\nVerify event\ncoordinator", "process"), ("p42", "4.2\nMark attended", "process"),
               ("p43", "4.3\nRecord no-shows\nat event end", "process"), D1, D3, D4],
        edges=[
            ("coord", "p41", "attendance mark"), ("d1", "p41", "coordinator's club"), ("d3", "p41", "event's club"),
            ("p41", "coord", "access refusal (NFR4)"),
            ("p41", "p42", "verified mark"), ("d4", "p42", "registered student"), ("p42", "d4", "status = attended"),
            ("p42", "coord", "attendance confirmation"),
            ("d3", "p43", "event end time"), ("p43", "d4", "status = no-show"),
        ]),
    "A3_DFD_Level1_P5_Lists_and_Reports_Team5": dict(
        title="DFD Level 1 - Process 5.0 Provide lists and reports",
        rankdir="LR",
        nodes=[COO, ("p51", "5.1\nVerify event\ncoordinator", "process"),
               ("p52", "5.2\nPrepare\nparticipant list", "process"),
               ("p53", "5.3\nPrepare\nevent report", "process"), D1, D3, D4],
        edges=[
            ("coord", "p51", "list / report request"), ("d1", "p51", "coordinator's club"),
            ("d3", "p51", "event's club"), ("p51", "coord", "access refusal (NFR4)"),
            ("p51", "p52", "verified list request"), ("p51", "p53", "verified report request"),
            ("d4", "p52", "registrations"), ("d1", "p52", "student details"),
            ("p52", "coord", "participant list / download (FR4)"),
            ("d4", "p53", "registration statuses"), ("d3", "p53", "event details"),
            ("p53", "coord", "event report (FR7)"),
        ]),
    "A3_DFD_Level2_P2_2_Validate_Registration_Team5": dict(
        title="DFD Level 2 - Process 2.2 Validate registration",
        rankdir="LR",
        nodes=[STU, ("p221", "2.2.1\nCheck event\nexists", "process"),
               ("p222", "2.2.2\nCheck event\nnot ended", "process"),
               ("p223", "2.2.3\nCheck not already\nregistered", "process"),
               ("p224", "2.2.4\nCheck free\nseats (CR1)", "process"),
               ("p23", "2.3\nRecord\nregistration", "process"), D3, D4],
        edges=[
            ("student", "p221", "registration request"), ("d3", "p221", "event"),
            ("p221", "student", "event not found"),
            ("p221", "p222", "request + event"), ("d3", "p222", "event end time"),
            ("p222", "student", "refusal: event ended (S6)"),
            ("p222", "p223", "request"), ("d4", "p223", "existing registration"),
            ("p223", "student", "refusal: already\nregistered (S3, NFR2)"),
            ("p223", "p224", "request"), ("d3", "p224", "seat limit"), ("d4", "p224", "seats taken"),
            ("p224", "student", "refusal: full and\nstarted"),
            ("p224", "p23", "valid request +\nregistered / waitlisted"),
        ]),
    "A3_DFD_Level2_P2_4_Validate_Cancellation_Team5": dict(
        title="DFD Level 2 - Process 2.4 Validate cancellation",
        rankdir="LR",
        nodes=[STU, ("p241", "2.4.1\nFind active\nregistration", "process"),
               ("p242", "2.4.2\nCheck event\nnot started", "process"),
               ("p25", "2.5\nRecord\ncancellation", "process"), D3, D4],
        edges=[
            ("student", "p241", "cancellation request"), ("d4", "p241", "registration status\n(registered or waitlisted)"),
            ("p241", "student", "no active registration"),
            ("p241", "p242", "active registration"), ("d3", "p242", "event start time"),
            ("p242", "student", "refusal: event\nstarted (S5)"),
            ("p242", "p25", "valid request"),
        ]),
}


def main():
    er_base = OUT / "A3_ER_Diagram_Team5"
    er_png(er_base)
    er_drawio(er_base)
    for name, spec in DIAGRAMS.items():
        build(OUT / name, spec["nodes"], spec["edges"], rankdir=spec["rankdir"], title=spec["title"],
              graph_attrs=spec.get("graph_attrs", ""))


if __name__ == "__main__":
    main()
