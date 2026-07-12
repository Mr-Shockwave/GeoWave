# Cursor Development Plan

Version: Phase 1 Demo-Safe MVP

Budget: 13 Hours

---

# Philosophy

Cursor should never generate the entire project.

Each prompt implements exactly one subsystem.

Every subsystem must be tested before continuing.

Risk-first: golden pack and CU rehearsal before open-world polish.

---

Prompt 1 — ~0.75h

Repository

Schemas

Artifacts

Project initialization

Golden asset folder layout

Tests for artifact IO

---

Prompt 2 — ~1.5h

Golden scenario pack

Primary (Cycling downtown — Picnic Lookout → Arguello & Geary)

Backup (Yosemite wingsuit Clouds Rest → Tunnel View)

Primary KMZ: prefer live H Company generation in later prompts

Backup KMZ: team drops into assets/golden/yosemite_backup/

camera_plan, earthstudio project, MP4, expected reviews, elevation fixtures

---

Prompt 3 — ~2.0h

Research Agent

Route Planner

Camera Planner

Google Search / Maps tools as needed

Live-capable artifact generation

Yosemite may consume prepared KMZ

---

Prompt 4 — ~1.5h

Keyframe Compiler

Schema: keyframes.json

Best-effort implementation

Altitude inference when KMZ lacks elevation

Unit tests against golden camera_plan

---

Prompt 5 — ~2.5h

Desktop Operator

HoloDesktop CLI (https://hub.hcompany.ai/holo-desktop-cli)

Warm-session runbook

Required Demo: cycling My Maps draw→KMZ + Studio import/play/save (overwrite ESP)

Yosemite: prepared KMZ + first-person Studio path

Lab: apply compiled keyframes (basic; full reliability = later stage)

Keyframe first-person algorithm + tests included here

Do not block Demo Done on full keyframe CU

---

Prompt 6 — ~1.5h

NemoClaw Validation Agent

Integrate https://github.com/NVIDIA/NemoClaw

Demo allowlist Auto Approval

Orchestrator invokes validation on irreversible actions

UI/log proof for judging

---

Prompt 7 — ~1.0h

Timeline Reviewer

Video Reviewer

Soft gates for Demo mode

Best-of / retry for Lab mode

---

Prompt 8 — ~1.5h

Frontend

Project page

Review page

Settings (Demo / Lab / Product)

Live status, artifact viewer, NemoClaw + CU indicators

Keep cool and structured; cut Settings depth if timebox slips

---

Prompt 9 — ~0.75h

Orchestrator integration

End-to-end Demo mode run

Mode switch

Logging

---

Prompt 10 — ~0.5h

Judging dry run

1:30 script

Backup recording

Error handling polish

---

# Stretch (only after Demo Done)

Prompt S1

Product brief export (Research + KMZ + Camera Plan pack)

Prompt S2

Memory Manager scaffold

Prompt S3

Guideline Manager scaffold

Prompt S4

Lab: CU keyframe apply reliability improvements

---

# Prompt Rules

One subsystem per prompt

Write acceptance checks into the prompt

Prefer golden fixtures over live network in tests

Never spend Demo budget on Phase 2 scope (Premiere, Gradium, open-world exact geolocation)
