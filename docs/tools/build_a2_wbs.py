"""Builds the four WBS charts for Assessment 2 (process, product, geographic, role views)."""
from pathlib import Path

from wbs_tree import render

OUT = Path(__file__).resolve().parents[1] / "A2_WBS_Estimation"
ROOT = "1 Club Event Registration System"

VIEWS = {
    "Process": [
        ("1.1 Analyse", [
            "1.1.1 Process model selection",
            "1.1.2 Client interview (S1-S10)",
            "1.1.3 SRS (FR1-FR7, NFR1-NFR4)",
        ]),
        ("1.2 Design", [
            "1.2.1 WBS and estimation",
            "1.2.2 ER diagram, context diagram, DFDs",
            "1.2.3 State, use case and class models",
            "1.2.4 Storyboard and UI wireframes",
            "1.2.5 Sequence, package, component,\ndeployment models",
        ]),
        ("1.3 Build", [
            "1.3.1 Sprint 1: events, register, cancel\n(S1-S6)",
            "1.3.2 Sprint 2: attendance, no-show,\nreminders (S7, S8)",
            "1.3.3 Sprint 3: participant list, reports\n(S9, S10)",
            "1.3.4 Sprint 4: integration and\nstabilisation",
        ]),
        ("1.4 Test", [
            "1.4.1 Test case design from use cases",
            "1.4.2 Unit tests",
            "1.4.3 Functional UI tests",
            "1.4.4 Load and performance tests\n(NFR1, NFR3)",
            "1.4.5 Security test (NFR4)",
            "1.4.6 Demonstration",
        ]),
    ],
    "Product": [
        ("1.1 Events", [
            "1.1.1 Create event (FR1, S1)",
            "1.1.2 Upcoming events list (FR2)",
        ]),
        ("1.2 Registrations", [
            "1.2.1 Register (FR2, S2)",
            "1.2.2 Duplicate refusal (S3, NFR2)",
            "1.2.3 Past-event refusal (S6)",
            "1.2.4 Cancel (FR3, S4)",
            "1.2.5 Late-cancel refusal (S5)",
        ]),
        ("1.3 Reminders", [
            "1.3.1 One-day-before reminder\n(FR6, S7)",
        ]),
        ("1.4 Attendance", [
            "1.4.1 Mark attended (FR5, S8)",
            "1.4.2 No-show at event end (S8)",
        ]),
        ("1.5 Participant list", [
            "1.5.1 View and download list\n(FR4, S9)",
            "1.5.2 Coordinator-only access\n(NFR4)",
        ]),
        ("1.6 Reports", [
            "1.6.1 Registrations and attendance\nper event (FR7, S10)",
        ]),
        ("1.7 Data", [
            "1.7.1 Student", "1.7.2 Club", "1.7.3 Event", "1.7.4 Registration",
        ]),
    ],
    "Geographic": [
        ("1.1 Student access", [
            "1.1.1 Browse upcoming events (FR2)",
            "1.1.2 Register and cancel\n(FR2, FR3, S2-S6)",
            "1.1.3 View reminders (FR6, S7)",
        ]),
        ("1.2 Coordinator desk", [
            "1.2.1 Post events (FR1, S1)",
            "1.2.2 Participant list download\n(FR4, S9)",
            "1.2.3 Event reports (FR7, S10)",
        ]),
        ("1.3 Event venue (door)", [
            "1.3.1 Mark attendance (FR5, S8)",
        ]),
        ("1.4 Application server", [
            "1.4.1 Database (Student, Club,\nEvent, Registration)",
            "1.4.2 Timed jobs: reminders and\nno-shows (S7, S8)",
            "1.4.3 Access control (NFR4)",
        ]),
    ],
    "Role": [
        ("1.1 Analyst", [
            "1.1.1 Client interview",
            "1.1.2 SRS and requirement IDs",
            "1.1.3 Traceability of S1-S10",
        ]),
        ("1.2 Designer", [
            "1.2.1 Data model (ER, schema)",
            "1.2.2 DFDs and UML models",
            "1.2.3 Storyboard and wireframes",
        ]),
        ("1.3 Developer", [
            "1.3.1 Sprint 1-3 features",
            "1.3.2 Timed jobs (reminders, no-shows)",
            "1.3.3 Integration (Sprint 4)",
        ]),
        ("1.4 Tester", [
            "1.4.1 Test cases from use cases",
            "1.4.2 Unit and UI tests",
            "1.4.3 Load and security tests",
        ]),
    ],
}


def main():
    for old in OUT.glob("A2_WBS_*.dot"):
        old.unlink()
    for view, branches in VIEWS.items():
        render(OUT / f"A2_WBS_{view}_View_Team5", f"Work Breakdown Structure - {view} View", ROOT, branches)


if __name__ == "__main__":
    main()
