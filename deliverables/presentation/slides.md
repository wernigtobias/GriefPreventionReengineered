---
theme: default
colorSchema: light
title: GriefPrevention - Problem Detection
course: Software Evolution/Reengineering
themeConfig:
  primary: '#497284'
plan:
  - What is GriefPrevention?
  - First impressions
  - Hotspots
  - Following the code
  - Problem detection
  - Conclusion
layout: cover
---

# GriefPrevention

Problem Detection

<div class="mt-12 text-sm text-slate-500">
  Andreas Wölbl

  Bernhard Suppanz

  Dmytro Ivashchenko

  Tobias Wernig
</div>

---

<!-- Do not edit this slide directly. Edit `plan` in the frontmatter above. -->

# Plan

<Plan />

---

# What is Griefing?

Annoying or disrupting other players on purpose

GriefPrevention is a self-service anti-griefing plugin for Minecraft servers:

- **Land privatization:** claimed land cannot be destroyed or looted
- **Spam prevention:** repeated messages, ads, gibberish
- **Loot protection:** only the owner picks up items after death
- **PvP protection:** no fire/lava near players, no escaping combat

<!--
Explain griefing with one concrete example (someone destroys your house / steals from your chests).
Land claims are the main feature, the rest of the talk follows a claim through the code.
-->

---

# First Impressions

<div class="grid grid-cols-3 gap-6 mt-4">
  <div class="rounded-xl bg-slate-100 p-4 text-center">
    <div class="text-5xl font-bold text-[#497284]">13k</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Lines of code</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-4 text-center">
    <div class="text-5xl font-bold text-[#497284]">105</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Classes</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-4 text-center">
    <div class="text-5xl font-bold text-[#497284]">2.4%</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Code duplication</div>
  </div>
</div>

<ImageFigure path="/sonar-server.png" alt="SonarQube: maintainability rating A, 1 open issue" width="650px" class="mt-6" />

<!--
Small project, little duplication, SonarQube rates maintainability A with a single issue.
"So at first glance it looks like there is not much to reengineer." Then: what did we expect the design to look like?
-->

---

# Speculate about Design

<div class="text-[0.7em]">

**Features → classes:** land claims, players, permissions → `Claim`, `PlayerData`, `ClaimPermission`

**Fan-in** (files that depend on it): `GriefPrevention` 33 · `Claim` 33 · `PlayerData` 21 · `DataStore` 19 · `ClaimPermission` 12

| We expected … |
|---|
| `GriefPrevention` only starts the plugin |
| `DataStore` is a pure storage layer |
| `Claim`, `PlayerData` are independent of the plugin |
| New packages (`com.griefprevention`) are separated from legacy code |

</div>

<!--
Speculate about Design (Initial Understanding): no history yet, only docs, names and structure.
First line: the features from the docs talk about claims, players and permissions, so we looked at the classes that represent them.
Second line: fan-in checks that they are actually central, and adds two hubs every feature depends on: GriefPrevention (main class from plugin.yml) and DataStore (abstract storage, FlatFileDataStore implements it).
Event handlers and SpamDetector have a fan-in of 2, because Bukkit calls them, not our code.
Table: what we expected these classes to do, from their names and the package names. Do not reveal what we found.
Rows map to: SRP GriefPrevention, SRP DataStore, DIP, ADP. OCP and DRY are additional findings we did not suspect upfront.
GriefPrevention's fan-in is partly caused by the static GriefPrevention.instance (DIP slide), if someone asks.
Fan-in values from the CodeCharta baseline export; GriefPrevention uses 33 to match the report (the committed export says 35).
Transition: "So we expected a clean design. Then we looked closer."
-->

---

# A Closer Look

<div class="grid grid-cols-[3fr_1fr] gap-8 items-center">
  <ImageFigure path="/exceptional-entities.png" alt="inCode: 6 God Classes, 12 Feature Envy methods" width="100%" />
  <div class="rounded-xl bg-slate-100 p-6 text-center">
    <div class="text-6xl font-bold text-[#b91c1c]">8%</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Test coverage</div>
  </div>
</div>

<!--
The twist: SonarQube said maintainability A and we expected a clean design, but inCode finds 6 God Classes, 1 Data Class, 2 Tradition Breakers, 12 Feature Envy and 6 Data Clump methods.
And almost none of it is tested: JaCoCo reports 8% instruction coverage, 6% branch coverage.
Do not mention assignment 2 yet, that is the conclusion.
-->

---

# Hotspots

<div class="grid grid-cols-[3fr_2fr] gap-8 items-center">
  <ImageFigure path="/codecharta-griefprevention.png" alt="CodeCharta: area = lines, height = complexity, color = commits" width="100%" />
  <div class="text-base">

| Class | Commits | Authors |
|---|--:|--:|
| `PlayerEventHandler` | 342 | 36 |
| `GriefPrevention` | 327 | 38 |
| `DataStore` | 201 | 24 |

  </div>
</div>

<!--
A God Class nobody touches is harmless. But the smelliest classes are also the ones that change most:
big, complex and edited by up to 38 different authors. This is where the problems cost something.
If asked: complexity = McCabe (if, loops, case, catch, &&, ||, every method), summed over the file, nesting does not count. GriefPrevention: 393 in total, but median 2 per method, so the problem is too many responsibilities, not deeply nested code.
Side note if there is time: CodeCharta also showed 83% coupling between DataStore and SpamDetector,
but that came from project-wide commits (reformatting, Maven layout). We checked the tool output instead of trusting it.
These are exactly the classes we expected to be simple (Speculate slide).
Transition: "So what is actually going on inside them? We ran it and followed a claim."
-->

---

# Running It

- Throwaway Minecraft server in Docker (Testcontainers)
- Bots as players (Mineflayer): `/kit claim`, `/claim`, try to break a claimed block
- IntelliJ attached to the server's JVM (remote debug)

<!--
Detailed Model Capture starts here: we check our expectations against the running code.
Mock installation + step through the execution, combined. Built with `mvn package`, tests run with Vitest.
The server JVM starts with a debug agent, IntelliJ connects to it and stops at breakpoints while the bots play.
-->

---

# Following a Claim

<div class="grid grid-cols-2 gap-6 items-center">
<div class="text-sm">

```text
/claim            → ClaimCommand
golden shovel     → PlayerEventHandler
first chest       → BlockEventHandler
        ↓
DataStore#createClaim
  check overlaps, fire ClaimCreatedEvent
        ↓
addClaim → saveClaim
        ↓
FlatFileDataStore#writeClaimToStorage
```

</div>
  <ImageFigure path="/debug-frames.png" alt="Debugger stack frames on /claim" width="100%" />
</div>

<!--
All three ways to create a claim end up in DataStore. The debugger stack frames show exactly this path.
Side note: only /claim has its own command class, every other command lands in GriefPrevention#onCommand.
Spam and PvP protection follow the same pattern: event handler → DataStore / PlayerData → config from GriefPrevention.
This checks hypotheses 1–2 live: GriefPrevention does far more than starting the plugin (onCommand), and every claim path ends in DataStore.
Hypotheses 3–4 (singleton access, package cycles) are not visible in a stack trace, the violation slides cover those.
Punchline: every feature runs through the same few classes we flagged before. Transition into the SRP slide.
-->

---

# SRP: `GriefPrevention` as a God Class

TODO (Tobias)

<!--
Confirms hypothesis 1. Report §3.1.
Evidence: God Class; 327 commits by 38 authors; config, 37 commands, logging and moderation in one class.
Fix: extract a configuration class and one command handler per command.
-->

---

# SRP: `DataStore` Mixing Storage and Presentation

TODO (Tobias)

<!--
Confirms hypothesis 2. Report §3.2.
Evidence: God Class; 201 commits; storage mixed with messages, soft-mutes, word filter and resize UI.
Fix: extract message, soft-mute, banned-word and claim-resize services.
-->

---

# OCP: Hard-Coded Trust Levels in `ClaimPermission`

TODO (Tobias)

<!--
Not in the hypotheses, additional finding. Report §3.3.
Evidence: 78% temporal coupling with Claim and GriefPrevention; a new trust level touches several files.
Fix: store the details of each level in the enum and return one map from trust level to players.
-->

---

# DIP: Singleton Dependencies in `PlayerData`

TODO (Andreas)

<!--
Confirms hypothesis 3. Report §3.4.
Evidence: 10 accesses to the GriefPrevention singleton; direct changes to DataStore internals.
Fix: inject configuration and storage through abstractions.
-->

---

# ADP: Package Cycles with the Visualization Subsystem

TODO (Andreas)

<!--
Confirms hypothesis 4. Report §3.5.
Evidence: package cycles between the legacy root package and the new visualization packages.
Fix: break the cycles with interfaces owned by the core package.
-->

---

# DRY: Duplicated Claim Checks in `PlayerEventHandler`

TODO (Andreas)

<!--
Not in the hypotheses, additional finding. Report §3.6.
Evidence: same claim check copied in eight branches, already inconsistent.
Fix: extract one claim-only permission check.
-->

---

# Conclusion

<div class="text-[0.6em]">

| We expected … | … but found | Violation |
|---|---|---|
| `GriefPrevention` only starts the plugin | Also config and most commands | SRP |
| `DataStore` is a pure storage layer | Also messages, soft-mutes, banned words | SRP |
| `Claim`, `PlayerData` are independent | Static singleton access to the plugin | DIP |
| New packages are separated | Cycles with the old root package | ADP |
| *not suspected* | Hard-coded trust levels, duplicated claim checks | OCP, DRY |

</div>

**+ 8% test coverage → good candidate for refactoring and a growing test suite**

<!--
Close the loop opened by "Speculate about Design": same left column, now with what we found. All four expectations were wrong, plus two findings we did not expect.
This is where "good fit for reengineering" lands: the problems are real, concentrated in a few classes, and almost untested.
Next step (assignment 2): grow the test suite, then refactor the hotspots.
-->

---

# Questions and Feedback

GriefPrevention Problem Detection

<Plan />

---
layout: section
---

# Backup

Slides for questions, not presented

---

# Key Entities

<div style="display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 0.5rem 3rem; max-width: 100%;">
  <code style="justify-self: start;">GriefPrevention</code><span style="min-width: 0;">Plugin definition</span>
  <code style="justify-self: start;">PlayerData</code><span style="min-width: 0;">Player ID and claims</span>
  <code style="justify-self: start;">Claim</code><span style="min-width: 0;">Land claim</span>
  <code style="justify-self: start;">ClaimPermission</code><span style="min-width: 0;">Read-only and destruct permissions</span>
  <code style="justify-self: start;">DataStore</code><span style="min-width: 0;">Abstract data access object</span>
</div>

---

# Exceptional Entities

<ImageFigure path="/exceptional-entities-table.png" alt="Exceptional entities" width="800px"/>

---

# Test Coverage

Instructions coverage: 8%

Branch coverage: 6%

<ImageFigure path="/JaCoCo.png" alt="JaCoCo Report" width="600px"/>

---

# Test Coverage (II)

<ImageFigure path="/IntelliJ coverage.png" alt="IntelliJ IDEA Report" width="700px"/>

---

# Cyclomatic Complexity

<ImageFigure path="/cyclomatic-complexity.png" alt="Distribution of methods across cyclomatic complexity levels" width="700px"/>

---

# Coupling

Metrics: LoC + NoM

<ImageFigure path="/emerge.png" alt="Class dependency graph" width="300px"/>

---

# Inheritance

<div style="display: grid; grid-template-columns: 8rem 1fr; gap: 0.5rem 1rem;">
  <span>Width</span><span>Children amount</span>
  <span>Height</span><span>Depth</span>
  <span>Color</span><span>Design problems</span>
</div>

<ImageFigure path="/inheritance.png" alt="Class inheritance map" width="600px"/>

---

# Package Structure

<ImageFigure path="/package.png" alt="Package structure" width="500px"/>
