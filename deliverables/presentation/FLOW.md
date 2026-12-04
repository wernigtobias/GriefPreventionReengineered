# Presentation Flow (Draft for Review)

Proposal for a common flow of the 10–15 minute presentation. Everything here is open for discussion, feel free to change it directly on the `presentation-flow` branch.

Talking points for each slide are in the **speaker notes** (the HTML comment at the end of each slide in `slides.md`). They are not shown on the slides, only in presenter mode (`http://localhost:3030/presenter`).

## Story

Instead of showing one tool after another, the talk tells one story:

1. **What is it?** Griefing and how GriefPrevention prevents it.
2. **Looks fine?** Small project, little duplication, SonarQube rates maintainability A.
3. **Twist:** inCode finds 6 God Classes, and only 8% of the code is tested.
4. **Where it hurts:** the smelly classes are also the ones that change most (CodeCharta).
5. **What we suspected:** our hypotheses about the design (Speculate about Design).
6. **Following the code:** we ran the plugin, debugged a `/claim` and followed it through the code. Every feature runs through the same few classes.
7. **Proof:** the violations, each one confirming a hypothesis (OCP and DRY are additional findings).
8. **Conclusion:** suspicions confirmed + almost no tests → good candidate for refactoring and a growing test suite (assignment 2).

## Slides and Timing

| # | Slide | Report | Time |
|---|---|---|---|
| 1–2 | Cover, Plan | – | 0.5 min |
| 3 | What is Griefing? | §1.1 | 1.5 min |
| 4 | First Impressions | §1.2 | 1 min |
| 5 | A Closer Look | §1.2, §1.4 | 1 min |
| 6 | Where It Hurts | §1.6 | 1 min |
| 7 | What We Suspected | §1.5 | 1 min |
| 8 | Running It | §1.7, §2.1 | 0.5 min |
| 9 | Following a Claim | §2.1, §2.3 | 1 min |
| 10–15 | SRP, SRP, OCP, DIP, ADP, DRY | §3.1–3.6 | ~5 min |
| 16 | Conclusion | §3.7 | 1 min |
| 17 | Questions and Feedback | – | – |

The violation slides are placeholders (`TODO`). The notes on each one contain the evidence and suggested fix from the summary table in the report.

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
| Key Entities, Exceptional Entities | Backup (the hotspot slide names the key classes) |

New: *Where It Hurts* (uses `public/codecharta-griefprevention.png` from the report), *What We Suspected*, *Following a Claim*, *Conclusion*.

## Open Questions

- Who presents which part?
- Divider slides between the parts? Left out for now to save time, the Plan slide shows the structure.
- The footer shows the university logo only on the last slide. With the backup section, that is now the last backup slide instead of *Questions and Feedback*.
