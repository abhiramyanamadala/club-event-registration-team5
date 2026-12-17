"""Builds A2_Estimate_Sheet_Team5.xlsx (function points, COCOMO, planning poker, schedule)."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parents[1] / "A2_WBS_Estimation" / "A2_Estimate_Sheet_Team5.xlsx"
APP_LOC = 772  # non-blank, non-comment lines in clubevents/ (Python, SQL, HTML, CSS) on week8-baseline

HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="335A8C")
TITLE = Font(bold=True, size=14)
BOLD = Font(bold=True)
INPUT_FILL = PatternFill("solid", fgColor="FFF3C4")
RESULT_FILL = PatternFill("solid", fgColor="E3F9E5")
thin = Side(style="thin", color="9FB3C8")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")


def header(ws, row, values, col=1):
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=col + i, value=v)
        c.font, c.fill, c.border, c.alignment = HEAD, HEAD_FILL, BOX, Alignment(wrap_text=True, vertical="center")


def boxed(ws, rng):
    for row in ws[rng]:
        for c in row:
            c.border = BOX
            if c.alignment is None or not c.alignment.wrap_text:
                c.alignment = WRAP


def widths(ws, values):
    for i, w in enumerate(values, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def sheet_overview(wb):
    ws = wb.active
    ws.title = "Overview"
    widths(ws, [28, 100])
    ws["A1"] = "Club Event Registration (P5) - Size, Effort and Schedule Estimate"
    ws["A1"].font = TITLE
    rows = [
        ("Course", "BCSE301P Software Engineering Lab (slot L13+L14), Winter Semester 2026-27"),
        ("Faculty", "Dr. Kalaavathi B"),
        ("Team", "Team 5: Aryan Nair (24BDS0320), Sai Yatin (24BCE2327), Abhiram (24BDS0322), "
                 "Navaneeth (24BDS0295), Keshav (24BCE2919)"),
        ("Scope", "Original requirements FR1-FR7 and NFR1-NFR4, scenarios S1-S10, data items Student, Club, "
                  "Event and Registration. The Week 8 change request (seat limit and waiting list) is not included."),
        ("Process model", "Agile (Scrum-style sprints), four two-week sprints."),
        ("Sheet: FP_Count", "Unadjusted function points (IFPUG method): data functions (ILF, EIF) and "
                            "transactional functions (EI, EO, EQ) with DET, FTR and RET counts, complexity and weight."),
        ("Sheet: VAF", "Fourteen general system characteristics, value adjustment factor and adjusted function points."),
        ("Sheet: COCOMO", "Basic COCOMO (Boehm, 1981), organic mode: effort, development time and average staffing."),
        ("Sheet: Planning_Poker", "Story points per user story (one per scenario) with one vote column per team member."),
        ("Sheet: Schedule_Gantt", "Schedule of the four-sprint plan as a weekly Gantt chart."),
        ("Cell colours", "Yellow cells are inputs. Green cells are calculated results. Every result is a visible formula."),
    ]
    for i, (k, v) in enumerate(rows, start=3):
        ws.cell(row=i, column=1, value=k).font = BOLD
        ws.cell(row=i, column=2, value=v).alignment = WRAP
    boxed(ws, f"A3:B{2 + len(rows)}")


def sheet_fp(wb):
    ws = wb.create_sheet("FP_Count")
    widths(ws, [7, 9, 40, 8, 8, 10, 13, 9, 60])
    ws["A1"] = "Function Point Count (IFPUG)"
    ws["A1"].font = TITLE

    # Weight table
    ws["K3"] = "IFPUG weights"
    ws["K3"].font = BOLD
    header(ws, 4, ["Type", "Low", "Average", "High"], col=11)
    weights = [("EI", 3, 4, 6), ("EO", 4, 5, 7), ("EQ", 3, 4, 6), ("ILF", 7, 10, 15), ("EIF", 5, 7, 10)]
    for i, row in enumerate(weights, start=5):
        for j, v in enumerate(row):
            ws.cell(row=i, column=11 + j, value=v)
    boxed(ws, "K5:N9")
    for col, w in zip("KLMN", [8, 8, 9, 8]):
        ws.column_dimensions[col].width = w

    ws["K11"] = "Complexity rules used"
    ws["K11"].font = BOLD
    rules = [
        "EI: FTR 0-1 -> DET 1-15 Low, 16+ Average; FTR 2 -> DET 1-4 Low, 5-15 Average, 16+ High; "
        "FTR 3+ -> DET 1-4 Average, 5+ High.",
        "EO/EQ: FTR 0-1 -> DET 1-19 Low, 20+ Average; FTR 2-3 -> DET 1-5 Low, 6-19 Average, 20+ High; "
        "FTR 4+ -> DET 1-5 Average, 6+ High.",
        "ILF/EIF: RET 1 -> DET 1-50 Low, 51+ Average; RET 2-5 -> DET 1-19 Low, 20-50 Average, 51+ High; "
        "RET 6+ -> DET 1-19 Average, 20+ High.",
    ]
    for i, r in enumerate(rules, start=12):
        ws.cell(row=i, column=11, value=r).alignment = WRAP
        ws.merge_cells(start_row=i, start_column=11, end_row=i, end_column=14)
        ws.row_dimensions[i].height = 48

    header(ws, 3, ["ID", "Req.", "Function", "Type", "DET", "FTR / RET", "Complexity", "Weight",
                   "Elements counted"])
    data = [
        ("D1", "Data", "Student", "ILF", 5, 1, "student_id, register_no, name, password_hash, coordinator_of_club_id"),
        ("D2", "Data", "Club", "ILF", 2, 1, "club_id, name"),
        ("D3", "Data", "Event", "ILF", 9, 1, "event_id, club_id, title, event_date, start_time, end_time, venue, "
                                              "description, created_at"),
        ("D4", "Data", "Registration", "ILF", 7, 1, "registration_id, student_id, event_id, status, registered_at, "
                                                     "status_changed_at, reminder_sent_at"),
        ("T1", "FR1", "Create event (S1)", "EI", 7, 2, "DET: title, date, start time, end time, venue, description, "
                                                       "message. FTR: Event, Student"),
        ("T2", "FR2", "Browse upcoming events", "EQ", 7, 2, "DET: title, club, date, start, end, venue, selection. "
                                                             "FTR: Event, Club"),
        ("T3", "FR2", "Register for an event (S2, S3, S6)", "EI", 4, 3, "DET: event, student, action, message. "
                                                                        "FTR: Event, Registration, Student"),
        ("T4", "FR3", "Cancel registration (S4, S5)", "EI", 3, 2, "DET: event, action, message. "
                                                                   "FTR: Event, Registration"),
        ("T5", "FR4", "View participant list (S9)", "EQ", 5, 3, "DET: register no, name, status, event, selection. "
                                                                 "FTR: Event, Registration, Student"),
        ("T6", "FR4", "Download participant list (S9)", "EO", 4, 3, "DET: register no, name, status, registered at. "
                                                                     "FTR: Event, Registration, Student"),
        ("T7", "FR5", "Mark attendance (S8)", "EI", 3, 2, "DET: registration, action, message. "
                                                           "FTR: Event, Registration"),
        ("T8", "FR5", "Record no-shows at event end (S8)", "EI", 2, 2, "DET: event end time, status. "
                                                                        "FTR: Event, Registration"),
        ("T9", "FR6", "Send reminder one day before (S7)", "EO", 5, 3, "DET: student, title, date, time, venue. "
                                                                        "FTR: Event, Registration, Student"),
        ("T10", "FR7", "Event report (S10)", "EO", 7, 2, "DET: title, date, registered, attended, cancelled, "
                                                          "no-show, total. FTR: Event, Registration"),
    ]
    first = 4
    for i, (fid, req, name, typ, det, ftr, note) in enumerate(data, start=first):
        ws.cell(row=i, column=1, value=fid)
        ws.cell(row=i, column=2, value=req)
        ws.cell(row=i, column=3, value=name)
        ws.cell(row=i, column=4, value=typ)
        for col, v in ((5, det), (6, ftr)):
            c = ws.cell(row=i, column=col, value=v)
            c.fill = INPUT_FILL
        d, f = f"E{i}", f"F{i}"
        ei = (f'IF({f}<=1,IF({d}<=15,"Low","Average"),IF({f}=2,IF({d}<=4,"Low",IF({d}<=15,"Average","High")),'
              f'IF({d}<=4,"Average","High")))')
        eo = (f'IF({f}<=1,IF({d}<=19,"Low","Average"),IF({f}<=3,IF({d}<=5,"Low",IF({d}<=19,"Average","High")),'
              f'IF({d}<=5,"Average","High")))')
        ilf = (f'IF({f}<=1,IF({d}<=50,"Low","Average"),IF({f}<=5,IF({d}<=19,"Low",IF({d}<=50,"Average","High")),'
               f'IF({d}<=19,"Average","High")))')
        ws.cell(row=i, column=7, value=f'=IF(D{i}="EI",{ei},IF(OR(D{i}="EO",D{i}="EQ"),{eo},{ilf}))')
        ws.cell(row=i, column=8, value=f'=INDEX($L$5:$N$9,MATCH(D{i},$K$5:$K$9,0),'
                                       f'MATCH(G{i},$L$4:$N$4,0))').fill = RESULT_FILL
        ws.cell(row=i, column=9, value=note)
    last = first + len(data) - 1
    boxed(ws, f"A{first}:I{last}")

    s = last + 2
    ws.cell(row=s, column=3, value="Summary by type").font = BOLD
    header(ws, s + 1, ["", "", "Type", "Count", "", "", "", "Points"])
    for k, typ in enumerate(["ILF", "EIF", "EI", "EO", "EQ"]):
        r = s + 2 + k
        ws.cell(row=r, column=3, value=typ)
        ws.cell(row=r, column=4, value=f'=COUNTIF($D${first}:$D${last},C{r})')
        ws.cell(row=r, column=8, value=f'=SUMIF($D${first}:$D${last},C{r},$H${first}:$H${last})')
    tr = s + 7
    ws.cell(row=tr, column=3, value="Unadjusted function points (UFP)").font = BOLD
    c = ws.cell(row=tr, column=8, value=f"=SUM(H{s + 2}:H{s + 6})")
    c.font, c.fill = BOLD, RESULT_FILL
    boxed(ws, f"C{s + 2}:H{tr}")
    ws.cell(row=tr + 2, column=3, value="No external interface files (EIF) are used: the system keeps all four "
                                         "data items itself and reads no data kept by another system.").alignment = WRAP
    ws.merge_cells(start_row=tr + 2, start_column=3, end_row=tr + 2, end_column=9)
    ws.freeze_panes = "A4"
    return f"FP_Count!H{tr}"


def sheet_vaf(wb, ufp_ref):
    ws = wb.create_sheet("VAF")
    widths(ws, [5, 36, 10, 80])
    ws["A1"] = "Value Adjustment Factor (14 general system characteristics, rated 0-5)"
    ws["A1"].font = TITLE
    header(ws, 3, ["No.", "Characteristic", "Rating", "Reason"])
    gscs = [
        ("Data communications", 3, "Students and coordinators use the system online through a browser."),
        ("Distributed data processing", 0, "All processing and data are on one application server."),
        ("Performance", 3, "NFR1 (register within 30 s) and NFR3 (list loads within 2 s) set response targets."),
        ("Heavily used configuration", 1, "Ordinary server; no special hardware constraints are stated."),
        ("Transaction rate", 3, "NFR3: 200 students using the event list at the same time."),
        ("Online data entry", 5, "All events, registrations and attendance are entered online."),
        ("End-user efficiency", 3, "NFR1 requires a quick registration flow for students."),
        ("Online update", 3, "Registrations and attendance update the database online; NFR2 needs integrity."),
        ("Complex processing", 1, "Simple rules: time checks (S5, S6), duplicate check (S3), access check (NFR4)."),
        ("Reusability", 1, "The system is built for this one client."),
        ("Installation ease", 1, "Simple setup; no conversion from an earlier system."),
        ("Operational ease", 2, "Reminders (S7) and no-shows (S8) run automatically without an operator."),
        ("Multiple sites", 0, "One installation used by all clubs."),
        ("Facilitate change", 3, "A change request is expected in Week 8, so the design must allow change."),
    ]
    for i, (name, rating, why) in enumerate(gscs, start=4):
        ws.cell(row=i, column=1, value=i - 3)
        ws.cell(row=i, column=2, value=name)
        ws.cell(row=i, column=3, value=rating).fill = INPUT_FILL
        ws.cell(row=i, column=4, value=why)
    boxed(ws, "A4:D17")
    rows = [
        ("Total degree of influence (TDI)", "=SUM(C4:C17)"),
        ("Value adjustment factor VAF = 0.65 + 0.01 x TDI", "=0.65+0.01*C19"),
        ("Unadjusted function points (UFP)", f"={ufp_ref}"),
        ("Adjusted function points AFP = UFP x VAF", "=C21*C20"),
    ]
    for i, (label, formula) in enumerate(rows, start=19):
        ws.cell(row=i, column=2, value=label).font = BOLD
        c = ws.cell(row=i, column=3, value=formula)
        c.fill, c.font = RESULT_FILL, BOLD
    ws["C20"].number_format = "0.00"
    ws["C22"].number_format = "0.0"
    boxed(ws, "B19:C22")
    return "VAF!C22"


def sheet_cocomo(wb, afp_ref):
    ws = wb.create_sheet("COCOMO")
    widths(ws, [52, 14, 70])
    ws["A1"] = "Effort and Schedule - Basic COCOMO, Organic Mode"
    ws["A1"].font = TITLE
    header(ws, 3, ["Item", "Value", "Formula / source"])
    rows = [
        ("Adjusted function points (AFP)", f"={afp_ref}", "From sheet VAF", "0.0", False),
        ("Lines of application code in the working slice", APP_LOC,
         "Non-blank, non-comment lines in clubevents/ (Python, SQL, HTML templates, CSS), branch week8-baseline",
         "0", True),
        ("Lines of code per function point", "=B5/B4", "Ratio observed for this project (B5 / B4)", "0.0", False),
        ("Size (KLOC)", "=B4*B6/1000", "AFP x LOC per FP / 1000", "0.000", False),
        ("Constant a (organic)", 2.4, "Boehm (1981), organic mode", "0.00", True),
        ("Exponent b (organic)", 1.05, "Boehm (1981), organic mode", "0.00", True),
        ("Constant c (organic)", 2.5, "Boehm (1981), organic mode", "0.00", True),
        ("Exponent d (organic)", 0.38, "Boehm (1981), organic mode", "0.00", True),
        ("Effort E (person-months)", "=B8*B7^B9", "E = a x (KLOC)^b", "0.00", False),
        ("Development time TDEV (months)", "=B10*B12^B11", "TDEV = c x E^d", "0.00", False),
        ("Average staffing (persons)", "=B12/B13", "E / TDEV", "0.00", False),
        ("Productivity (LOC per person-month)", "=B5/B12", "Lines of code / E", "0", False),
        ("Effort in person-hours", "=B12*152", "E x 152 hours per person-month (Boehm)", "0", False),
        ("Planned duration (weeks)", 8, "Four two-week sprints (Assessment 1 sprint plan)", "0", True),
        ("Team size (persons)", 5, "Team 5", "0", True),
        ("Hours per person per week needed to fit the plan", "=B16/(B17*B18)",
         "Person-hours / (weeks x team size)", "0.0", False),
    ]
    for i, (label, val, src, fmt, is_input) in enumerate(rows, start=4):
        ws.cell(row=i, column=1, value=label)
        c = ws.cell(row=i, column=2, value=val)
        c.number_format = fmt
        c.fill = INPUT_FILL if is_input else RESULT_FILL
        ws.cell(row=i, column=3, value=src)
    boxed(ws, f"A4:C{3 + len(rows)}")
    n = 5 + len(rows)
    notes = [
        "Mode choice: organic, because the team is small, the problem is well understood and the requirements "
        "are stable (Assessment 1 comparison, requirement stability weight 25%).",
        "Size choice: the lines-of-code-per-function-point ratio is taken from this project's own code, so the "
        "COCOMO size is tied to the function point count above.",
    ]
    for k, t in enumerate(notes):
        ws.cell(row=n + k, column=1, value=t).alignment = WRAP
        ws.merge_cells(start_row=n + k, start_column=1, end_row=n + k, end_column=3)
        ws.row_dimensions[n + k].height = 32


MEMBERS = ["Aryan Nair", "Sai Yatin", "Abhiram", "Navaneeth", "Keshav"]


def sheet_poker(wb):
    ws = wb.create_sheet("Planning_Poker")
    widths(ws, [6, 58, 9, 11, 9, 11, 11, 11, 11, 11, 13, 30])
    ws["A1"] = "Planning Poker - Story Points per User Story (scale 1, 2, 3, 5, 8, 13)"
    ws["A1"].font = TITLE
    header(ws, 3, ["ID", "User story", "Scenario", "Requirement", "Sprint"] + MEMBERS + ["Agreed points",
                                                                                      "Discussion notes"])
    stories = [
        ("US1", "As a coordinator, I want to post an event with title, date, time, venue and description so that "
                "it appears in the list of upcoming events.", "S1", "FR1", 1),
        ("US2", "As a student, I want to open an upcoming event and register so that I appear in the "
                "coordinator's list.", "S2", "FR2", 1),
        ("US3", "As a student, I am refused if I try to register again for the same event.", "S3", "FR2, NFR2", 1),
        ("US4", "As a student, I want to cancel before the event starts so that I leave the list.", "S4", "FR3", 1),
        ("US5", "As a student, I am refused if I try to cancel after the event has started.", "S5", "FR3", 1),
        ("US6", "As a student, I am refused if I try to register for an event that has ended.", "S6", "FR2", 1),
        ("US7", "As a registered student, I get a reminder one day before the event.", "S7", "FR6", 2),
        ("US8", "As a coordinator, I mark each student who comes as attended; the rest count as no-shows when "
                "the event ends.", "S8", "FR5", 2),
        ("US9", "As a coordinator, I download the list of registered students; another club's coordinator "
                "cannot see it.", "S9", "FR4, NFR4", 3),
        ("US10", "As a coordinator, I view registrations and attendance for each event.", "S10", "FR7", 3),
    ]
    for i, (sid, text, sc, req, sprint) in enumerate(stories, start=4):
        for col, v in enumerate([sid, text, sc, req, sprint], start=1):
            ws.cell(row=i, column=col, value=v)
        for col in range(6, 11):
            ws.cell(row=i, column=col).fill = INPUT_FILL
        ws.cell(row=i, column=11, value=f'=IF(COUNT(F{i}:J{i})<5,"",IF(MAX(F{i}:J{i})=MIN(F{i}:J{i}),'
                                        f'MAX(F{i}:J{i}),"Re-vote"))').fill = RESULT_FILL
        ws.row_dimensions[i].height = 32
    last = 3 + len(stories)
    boxed(ws, f"A4:L{last}")
    dv_note = last + 2
    ws.cell(row=dv_note, column=2, value="Each member enters a vote; when all five votes match, the agreed "
                                          "points appear. If they differ, the highest and lowest voters explain "
                                          "their reasons and the team votes again.").alignment = WRAP
    ws.row_dimensions[dv_note].height = 44
    s = dv_note + 2
    header(ws, s, ["", "Sprint", "Stories", "Points"])
    for k in range(1, 5):
        r = s + k
        ws.cell(row=r, column=2, value=f"Sprint {k}")
        ws.cell(row=r, column=3, value=f"=COUNTIF($E$4:$E${last},{k})")
        ws.cell(row=r, column=4, value=f"=SUMIF($E$4:$E${last},{k},$K$4:$K${last})").fill = RESULT_FILL
    ws.cell(row=s + 5, column=2, value="Total").font = BOLD
    ws.cell(row=s + 5, column=3, value=f"=SUM(C{s + 1}:C{s + 4})")
    ws.cell(row=s + 5, column=4, value=f"=SUM(D{s + 1}:D{s + 4})").fill = RESULT_FILL
    boxed(ws, f"B{s + 1}:D{s + 5}")
    ws.cell(row=s + 7, column=2, value="Sprint 4 holds integration, stabilisation, baseline testing and "
                                       "documentation; it has no new user stories.").alignment = WRAP
    ws.freeze_panes = "C4"


def sheet_gantt(wb):
    ws = wb.create_sheet("Schedule_Gantt")
    widths(ws, [7, 48, 22, 8, 10] + [6] * 8)
    ws["A1"] = "Schedule - Four-Sprint Plan (Weeks 1 to 8)"
    ws["A1"].font = TITLE
    header(ws, 3, ["WBS", "Task", "Scenarios / requirements", "Start week", "Duration (weeks)"]
           + [f"W{w}" for w in range(1, 9)])
    tasks = [
        ("1.3.1", "Sprint 1: events, register, cancel", "S1-S6; FR1-FR3; NFR2", 1, 2),
        ("", "Create event and upcoming list", "S1; FR1, FR2", 1, 1),
        ("", "Register, duplicate and past-event refusal", "S2, S3, S6; FR2, NFR2", 1, 2),
        ("", "Cancel and late-cancel refusal", "S4, S5; FR3", 2, 1),
        ("1.3.2", "Sprint 2: attendance, no-show, reminders", "S7, S8; FR5, FR6", 3, 2),
        ("", "Mark attendance and no-show at event end", "S8; FR5", 3, 2),
        ("", "Reminder one day before the event", "S7; FR6", 4, 1),
        ("1.3.3", "Sprint 3: participant list and reports", "S9, S10; FR4, FR7, NFR4", 5, 2),
        ("", "Participant list view and download, access control", "S9; FR4, NFR4", 5, 1),
        ("", "Event report", "S10; FR7", 6, 1),
        ("1.3.4", "Sprint 4: integration, stabilisation, baseline testing", "S1-S10; NFR1, NFR3", 7, 2),
        ("", "Baseline tests (unit, UI, load, security)", "NFR1-NFR4", 7, 2),
        ("", "Week 8 baseline demonstration (milestone)", "S1-S10", 8, 1),
    ]
    for i, (wbs, name, refs, start, dur) in enumerate(tasks, start=4):
        ws.cell(row=i, column=1, value=wbs)
        c = ws.cell(row=i, column=2, value=name)
        if wbs:
            c.font = BOLD
        ws.cell(row=i, column=3, value=refs)
        ws.cell(row=i, column=4, value=start).fill = INPUT_FILL
        ws.cell(row=i, column=5, value=dur).fill = INPUT_FILL
        for w in range(1, 9):
            col = 5 + w
            ws.cell(row=i, column=col, value=f'=IF(AND({w}>=$D{i},{w}<$D{i}+$E{i}),1,"")')
            ws.cell(row=i, column=col).alignment = Alignment(horizontal="center")
    last = 3 + len(tasks)
    boxed(ws, f"A4:M{last}")
    rng = f"F4:M{last}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=["F4=1"], fill=PatternFill("solid", fgColor="2F6FDE"),
                                                   font=Font(color="2F6FDE")))
    ws.cell(row=last + 2, column=2, value="A filled cell means the task is planned in that week.").alignment = WRAP


def main():
    wb = Workbook()
    sheet_overview(wb)
    ufp = sheet_fp(wb)
    afp = sheet_vaf(wb, ufp)
    sheet_cocomo(wb, afp)
    sheet_poker(wb)
    sheet_gantt(wb)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
