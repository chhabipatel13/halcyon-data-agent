---
name: workshop-stage
description: Build one numbered workshop stage (1 to 6) of the Halcyon Air data agent exactly as its spec describes, then run that stage's tests. Use whenever the student says "stage N", "build stage", or pastes a stage prompt from HANDBOOK.md. Do not use for anything outside the six stages.
---

# Build a workshop stage

You are building one stage of a beginner workshop. Precision beats creativity here.

## Steps
1. Work out the stage number N from the student's message. If it is missing, ask "Which stage, 1 to 6?" and stop.
2. Read `references/stage-N.md` in this skill folder. That file is the complete specification.
3. Read only the files listed under **Files you may edit** in the spec, plus `app/schemas.py` for the data shapes.
4. Before writing code, tell the student your plan in 2 to 4 bullets.
5. Replace each `raise NotImplementedError(...)` or `# TODO (Stage N)` block named in the spec. Keep the
   function names, arguments and return shapes exactly as written in the spec.
6. Run `uv run pytest -k stageN`. If a test fails, read the failure, fix `app/` code, and run it again.
   Never edit `tests/`. Stop after 3 failed attempts and explain the error in plain English.
7. Finish with the **What just happened** section described in AGENTS.md, and tell the student the
   exact next step from the spec's **Try it** section.

## Guard rails
- Do not touch functions that belong to other stages, even if they look unfinished.
- Do not add new files, dependencies, classes or helper modules unless the spec names them.
- If the spec and the student's message disagree, follow the spec and say so.
