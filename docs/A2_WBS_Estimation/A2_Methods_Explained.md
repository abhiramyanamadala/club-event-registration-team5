# Assessment 2 – How each method works (plain-language guide for the review)

Files in this folder:

| File | What it is |
|---|---|
| `A2_WBS_Process_View_Team5.drawio` / `.png` | WBS by the steps of the work: analyse, design, build, test |
| `A2_WBS_Product_View_Team5.drawio` / `.png` | WBS by the parts of the finished system |
| `A2_WBS_Geographic_View_Team5.drawio` / `.png` | WBS by where each part of the work is used or runs |
| `A2_WBS_Role_View_Team5.drawio` / `.png` | WBS by who does the work: analyst, designer, developer, tester |
| `A2_Estimate_Sheet_Team5.xlsx` | Function points, COCOMO, planning poker and the Gantt schedule (opens in LibreOffice Calc) |

## 1. Work breakdown structure (WBS)

**What it is:** a tree that splits the whole project into smaller and smaller pieces until each piece is small enough to plan and give to someone. The top box is the whole project. Each lower box is a part of the box above it. The smallest boxes are called *work packages*.

**Everyday example:** planning a college fest. "Fest" splits into "Stage", "Food", "Publicity"; "Food" splits into "Book caterer", "Set up stalls".

**Numbering:** every box has a number such as 1.2.3. That means "project 1, second branch, third piece". The number shows where the box sits in the tree.

**The four views** split the same project in four different ways:

- **Process view** – by the steps we follow (Analyse → Design → Build → Test). The Build branch uses our four sprints.
- **Product view** – by the parts of the system the client receives (events, registrations, reminders, attendance, participant list, reports, data). Each box shows the scenario (S) and requirement (FR/NFR) it delivers.
- **Geographic view** – by place: the student's access point, the coordinator's desk, the event venue door (where attendance is marked) and the application server.
- **Role view** – by job role: analyst, designer, developer, tester.

## 2. Function points (sheet `FP_Count` and `VAF`)

**What it is:** a way to measure how *big* the software is by counting what it does for the user, not by counting code. It works before any code exists.

**Everyday example:** measuring a house by counting rooms and doors instead of counting bricks.

**What we count:**

- **ILF (internal logical file)** – a group of data the system stores itself. Ours: Student, Club, Event, Registration.
- **EI (external input)** – the user sends data in that changes stored data (create event, register, cancel, mark attendance, record no-shows).
- **EO (external output)** – the system sends out information that it calculates or formats (download list, reminder, event report).
- **EQ (external inquiry)** – the user asks to see stored data without calculation (browse events, view participant list).

For each one we count **DETs** (data element types: the fields involved) and **FTRs** (file types referenced: how many of the four data groups it touches). A standard table turns those counts into *Low*, *Average* or *High*, and another table gives the points. The formulas in the sheet do this automatically.

Our count: **65 unadjusted function points (UFP)**.

**Value adjustment factor (VAF):** 14 general questions about the system (for example "how important is performance?") are each rated 0–5. The total (29) goes into `VAF = 0.65 + 0.01 × 29 = 0.94`. Adjusted size: `AFP = 65 × 0.94 = 61.1` function points.

## 3. COCOMO (sheet `COCOMO`)

**What it is:** the *Constructive Cost Model* by Barry Boehm (1981). It turns the size of the software (in thousands of lines of code, KLOC) into the effort (person-months) and the time (months).

**Everyday example:** a builder who knows "a house of this size usually takes this many worker-days".

We use **Basic COCOMO, organic mode**. "Organic" means a small team working on a familiar problem with stable requirements – our case. Its constants are a = 2.4, b = 1.05, c = 2.5, d = 0.38.

- Effort `E = a × KLOC^b`
- Development time `TDEV = c × E^d`
- Average people `= E / TDEV`

Size: our working slice has 772 lines of application code, which is 12.6 lines per function point. With 0.772 KLOC the sheet gives E ≈ 1.83 person-months, TDEV ≈ 3.14 months and about 278 person-hours. Spread over our 8 planned weeks and 5 members, that is about 7 hours per person per week.

## 4. Planning poker (sheet `Planning_Poker`)

**What it is:** a team game for estimating how much work each user story is. Each member privately picks a card (1, 2, 3, 5, 8, 13 *story points*); everyone shows at the same time. If the numbers differ, the highest and lowest voters explain why, and the team votes again until it agrees.

**Everyday example:** friends each guessing how long a road trip will take, then discussing the guesses that are far apart.

The sheet has one user story for each scenario S1–S10 and one vote column per member. **The team fills in the votes during the real session.** When all five votes match, the "Agreed points" cell fills in by itself; if they differ it shows "Re-vote". Sprint totals add up automatically.

## 5. Schedule and Gantt chart (sheet `Schedule_Gantt`)

**What it is:** a table of tasks against weeks, where filled cells show when each task happens. It follows the Assessment 1 sprint plan: Sprint 1 in Weeks 1–2, Sprint 2 in Weeks 3–4, Sprint 3 in Weeks 5–6, Sprint 4 in Weeks 7–8, ending with the Week 8 baseline demonstration. Change a start week or duration (yellow cells) and the bars move.

The same schedule can be typed into GanttProject or ProjectLibre if the faculty wants it in that tool.
