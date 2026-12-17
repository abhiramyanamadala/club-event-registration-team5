# Assessment 6 – Change request CR1 and change log

Branch: `post-week8-waitlist`, created from tag `week8-baseline-v1.0` (commit `be28e1a`). The pre-change version stays unchanged on `week8-baseline`.

## CR1 – the change request

**Client's request (Week 8):** events get a seat limit, with a waiting list that fills cancelled seats.

**Detailed rules used in this version:**

| ID | Rule |
|---|---|
| CR1.1 | The coordinator enters a seat limit (a whole number, at least 1) when creating an event. |
| CR1.2 | Seats taken = registrations in state Registered, Attended or No-show. The upcoming list shows free seats. |
| CR1.3 | A student who registers when every seat is taken, before the event starts, is put on the waiting list (state Waitlisted) and told their position. After the start, a full event refuses new registrations. |
| CR1.4 | The waiting list is first come, first served (order of joining). |
| CR1.5 | When a Registered student cancels before the start (S4), the first Waitlisted student is moved to Registered at once and sees "A seat became free" on *My registrations*. |
| CR1.6 | A Waitlisted student can leave the waiting list before the start (state Cancelled); this frees no seat. |
| CR1.7 | Waitlisted students get no reminder (S7) and do not become No-shows (S8); they stay Waitlisted after the event. |
| CR1.8 | The coordinator sees the waiting list in order on the participant page, in the CSV download and as a count in the reports (NFR4 still applies). |
| CR1.9 | A Waitlisted registration counts as a registration for NFR2: the student cannot register again for the same event. |

## Change log

| Change ID | Date | What changed | Why | Artefacts updated (version) | Branch | Commit |
|---|---|---|---|---|---|---|
| CH-01 | 2026-12-17 | Baseline frozen | Week 8 demonstration of the original requirements | All Version 1 artefacts (v1.0) | week8-baseline | `be28e1a` (tag week8-baseline-v1.0) |
| CH-02 | 2026-12-17 | Seat limit on Event | CR1.1, CR1.2 | schema.sql, A3_Schema_MySQL, A3_ER_Diagram, A4_Class_Diagram, create-event screen W11 (v2.0) | post-week8-waitlist | `5d4f990` |
| CH-03 | 2026-12-17 | New Registration state Waitlisted; waiting-list order; promotion to Registered | CR1.3–CR1.7 | services.py, A4_State_Registration, A4_State_Event, A4_UseCase (UC9, UC10), A4_UseCase_Flows, A3 DFD Level 0, Level 1 (2.0, new 2.6), Level 2 (2.2, new 2.2.4) (v2.0) | post-week8-waitlist | `5d4f990` |
| CH-04 | 2026-12-17 | Waiting list shown to coordinator, in CSV and reports | CR1.8 | views.py, templates, A5 wireframes W02, W03, W12, W13, W14, new W16, W17, storyboard SB8 (v2.0) | post-week8-waitlist | `5d4f990` |
| CH-05 | 2026-12-17 | Tests for CR1 and regression tests for S1–S10 | Show original behaviour still works | tests/test_waitlist.py (new), tests/test_scenarios.py (unchanged, run as regression), Selenium TC14–TC15, JMeter event default (v2.0) | post-week8-waitlist | `5d4f990` |
| CH-07 | 2026-12-17 | Demo data: waiting-list entries dated before new registrations; faculty name added to the estimate sheet | Keep the seeded waiting-list order correct in the demo; faculty name confirmed by the course schedule | seed.py, A2_Estimate_Sheet (v2.1) | post-week8-waitlist | next commit |
| CH-06 | 2026-12-17 | Sequence diagrams for main flows and the changed flow; package, component and deployment diagrams | Assessment 6 | docs/A6_Interaction_Architecture (v1.0) | post-week8-waitlist | this commit |

## Version-control record

```
week8-baseline-v1.0  -> be28e1a  (last commit of Version 1)
post-week8-waitlist  -> created with: git checkout -b post-week8-waitlist week8-baseline-v1.0
                        first post-change commit: 5d4f990
```

Verify with: `git merge-base week8-baseline post-week8-waitlist` (prints the baseline commit).
