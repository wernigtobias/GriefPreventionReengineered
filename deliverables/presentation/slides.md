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

- **Land privatization**
- **Spam prevention**
- **Loot protection**
- **PvP protection**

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

<div v-click>

**Fan-in** (files that depend on it): `GriefPrevention` 33 · `Claim` 33 · `PlayerData` 21 · `DataStore` 19 · `ClaimPermission` 12

</div>

<div v-click class="[&_td]:py-2 [&_th]:py-2">

| We expected … |
|---|
| `GriefPrevention` only starts the plugin |
| `DataStore` is a pure storage layer |
| `Claim` holds the claim domain logic |
| `PlayerData` only holds player-specific data |

</div>

</div>

<!--
Speculate about Design (Initial Understanding): no history yet, only docs, names and structure.
First line: the features from the docs talk about claims, players and permissions, so we looked at the classes that represent them.
Second line: fan-in checks that they are actually central, and adds two hubs every feature depends on: GriefPrevention (main class from plugin.yml) and DataStore (abstract storage, FlatFileDataStore implements it).
Event handlers and SpamDetector have a fan-in of 2, because Bukkit calls them, not our code.
Table: what we expected these classes to do, from their names and the package names. Do not reveal what we found.
Rows map to: SRP GriefPrevention, SRP DataStore, DIP Claim, DIP PlayerData. ADP, OCP and DRY are additional findings we did not suspect upfront.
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

Throwaway Minecraft server in Docker (Testcontainers)

Bots as players (Mineflayer): `/kit claim`, `/claim`, try to break a claimed block

IntelliJ attached to the server's JVM (remote debug)

<!--
Detailed Model Capture starts here: we check our expectations against the running code.
Mock installation + step through the execution, combined. Built with `mvn package`, tests run with Vitest.
The server JVM starts with a debug agent, IntelliJ connects to it and stops at breakpoints while the bots play.
-->

---

# Debug

<ImageFigure path="/debug-frames.png" alt="Debugger stack frames on /claim" width="640px" />

---

# Following a Claim

<ImageFigure path="/following-a-claim.png" alt="Debugger stack frames on /claim" width="600px" />

<!--
All three ways to create a claim end up in DataStore. The debugger stack frames show exactly this path.
Side note: only /claim has its own command class, every other command lands in GriefPrevention#onCommand.
Spam and PvP protection follow the same pattern: event handler → DataStore / PlayerData → config from GriefPrevention.
This checks hypotheses 1–2 live: GriefPrevention does far more than starting the plugin (onCommand), and every claim path ends in DataStore.
Hypotheses 3–4 (Claim, PlayerData reaching into the plugin singleton) are not visible in a stack trace, the violation slides cover those.
Punchline: every feature runs through the same few classes we flagged before. Transition into the SRP slide.
-->

---

# SRP: `GriefPrevention` Has Many Reasons to Change

<div class="text-[0.7em] mb-4">

A class should answer to **one actor**, the group of people who ask for changes.

</div>

<div class="grid grid-cols-3 gap-5 mt-6">
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Server admins</div>
    <div class="mt-3 text-base">Config fields, <code>loadConfig()</code></div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Players, designers</div>
    <div class="mt-3 text-base"><code>onCommand()</code> with 37 commands</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Moderators</div>
    <div class="mt-3 text-base">Ban, kick, blocked IPs</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Gameplay designers</div>
    <div class="mt-3 text-base">PvP and creative rules</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Developers</div>
    <div class="mt-3 text-base">Logging, <code>sendMessage()</code></div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Bukkit, developers</div>
    <div class="mt-3 text-base"><code>onEnable()</code>, <code>onDisable()</code></div>
  </div>
</div>

<!--
Confirms hypothesis 1. Report §3.1.
SRP (Martin): a module is responsible to one, and only one, actor. Not "does one thing" but "how many groups want to change it".
GriefPrevention should only start and stop the plugin and connect the other parts. It is the biggest file in the project.
Also: portal rescue (support) and the name/UUID cache (Bukkit/Mojang API, no person).
The split into actors is our own interpretation, commands and rules overlap a bit.
Still: admins, players, moderators and developers all edit the same class.
-->

---

# SRP: `GriefPrevention`, the Evidence

<div class="grid grid-cols-[3fr_2fr] gap-6 items-center">
  <ImageFigure path="/grief-prevention.png" alt="inCode: God Class, cumulative severity 6" width="100%" />
  <div class="grid grid-cols-2 gap-3">
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">327</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Commits</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">38</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Authors</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#497284]">33</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Fan-in</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#497284]">30</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Fan-out</div>
    </div>
  </div>
</div>

<div class="mt-4 text-[0.7em]">

Many people touch it for different reasons, many classes depend on it via the static `GriefPrevention.instance`. A change for one task can break another.

</div>

<!--
Report §3.1. inCode and Designite both report a God Class: many methods and attributes, heavy branching, strong coupling, weak cohesion.
CodeCharta (Hotspots slide): 327 commits by 38 authors, 33 incoming and 30 outgoing dependencies.
Line counts differ between CodeCharta and inCode/Designite because they count lines differently.
-->

---

# SRP: Splitting `GriefPrevention`

<div class="grid grid-cols-2 gap-6 items-start">
<div>

<div class="text-xs uppercase tracking-widest text-slate-500 mb-2">Now: <code>onCommand()</code>, ~1,300 lines</div>

<div class="text-[0.55em]">

```java
if (cmd.getName().equalsIgnoreCase("extendclaim")
        && player != null) { ... }
...
else if (cmd.getName().equalsIgnoreCase("trust")
        && player != null) { ... }
...
// 37 commands, one if / else if chain
```

</div>

<div class="mt-3 text-[0.65em]">

Also a *Long Method*: more than one thing, but not the same as SRP.

</div>
</div>
<div>

<div class="text-xs uppercase tracking-widest text-slate-500 mb-2">Fix</div>

<div class="rounded-xl bg-[#497284] p-3 text-center text-white text-sm"><b>GriefPrevention</b>: only sets up the plugin</div>
<div class="text-center text-slate-400">↓</div>
<div class="grid grid-cols-2 gap-3 text-sm">
  <div class="rounded-xl bg-slate-100 p-3 text-center">Config class</div>
  <div class="rounded-xl bg-slate-100 p-3 text-center">One handler per command, like <code>ClaimCommand</code></div>
</div>
<div class="mt-3 rounded-xl bg-slate-100 p-3 text-center text-sm">Small helpers: logging, messages, name cache, portal rescue</div>

</div>
</div>

<!--
Report §3.1.
onCommand is a separate problem (Long Method, 37 commands in one if / else if chain), it breaks "a function should do one thing", which is not SRP.
Only /claim already has its own command class (ClaimCommand), that is the model for the other 36.
Then GriefPrevention only sets up the plugin, as expected on the Speculate slide.
-->

---

# SRP: `DataStore` Should Only Store

<div class="grid grid-cols-3 gap-5 mt-8">
  <div class="rounded-xl border-2 border-[#497284] bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-[#497284]">Developers · belongs here</div>
    <div class="mt-3 text-base">Save and load claims, players</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Admins, translators</div>
    <div class="mt-3 text-base"><code>loadMessages()</code>, <code>getMessage()</code></div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Moderators</div>
    <div class="mt-3 text-base">Soft-mute (<code>softMute.txt</code>)</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Moderators</div>
    <div class="mt-3 text-base"><code>loadBannedWords()</code></div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Developers</div>
    <div class="mt-3 text-base">Claim lookup by chunk</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6">
    <div class="text-xs uppercase tracking-widest text-slate-500">Gameplay designers</div>
    <div class="mt-3 text-base"><code>resizeClaimWithChecks()</code>: chat messages and claim boundaries</div>
  </div>
</div>

<!--
Confirms hypothesis 2. Report §3.2.
Different problem than GriefPrevention: that is the entry point doing too much, DataStore should only be the storage abstraction but got tasks that do not belong there.
Its own comment says it manages "all GriefPrevention data (except for config options)". In practice also messages, mutes, word filters and chat output.
The resize method sends chat messages and shows the claim boundaries to the player, clearly not storage.
Actors are again our own interpretation.
-->

---

# SRP: `DataStore`, the Evidence

<div class="grid grid-cols-[3fr_2fr] gap-6 items-center">
  <ImageFigure path="/codecharta-datastore.png" alt="CodeCharta: DataStore.java, 57 methods (19 long)" width="70%" />
  <div class="grid grid-cols-2 gap-3">
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">201</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Commits</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">24</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Authors</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#497284]">970</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Lines</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#497284]">209</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Complexity</div>
    </div>
  </div>
</div>

<div class="mt-2 rounded-xl border-2 border-slate-300 px-4 py-1 text-[0.55em]">

<span class="font-bold text-slate-400 line-through">83%</span> temporal coupling with `SpamDetector` looked like more moderation code. **False positive:** 5 of 6 commits are repository-wide (code reformat). Check history first.

</div>

<!--
Report §3.2. Second big hotspot next to GriefPrevention.java (Hotspots slide). Third most changed file, 19 incoming and 16 outgoing dependencies.
CodeCharta also shows 83% temporal coupling with SpamDetector.java and PlayerKickBanEvent.java. At first we thought this was more mixed moderation code, but the git log shows it is a false positive: those two files have only 6 commits each, and 5 of them are repository-wide commits like a code reformat. So check such coupling values in the history first.
Contrast with ClaimPermission (OCP slides): there the git log confirms the coupling is real.
-->

---

# SRP: Splitting `DataStore`

<div class="grid grid-cols-2 gap-6 items-start mt-2">
<div>

<div class="text-xs uppercase tracking-widest text-slate-500 mb-2">Why it hurts</div>

<div class="text-[0.75em]">

A change to messages, mutes or word filters forces a change in the storage class.

A new backend (e.g. **SQL**) extends `DataStore` and inherits:

- soft-mute **files** (`softMute.txt`), even with a database
- `messages.yml` parsing
- chat output

</div>
</div>
<div>

<div class="text-xs uppercase tracking-widest text-slate-500 mb-2">Fix</div>

<div class="rounded-xl bg-[#497284] p-3 text-center text-white text-sm"><b>DataStore</b>: claim and player persistence only</div>
<div class="text-center text-slate-400">↓</div>
<div class="grid grid-cols-2 gap-3 text-sm">
  <div class="rounded-xl bg-slate-100 p-3 text-center"><code>MessageService</code></div>
  <div class="rounded-xl bg-slate-100 p-3 text-center"><code>SoftMuteRepository</code></div>
  <div class="rounded-xl bg-slate-100 p-3 text-center"><code>BannedWordsProvider</code></div>
  <div class="rounded-xl bg-slate-100 p-3 text-center"><code>ClaimResizeService</code></div>
</div>

</div>
</div>

<!--
Report §3.2. The abstract class gets hard to reuse: any new storage backend carries the extra tasks along.
Expected "pure storage layer" on the Speculate slide, this is what it should become.
-->

---

# OCP: `ClaimPermission` Is Tiny but Everywhere

<div class="grid grid-cols-[3fr_2fr] gap-6 items-center">
  <ImageFigure path="/intellij-claimpermission.png" alt="IntelliJ Find Usages: 123 usages" width="100%" />
  <div class="grid grid-cols-1 gap-3">
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">123</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Usages of the enum</div>
    </div>
    <div class="rounded-xl bg-slate-100 p-3 text-center">
      <div class="text-4xl font-bold text-[#b91c1c]">78%</div>
      <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Temporal coupling with <code>Claim</code>, <code>GriefPrevention</code></div>
    </div>
  </div>
</div>

<div class="mt-4 text-[0.7em]">

Five levels: `Edit`, `Manage`, `Build`, `Container`, `Access`. 12 files depend on it. The coupling is **real**: renaming `Inventory` to `Container` (#2551) and adding `Manage` to the hierarchy (#2507) each changed the enum, `Claim` and `GriefPrevention` together.

</div>

<!--
Not in the hypotheses, additional finding. Report §3.3.
OCP: open for extension, closed for modification. New behaviour without changing existing code.
Unlike DataStore (previous false positive), the git log confirms this coupling: renaming /permissiontrust to /managetrust also had to edit Claim.java or GriefPrevention.java in the same commit.
-->

---

# OCP: Logic Lives Outside the Enum

<div class="grid grid-cols-[3fr_2fr] gap-6 items-start">
<div class="text-[0.55em]">

```java
// ClaimPermission.java
// This uses declaration order to compare!
return other != null
    && other.ordinal() <= this.ordinal();

// Claim.getPermissions()   (v, k = entry value, key)
if (v == ClaimPermission.Build) builders.add(k);
else if (v == ClaimPermission.Container) containers.add(k);
else if (v == ClaimPermission.Manage) managers.add(k);
else accessors.add(k);
```

</div>
<div class="text-sm">
  <div class="rounded-xl bg-slate-100 p-3 mb-3"><b>Order is meaning.</b> Reorder the constants and <code>isGrantedBy()</code> silently changes.</div>
  <div class="rounded-xl bg-slate-100 p-3"><b>Unknown level = <code>Access</code>.</b> The last <code>else</code> catches everything.</div>
</div>
</div>

<!--
Report §3.3. Most of the logic for the trust levels is hard-coded in other classes, not in the enum itself.
The code compiles even when someone adds a new level and forgets getPermissions(): it then saves the wrong trust level.
-->

---

# OCP: Adding a Redstone Trust Level

<div class="grid grid-cols-2 gap-6 items-start mt-2">
<div class="rounded-xl bg-slate-100 p-4">
  <div class="text-xs uppercase tracking-widest text-slate-500 mb-2">Now: 4 files</div>
  <div class="text-[0.55em] leading-relaxed">
    <div><code>ClaimPermission</code>: constant at the right position</div>
    <div><code>Claim</code>: <code>getPermissions()</code> needs another list</div>
    <div><code>FlatFileDataStore</code>: new key</div>
    <div><code>GriefPrevention</code>: <code>/trustlist</code>, <code>onCommand()</code></div>
  </div>
</div>
<div class="rounded-xl border-2 border-[#497284] bg-slate-100 p-4">
  <div class="text-xs uppercase tracking-widest text-[#497284] mb-2">After: 1 enum constant</div>
  <div class="text-[0.55em] leading-relaxed">
    <div>Each level knows its own YAML key, color and command</div>
    <div>Saving and listing loop over <b>all</b> levels: one map from level to players</div>
    <div>Level order and unknown levels no longer matter</div>
  </div>
</div>
</div>

<div class="mt-4 rounded-xl border-2 border-[#b91c1c] px-4 py-1 text-[0.7em]">

Forget one place today: it **compiles**, but saves the wrong trust level.

</div>

<!--
Report §3.3. A new trust level (e.g. a separate redstone permission) cannot be added by extension, four places in different files have to change.
Better design: Map<ClaimPermission, List<String>>, the details of each level (YAML key, color, command name) in the enum, no ordinal() for the comparison. Then a new trust level only needs a change in one place.
-->

---

# DIP: Singleton Dependencies in `PlayerData`

<div class="grid grid-cols-[3fr_2fr] gap-6 items-start">
<div class="text-[0.50em]">

```java
// PlayerData.java, l. 223, 240 — loadDataFromSecondaryStorage()
PlayerData storageData = GriefPrevention.instance.dataStore
        .getPlayerDataFromStorage(this.playerID);
// ...
this.accruedClaimBlocks = GriefPrevention.instance
        .config_claims_initialBlocks;

// PlayerData.java, l. 264–272 — getClaims()
DataStore dataStore = GriefPrevention.instance.dataStore;
// ...
if (!claim.inDataStore) {
    Claim remove = dataStore.claims.remove(i--);
    dataStore.claimIDMap.remove(remove.getID());
}
```

</div>
<div class="grid grid-cols-1 gap-3">
  <div class="rounded-xl bg-slate-100 p-3 text-center">
    <div class="text-4xl font-bold text-[#b91c1c]">10</div>
    <div class="mt-1 text-xs uppercase tracking-widest text-slate-500"><code>GriefPrevention.instance</code> accesses in<br> 4 of 13 methods</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-3 grid grid-cols-3 gap-2 text-center">
    <div>
      <div class="text-3xl font-bold text-[#497284]">7</div>
      <div class="mt-1 text-[0.65rem] uppercase tracking-wider text-slate-500">config</div>
    </div>
    <div>
      <div class="text-3xl font-bold text-[#497284]">2</div>
      <div class="mt-1 text-[0.65rem] uppercase tracking-wider text-slate-500"><code>dataStore</code></div>
    </div>
    <div>
      <div class="text-3xl font-bold text-[#497284]">1</div>
      <div class="mt-1 text-[0.65rem] uppercase tracking-wider text-slate-500">server API</div>
    </div>
  </div>
</div>
</div>

<div class="grid grid-cols-2 gap-4 mt-4">
  <div class="rounded-xl border-2 border-[#b91c1c] px-4 py-2 text-[0.56em]">
    <b>Why it hurts:</b> Cannot unit-test <code>PlayerData</code> without booting the plugin; mutates <code>DataStore</code> internals directly.
  </div>
  <div class="rounded-xl border-2 border-[#497284] px-4 py-2 text-[0.56em]">
    <b>Fix:</b> Inject configuration and storage through abstractions instead of pulling from <code>GriefPrevention.instance</code>.
  </div>
</div>

<!--
Confirms hypotheses 3–4. Report §3.4. (~70s)
- DIP: high-level domain logic should depend on abstractions, not concrete low-level/plugin classes.
- Expected PlayerData to be an independent domain class (claim blocks, PvP timeouts).
- Instead: 10 direct accesses to the concrete static singleton GriefPrevention.instance across 4 of 13 methods (7 config fields, 2 dataStore, 1 getServer).
- Even though DataStore is abstract, PlayerData fetches it via the concrete plugin singleton and mutates internal fields (claims list, claimIDMap) directly.
- Callback to 8% coverage: this is why PlayerData cannot be unit-tested in isolation without initializing the plugin.
- Transition to ADP: the same GriefPrevention.instance singleton doesn't just couple classes — it also pulls the new packages back into the legacy core.
-->

---

# ADP: Package Cycles with the Visualization Subsystem

<img src="/adp-package-cycles.svg" alt="Package dependency cycles between legacy root package and visualization packages" class="w-full max-h-[270px] object-contain mx-auto" />

<div class="mt-3 rounded-xl border-2 border-[#b91c1c] px-4 py-2 text-[0.58em]">
  <b>Why it hurts:</b> All 4 packages form one strongly connected component — none can be built or tested independently (back-edges driven by <code>GriefPrevention.instance</code> and hard-coded <code>impl</code> providers in <code>events</code>).
</div>

<!--
Not in the hypotheses, additional finding. Report §3.5. (~45s)
- ADP: package dependency graph must have no cycles so packages can be understood, built and tested independently.
- Expected the new com.griefprevention namespace to be cleanly separated from the legacy root package (me.ryanhamshire.GriefPrevention).
- CodeCharta dependency lens + import check shows all 4 packages form one strongly connected component (edge weights = class-level dependencies).
- Cycle 1 (legacy root <-> visualization): 9 forward dependencies vs. 7 back-edges (e.g., GriefPrevention.instance & Claim).
- Cycle 2 (visualization -> events -> impl -> visualization): events directly instantiates 2 concrete impl classes and reads GriefPrevention.instance (1) via DEFAULT_PROVIDER.
-->

---

# ADP: Breaking the Cycles

<img src="/adp-package-cycles-fixed.svg" alt="Proposed acyclic package graph using a shared API component and DIP" class="w-full max-h-[270px] object-contain mx-auto" />

<div class="grid grid-cols-2 gap-4 mt-3">
  <div class="rounded-xl border-2 border-[#16a34a] px-4 py-2 text-[0.56em]">
    <b>1. New shared component (<code>api</code>):</b> Extract shared interfaces &amp; data types — removes back-edges to legacy root (7) and <code>visualization</code> (2).
  </div>
  <div class="rounded-xl border-2 border-[#497284] px-4 py-2 text-[0.56em]">
    <b>2. Apply DIP:</b> Inject the provider into <code>events</code> instead of hard-coding <code>impl</code> classes (2) and <code>GriefPrevention.instance</code> (1).
  </div>
</div>

<!--
Proposed ADP fix (~25s).
- Applies both textbook ADP strategies to remove all four red back-edges cleanly:
  1) New shared component (api) for stable interfaces/DTOs -> removes the 7 back-edges to legacy root and 2 to visualization.
  2) Apply DIP -> inject the provider into events instead of hard-coding impl classes (2) and GriefPrevention.instance (1).
- Result: clean layered DAG (visualization -> events follows pub/sub best practice; events depends only on stable api).
- Q&A ("How hard is it to resolve?"):
  - Cycle 2 (events <-> impl/vis/core, weights 1, 2, 2): very easy — only 1 class in events (BoundaryVisualizationEvent), just remove static DEFAULT_PROVIDER and move 2 data/interface types.
  - Cycle 1 (vis -> legacy root, weight 7): moderate — 7 class deps (mostly GriefPrevention.instance & Claim); straightforward internally, main care needed for public addon API compatibility.
- Transition to DRY: besides the package cycles, we also found another unexpected problem inside our #1 hotspot file.
-->

---

# DRY: Duplicated Claim Checks in `PlayerEventHandler`

<div class="grid grid-cols-[3fr_2fr] gap-6 items-start">
<div class="text-[0.50em]">

```java
// Pattern repeated 8x in onPlayerInteract() + onTakeBook()
if (playerData == null) // redundant in mutually exclusive branches
    playerData = dataStore.getPlayerData(player.getUniqueId());
Claim claim = dataStore.getClaimAt(loc, false, playerData.lastClaim);
if (claim != null) {
    playerData.lastClaim = claim; // omitted in last 3 branches!
    Supplier<String> reason = claim.checkPermission(player, perm, event);
    if (reason != null) {
        event.setCancelled(true);
        GriefPrevention.sendMessage(player, TextMode.Err, reason.get());
        return;
    }
}
```

</div>
<div class="grid grid-cols-1 gap-3">
  <div class="rounded-xl bg-slate-100 p-3 text-center">
    <div class="text-4xl font-bold text-[#b91c1c]">9</div>
    <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Copies of the same claim check:<br>8 in <code>onPlayerInteract</code><br> 1 in <code>onTakeBook</code></div>
  </div>
  <div class="rounded-xl bg-slate-100 p-3 text-center">
    <div class="text-4xl font-bold text-[#b91c1c]">3 of 9</div>
    <div class="mt-1 text-xs uppercase tracking-widest text-slate-500">Omit the <code>lastClaim</code> cache update</div>
  </div>
</div>
</div>

<div class="grid grid-cols-2 gap-4 mt-4">
  <div class="rounded-xl border-2 border-[#b91c1c] px-4 py-2 text-[0.56em]">
    <b>Why it hurts:</b> Inside #1 hotspot (342 commits) — every rule change needs 9 manual edits, causing drift.
  </div>
  <div class="rounded-xl border-2 border-[#497284] px-4 py-2 text-[0.56em]">
    <b>Fix:</b> Extract one claim-only permission helper shared across all interaction branches.
  </div>
</div>

<!--
Not in the hypotheses, additional finding. Report §3.6. (~65s)
- Callback to First Impressions (2.4% duplication looked low) and Hotspots (PlayerEventHandler is #1 with 342 commits, 36 authors).
- Same claim-check sequence (get PlayerData -> getClaimAt -> checkPermission -> cancel -> send message) copied across 8 branches in onPlayerInteract (turtle eggs, containers, doors/beds, buttons/levers, cakes, redstone/decor, boats, minecarts) + onTakeBook = 9 copies.
- Why existing ProtectionHelper.checkPermission() wasn't reused (optional / Q&A): it also blocks actions on unclaimed land (build rules in Creative/SurvivalRequiringClaims worlds), while these 9 checks only apply inside an existing claim.
- Drift already happened: 3 of the 9 copies omit playerData.lastClaim = claim; mutually exclusive branches also carry redundant if (playerData == null) checks.
- Transition to Conclusion: that covers all six violations — let's pull them back together against our initial expectations.
-->

---

# Conclusion

<div class="text-[0.6em] [&_td]:py-2 [&_th]:py-2 [&_td:last-child]:whitespace-nowrap">

| We expected … | … but found | Violation |
|---|---|---|
| `GriefPrevention` only starts the plugin | Also config and most commands | SRP |
| `DataStore` is a pure storage layer | Also messages, soft-mutes, banned words | SRP |
| `Claim` holds the claim domain logic | Pulls messages, player data via plugin singleton | DIP |
| `PlayerData` only holds player data | Also loads itself, reads config via plugin singleton | DIP |
| *not suspected* | Package cycles between old and new code | ADP |
| *not suspected* | Hard-coded trust levels, duplicated claim checks | OCP, DRY |

</div>

<div class="mt-8">

**+ 8% test coverage → good candidate for refactoring and a growing test suite**

</div>

<!--
Close the loop opened by "Speculate about Design": same left column, now with what we found. None of the expectations held, plus three findings we did not expect.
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