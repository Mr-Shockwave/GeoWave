# Repository Structure

Version: Phase 1 Demo-Safe + Phase 1a contracts

Authority: see `00_index.md`

---

```
geostory-agent/

    docs/

    instruction/

    schemas/

    prompts/

    frontend/

    backend/

    agents/

    orchestrator/

    tools/

    memory/

    guidelines/

    project/

    assets/

        golden/

            cycling_downtown/

            yosemite_backup/

    tests/

    scripts/
```

---

# docs/

Architecture notes for humans.

Never contains executable code.

Phase 1 planning sources may live under `instruction/` until promoted into `docs/`.

---

# instruction/

Canonical Phase 1 / Phase 1a / Phase 2 instruction markdown (this folder).

Start at `00_index.md`.

---

# schemas/

Project-wide schemas.

Examples

camera_plan.schema.yaml

keyframes.schema.json

timeline_review.schema.yaml

review.schema.yaml

memory.schema.yaml

project.schema.yaml

route.schema.yaml

desktop_op.schema.yaml

execution_trace.schema.yaml

elevation_profile.schema.yaml

mod_intent.schema.yaml

---

# prompts/

LLM prompts.

One folder per agent.

Never mixed with documentation.

---

# agents/

One directory per agent.

Example

```
agents/

planner/

research/

route/

camera/

keyframe_compiler/

desktop/

timeline_review/

video_review/

memory/

guideline/

validation/
```

---

# tools/

Wrappers around external software.

Examples

Google Search

Google Maps

Google Earth Studio helpers

Earth Pro

Filesystem

Render

KMZ parser

Video parser

Terrain elevation / DEM sampler

H Company adapter (`DesktopExecutor`)

NemoClaw adapter (`ValidationPort`)

Local allowlist gate (`ValidationPort`)

---

# orchestrator/

Contains

State machine

Workflow engine

Retry manager

Validation manager

Mode manager (Demo / Lab / Product)

Artifact dispatcher

Constraint engine (terrain clearance + motion envelopes)

---

# project/

Every user request creates one project.

Example

```
project/

2026-07-12-cycling-downtown/

inputs/

artifacts/

logs/

renders/

reviews/

memory/
```

---

# assets/golden/

Prepared judging packs.

cycling_downtown/

README + elevation fixture + camera_plan + earthstudio (ESP) + mp4 + expected reviews as available

Route KMZ: prefer live H Company generation for Demo; fixture KMZ optional later

yosemite_backup/

Team-supplied KMZ (drop-in), camera_plan, earthstudio, mp4, expected reviews, elevation fixture

---

# Artifacts

```
research/

routes/

elevation/

camera/

keyframes/

earthstudio/

timeline_review/

video_review/

render/

execution/

mods/
```

Everything is versioned.

Never overwrite.

---

# Memory

Contains

Project Memory

User Memory

Global Memory

Phase 1 scaffold acceptable.

---

# Guidelines

Contains

Universal Guidelines

User Preferences

Scoring Rubrics

Safety Rules

Demo NemoClaw / local allowlist notes

Seed cinematic rules may also live in `instruction/cinematic_drone_rules.md` until promoted here.

---

# Tests

Benchmark projects.

Regression suite.

Golden outputs.

CU warm-session smoke tests.

NemoClaw allowlist smoke tests.

Terrain clearance unit tests (illegal skim never reaches H Company).

Modification blend discontinuity tests.

---

# Scripts

Judging dry-run helpers

Warm Earth Studio session checklist

Backup recording checklist

`DRY_RUN=1` cycling_downtown path with fixtures
