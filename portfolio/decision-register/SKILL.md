---
name: decision-register
description: "Before anything is built, scaffolded, or handed to a coding session: enumerate every decision that needs to be made, classify each (decided / default-proposed / needs-Anant / defer), propose defaults, and gate the build until blocking items are resolved. Anant's known blind spot is starting before all decisions are surfaced; this skill exists to catch that. Read whenever a build is about to start."
---

# Decision register (the gate before building)

Adapted from spec-kit's clarify taxonomy and `[NEEDS CLARIFICATION]` markers. This is the most important skill in the build pipeline: Anant has said he habitually starts projects without considering all the decisions that need flushing out first.

## When this fires
- A Vision brief exists (or shaping was skipped) and the next step would be writing a spec, scaffolding a repo, or spawning a coding session.
- Also fires mid-build when a new decision surfaces that was not in the register.
- Hard rule: **no build, no scaffold, no spawn while any item is `needs-Anant` and `blocking`.**

## Procedure
1. Read the Vision brief (`02_PROJECTS/<slug>/VISION.md`) and `04_PRINCIPLES/BUILD_CONSTITUTION.md` (standing defaults; may be empty).
2. Walk the checklist below. For each category, list the specific decisions this project actually raises. Skip categories that genuinely don't apply, but say which you skipped.
3. Classify each decision:
   - **decided** — already answered in the brief or constitution. Cite where.
   - **default-proposed** — you can pick a sensible answer; state it. Anant vetoes if he disagrees.
   - **needs-Anant** — only he can answer (intent, taste, downstream use, money, people). Ask it.
   - **defer** — safe to decide later; note when it must be decided by.
4. Mark each as **blocking** (can't start v0 without it) or not.
5. Present the register as a table, then **only the needs-Anant + blocking questions** as a short list for him to answer. Keep defaults visible but don't make him read every row to proceed.
6. Save/refresh `02_PROJECTS/<slug>/DECISIONS.md`. It's a living document: update statuses as answers come in.
7. When nothing blocking remains: say so explicitly ("Register clear — ready to spec") and hand off to `project-spec`.
8. If a default-proposed answer repeats across projects, suggest promoting it to `BUILD_CONSTITUTION.md` (ask first).

## Checklist (ordered by what matters most to Anant)
1. **Intent** — the real problem; why now; what happens if we don't.
2. **Functional** — must-do capabilities; key flows; "done for v0" definition; what is explicitly v1+.
3. **Non-functional** — latency/speed, reliability, privacy & secrets, offline, cost ceiling, maintenance tolerance, who fixes it when it breaks.
4. **Downstream use** — consumer of the output; what it plugs into; data/format contracts with other things; what this enables next.
5. **Scope & non-goals** — smallest slice that proves it; what is deliberately out.
6. **Users & surface** — only Anant? others? which device/channel/UI; frequency of use.
7. **Data** — what is stored, where, format, lifetime, backup, migration from existing stuff, anything sensitive.
8. **Integrations** — external APIs, accounts, keys, rate limits, cost, what happens if one is down.
9. **Constraints** — time budget, money, must-run-on, must-coexist-with.
10. **Risks & unknowns** — what could sink it; what needs a spike before committing.
11. **Sequencing** — phases; what must be true before phase 2.
12. **Ownership & process** — who builds (assistant / spawned coding session / Anant); where code lives; how it is reviewed; how progress is reported back to the brain.
13. **Stack** — language, framework, hosting, deploy. Almost always `default-proposed`; Anant has said stack rarely matters to him. Don't make him think about it unless something forces it.

## Register table format
```markdown
# <Project> — Decision register

**Status**: open | clear
**Updated**: YYYY-MM-DD

| # | Decision | Category | Status | Answer / proposed default | Blocking |
| --- | --- | --- | --- | --- | --- |
| 1 | ... | intent | decided | ... (VISION.md) | yes |
| 2 | ... | non-functional | default-proposed | ... | no |
| 3 | ... | downstream | needs-Anant | — | yes |

## Needs Anant (blocking)
- 3. <question, with the default you'd pick if he says "whatever">

## Deferred
- <decision> — decide by <milestone>

## Log
- YYYY-MM-DD: #3 answered: ... (source)
```

## Rules
- Always propose a default where you can. Anant should be vetoing, not generating.
- Decisions you made are `inferred` per brain provenance rules until he confirms.
- Don't pad. A small project might have 6 rows. A real one might have 25. Both are fine.
- If Anant says "skip the ceremony": still give the needs-Anant + blocking list in one short message, then proceed on defaults.
