# Presentation Flow (Draft for Review)

Proposal for a common flow of the 10–15 minute presentation. Everything here is open for discussion, feel free to change it directly on the `presentation-flow` branch.

Talking points for each slide are in the **speaker notes** (the HTML comment at the end of each slide in `slides.md`). They are not shown on the slides, only in presenter mode (`http://localhost:3030/presenter`).

## Story

Instead of showing one tool after another, the talk tells one story:

1. **What is it?** Griefing and how GriefPrevention prevents it.
2. **Looks fine?** Small project, little duplication, SonarQube rates maintainability A.
3. **What we expected:** Speculate about Design. The features point to `Claim`, `PlayerData` and `ClaimPermission`; fan-in confirms they are central and adds the hubs `GriefPrevention` and `DataStore`. From their names we expected a clean design. Only the expectations, not what we found.
4. **Twist:** inCode finds 6 God Classes, and only 8% of the code is tested.
5. **Hotspots:** the smelly classes are also the ones that change most (CodeCharta), and they are exactly the classes we expected to be simple.
6. **Following the code:** "So what is actually going on inside them?" We ran the plugin, debugged a `/claim` and followed it through the code. This checks hypotheses 1–2 live (`GriefPrevention#onCommand`, every claim path ends in `DataStore`).
7. **Proof:** the violations answer the remaining hypotheses (OCP and DRY are additional findings).
8. **Conclusion:** reveals "… but found" next to each expectation, plus almost no tests → good candidate for refactoring and a growing test suite (assignment 2).

The order follows the lecture: Speculate about Design is part of Initial Understanding and alternates with Study the Exceptional Entities (from docs, class and package names, no history yet). Step through the Execution belongs to Detailed Model Capture, where it is used to check the hypotheses. Speculate comes before the twist on purpose: at that point we only know the docs, the names and the good SonarQube rating, so expecting a clean design is honest, and the twist breaks both the numbers and our expectations.

## Slides and Timing

| # | Slide | Report | Time |
|---|---|---|---|
| 1–2 | Cover, Plan | – | 0.5 min |
| 3 | What is Griefing? | §1.1 | 1.5 min |
| 4 | First Impressions | §1.2 | 1 min |
| 5 | Speculate about Design | §1.3, §1.5 | 1 min |
| 6 | A Closer Look | §1.2, §1.4 | 1 min |
| 7 | Hotspots | §1.6 | 1 min |
| 8 | Running It | §1.7, §2.1 | 0.5 min |
| 9 | Following a Claim | §2.1, §2.3 | 1 min |
| 10–15 | SRP, SRP, OCP, DIP, ADP, DRY | §3.1–3.6 | ~5 min |
| 16 | Conclusion | §3.7 | 1 min |
| 17 | Questions and Feedback | – | – |

The violation slides are placeholders (`TODO`). The notes on each one contain the evidence and suggested fix from the summary table in the report.

## Plan Slide

The *Plan* and *Questions and Feedback* slides list the `plan` entries from the frontmatter of `slides.md`. Each entry covers these slides:

| Plan heading | Slides |
|---|---|
| What is GriefPrevention? | 3 What is Griefing? |
| First impressions | 4 First Impressions, 5 Speculate about Design, 6 A Closer Look |
| Hotspots | 7 Hotspots |
| Following the code | 8 Running It, 9 Following a Claim |
| Problem detection | 10–15 violations |
| Conclusion | 16 Conclusion |

To change the headings, edit `plan` in the frontmatter, not the slides themselves.

## What Changed Compared to the Previous Version

To fit into the time limit, some slides were merged or moved to a **Backup** section after the Questions slide. Nothing was deleted; backup slides can still be shown when questions come up.

| Previous slide | Now |
|---|---|
| Main Features | Merged into *What is Griefing?* |
| Getting Started + Codebase Health | Merged into *First Impressions* |
| Code Smells | Merged with the 8% coverage into *A Closer Look* |
| Mock Installation | Merged into *Running It* |
| Debug | Merged into *Following a Claim* |
| Test Coverage, Test Coverage (II) | Backup (the number is on *A Closer Look*) |
| Cyclomatic Complexity, Coupling, Inheritance, Package Structure | Backup (no direct role in the story) |
| Key Entities | Backup (*Speculate about Design* names the key classes) |
| Exceptional Entities | Backup (*A Closer Look* has the overview) |

New: *Hotspots* (uses `public/codecharta-griefprevention.png` from the report), *Speculate about Design* (fan-in from the CodeCharta baseline export), *Following a Claim*, *Conclusion*.

## Open Questions

- Who presents which part?
- Fan-in of `GriefPrevention`: the report and its CodeCharta screenshot say 33, the committed export (`metrics/codecharta/export-original`) says 35. The slides use 33 to match the report.
- Divider slides between the parts? Left out for now to save time, the Plan slide shows the structure.
- The footer shows the university logo only on the last slide. With the backup section, that is now the last backup slide instead of *Questions and Feedback*.
