# GriefPrevention E2E Tests

This subproject is an end-to-end testing environment for _GriefPrevention_. It runs a real
disposable containerized Minecraft server for tests.

## Prerequisites

- Node 24.
- Docker.

## Quick Start

Start:

```
npm install
```

Watch Java code changes and automatically copy `GriefPrevention.jar` to the container directory:

```
npm run watch-changes
```

Run smoke tests:

```
npx vitest tests/smoke.test.ts
```

Output example:

```
Test Files  1 passed (1)
      Tests  5 passed (5)
   Start at  18:27:24
   Duration  27.75s (tests 99%)

 PASS  Waiting for file changes...

```