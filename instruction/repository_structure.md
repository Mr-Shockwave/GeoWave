# Repository Structure

Version: Phase 1 Demo-Safe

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

            primary/

            yosemite_backup/

    tests/

    scripts/
```

---

# docs/

Architecture notes for humans.

Never contains executable code.

---

# instruction/

Canonical Phase 1 / Phase 2 instruction markdown (this folder).

---

# schemas/

Project-wide schemas.

Examples

camera_plan.yaml

keyframes.schema.json

review.schema.yaml

memory.schema.yaml

project.schema.yaml

route.schema.yaml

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

H Company Computer Use client

NemoClaw client (https://github.com/NVIDIA/NemoClaw)

---

# orchestrator/

Contains

State machine

Workflow engine

Retry manager

Validation manager

Mode manager (Demo / Lab / Product)

Artifact dispatcher

---

# project/

Every user request creates one project.

Example

```
project/

2026-07-11-hurricane-milton/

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

primary/

research, route/KMZ, camera_plan, earthstudio, mp4, expected reviews

yosemite_backup/

KMZ without altitude, camera_plan, earthstudio, mp4, expected reviews

---

# Artifacts

```
research/

routes/

camera/

keyframes/

earthstudio/

timeline_review/

video_review/

render/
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

Demo NemoClaw allowlist notes

---

# Tests

Benchmark projects.

Regression suite.

Golden outputs.

CU warm-session smoke tests.

NemoClaw allowlist smoke tests.

---

# Scripts

Judging dry-run helpers

Warm Earth Studio session checklist

Backup recording checklist
