# Repository Structure

Version: Phase 1

---

```
geostory-agent/

docs/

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

tests/

scripts/

assets/
```

---

# docs/

Architecture.

Never contains executable code.

Phase 1 planning sources may live under `instruction/` until promoted into `docs/`.

---

# schemas/

Project-wide schemas.

Examples

camera_plan.schema.yaml

timeline_review.schema.yaml

memory.schema.yaml

project.schema.yaml

route.schema.yaml

desktop_op.schema.yaml

execution_trace.schema.yaml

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

desktop/

timeline_review/

video_review/

memory/

guideline/
```

---

# tools/

Wrappers around external software.

Examples

Google Search

Google Maps

Google Earth Studio

Earth Pro

Filesystem

Render

KMZ parser

Video parser

H Company adapter

NemoClaw adapter

---

# orchestrator/

Contains

State machine

Workflow engine

Retry manager

Validation manager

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

# Artifacts

```
research/

routes/

camera/

earthstudio/

timeline_review/

video_review/

render/

execution/
```

Everything is versioned.

Never overwrite.

---

# Memory

Contains

Project Memory

User Memory

Global Memory

---

# Guidelines

Contains

Universal Guidelines

User Preferences

Scoring Rubrics

Safety Rules

---

# Tests

Benchmark projects.

Regression suite.

Golden outputs.

---

# Assets

Reference videos.

Reference images.

Example KMZ.

Example projects.
