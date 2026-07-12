# Phase 1 Implementation Plan

Version: Demo-Safe MVP

Estimated Development Time

13 Hours

---

# Goal

Phase 1 produces a **guaranteed-judging** GeoStory demo that still looks like an AI cinematographer.

Binding construction details: `phase1a_demo_scope.md` and `00_index.md`.

Priority order (when tradeoffs collide):

1. Editable Earth Studio project (ESP) + cool final video (golden MP4 OK in Demo)
2. Live H Company Earth Studio operation (KMZ import required; keyframes when possible)
3. Terrain-constrained camera plan (illegal skims never reach H Company)
4. Live research / route / elevation / camera on stage
5. ValidationPort: **NemoClaw adapter mandatory**; local allowlist fallback; advanced NemoClaw strongly recommended
6. Interactive modify + blend if time

Phase 1 is NOT open-world full autonomy. Lab pushes CU keyframe reliability; Demo keeps backups.

Hard / unreliable work moves to Phase 2.

---

# Operating Modes

## Demo mode (default for judging)

- Golden scenario pack (artifacts + Earth Studio project + MP4 + elevation fixture)
- Decision agents may run live or warm-cache; live run is a bonus
- H Company performs a short, rehearsed CU sequence including **KMZ import** (keyframes when reliable)
- **ESP is the primary deliverable**; final MP4 may be pre-rendered (cool video beats cold live render)
- ValidationPort: NemoClaw when available, else local allowlist Auto Approval
- Soft review gates; no ≥90 deadlock
- Optional modify/blend beat; prerecorded fallback if live CU flakes

## Lab mode

- Attempt live Keyframe Compiler → CU apply
- Retries allowed; failures acceptable
- Used to push toward Phase 2 reliability

## Product mode (if time remains after demo Done)

- Export Research + KMZ + Camera Plan as a human-usable brief
- Even without perfect CU, the brief is useful

---

# Golden Scenarios

## Primary

Cycling downtown (`cycling_downtown`)

Picnic Lookout, Presidio Park → Arguello Blvd & Geary Blvd

- Live Demo: H Company generates / imports route KMZ when available
- Prepared research, camera plan, Earth Studio project, MP4, elevation fixture as available

## Backup

Yosemite wingsuit (`yosemite_backup`):

Clouds Rest Peak → Yosemite Valley entrance (Tunnel View)

- Team drops KMZ into `assets/golden/yosemite_backup/`
- Camera / compiler + terrain service enforce safe altitudes
- Follow Trail style is the natural fit

Never depend on live internet for the backup path.

---

# MVP Scope

Input

- Locked golden prompt(s)
- Optional: natural language for lab only
- KMZ trail (prepared for Yosemite backup)

Optional

- Animation duration
- Movement constraints

Output

Demo / Auto Approval path

↓

Cool final MP4 (prebaked allowed in Demo mode)

+

Visible artifact spine

+

H Company KMZ import beat

+

NemoClaw approval beat

Manual / Product path

↓

Earth Studio project and/or brief pack (Research + KMZ + Camera Plan)

---

# Functional Requirements

Phase 1 MUST support

✓ Golden scenario pack (primary + Yosemite backup)

✓ Artifact-driven pipeline (research, route, camera_plan, reviews, logs)

✓ Decision agents runnable live (bonus if shown on stage)

✓ Keyframe Compiler schema + best-effort implementation attempt

✓ H Company Desktop Operator: warm session, **KMZ import**, open/play/save

✓ NVIDIA NemoClaw adapter mandatory behind ValidationPort (https://github.com/NVIDIA/NemoClaw); local allowlist fallback; advanced usage strongly recommended

✓ Review rubrics + soft pass / best-of retry (no hard ≥90 demo block)

✓ Cool final video for judging (~1:30)

✓ Minimal cool structured frontend (Project + Review + live status)

✓ Screen-recording backup of the full judging run

Phase 1 SHOULD support if time remains

○ Product brief export without CU

○ Live CU keyframe application from compiler output

○ Live cold render

Phase 1 MUST NOT depend on for Demo Done

✗ Open-world exact event geolocation autonomy

✗ CU inventing cinematic language

✗ CU fine-tuning smoothness as the quality strategy

✗ Hard score ≥90 before any render

✗ Cold Google login during judging

---

# Development Order (13 Hours)

Milestone 1 — ~1.0h

Repository, schemas, artifacts, project init, golden folder layout

Acceptance

Project initializes; golden asset paths resolve.

---

Milestone 2 — ~1.5h

Golden scenario pack

Primary + Yosemite backup:

research, route/KMZ, camera_plan, earthstudio project, MP4, expected scores

Acceptance

Backup judging path works with zero network.

---

Milestone 3 — ~2.0h

Decision agents (Research, Route, Camera)

Live-capable for primary; Yosemite may start from prepared KMZ

Acceptance

Produces versioned research / route / camera_plan artifacts.

---

Milestone 4 — ~1.5h

Keyframe Compiler

Schema required

Implementation attempted (Lab mode)

Infers altitude when KMZ lacks elevation

Acceptance

camera_plan (+ route) → keyframes.json (even if CU apply is later)

---

Milestone 5 — ~2.5h

Desktop Operator (H Company)

Warm Earth Studio session

Required judging actions: focus app, **import KMZ**, open/play project, save if needed

Full keyframe editing is Lab/Phase 2

Acceptance

Rehearsed 20–40s CU sequence succeeds ≥9/10 times on warm session.

---

Milestone 6 — ~1.5h

NemoClaw Validation Agent

Integrate NVIDIA/NemoClaw

Demo allowlist Auto Approval for import / render / export

Show approval in UI/logs

Acceptance

One irreversible action visibly passes NemoClaw in Demo mode.

---

Milestone 7 — ~1.0h

Review engine (soft gates)

Rubrics retained

Demo pass: present scores; do not block cool MP4

Lab: retry / best-of

Acceptance

timeline_review.json and video_review.json generate; demo continues.

---

Milestone 8 — ~1.5h

Frontend (cool + structured)

Project page: stage, artifacts, live status, CU/NemoClaw indicators

Review page: rubric bars, approval state

Settings: Demo / Lab / Product mode, Auto Approval

Acceptance

Judges can follow the spine without reading the terminal.

---

Milestone 9 — ~0.5h

Judging polish

1:30 script, backup recording, architecture closer

Acceptance

Dry run completes inside 1:30 with backup ready.

---

# Definition of Done

## Demo Done (required for judging)

Within ~1 minute 30 seconds:

- Golden scenario starts from UI or one command
- Artifacts appear (live or warm-cache)
- H Company imports KMZ (or equivalent visible Earth Studio op) on a warm session
- NemoClaw approval is visible once
- Cool final MP4 plays
- Backup recording exists

## Lab Done (stretch)

- Keyframe Compiler output applied at least once via CU
- Soft retry loop demonstrated offline

## Product Done (if demo Done early)

- Research + KMZ + Camera Plan exportable as a human brief

---

# Explicitly Deferred to Phase 2

- Open-world “exact disaster footprint” KMZ from arbitrary events
- Full CU keyframe authorship and smoothness fine-tuning
- Hard autonomous pass threshold (≥90) before export
- Cold login + cold full render as the only path
- Memory / guideline learning as a live dependency
- Premiere / After Effects / Blender / Gradium / Director Mode
