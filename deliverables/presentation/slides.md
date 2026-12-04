---
theme: default
colorSchema: light
title: GriefPrevention - Problem Detection
course: Software Evolution/Reengineering
themeConfig:
  primary: '#497284'
plan:
  - Initial Understanding
  - Detailed Model Capture
  - Problem Detection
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

# Main Features

Land privatization

Spam prevention

Loot protection

PvP protection

---

# Getting Started

<div class="grid grid-cols-3 gap-6 mt-10">
  <div class="rounded-xl bg-slate-100 p-6 text-center">
    <div class="text-6xl font-bold text-[#497284]">13k</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Lines of code</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6 text-center">
    <div class="text-6xl font-bold text-[#497284]">105</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Classes</div>
  </div>
  <div class="rounded-xl bg-slate-100 p-6 text-center">
    <div class="text-6xl font-bold text-[#497284]">2.4%</div>
    <div class="mt-2 text-sm uppercase tracking-widest text-slate-500">Code duplication</div>
  </div>
</div>

---

# Codebase Health

<ImageFigure path="/sonar-server.png" alt="SonarQube server analysis" width="800px" />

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

---

# Code Smells

<ImageFigure path="/exceptional-entities.png" alt="Exceptional entities" width="700px"/>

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

# Mock Installation

Maven Java project

Testcontainers, Vitest, Mineflayer

`/kit claim`

`/claim`

---

# Debug

JVM remote debug

All commands except for `/claim` are handled directly in `GriefPrevention`

<ImageFigure path="/debug-frames.png" alt="Debugging the /claim command" width="500px"/>

---

# Questions and Feedback

GriefPrevention Problem Detection

<Plan />