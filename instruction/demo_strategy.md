# Demo Strategy

Hackathon Judging

~1 Minute 30 Seconds – 2 Minutes

(Public demo may differ; this doc is the Phase 1 judging script.)

Authority: subordinate to `phase1a_demo_scope.md` for product truth; this file owns **judging choreography and fallbacks**.

---

# Philosophy

Never explain architecture first.

Show the magic first.

Explain later.

Priority when time is short:

1. Cool final video (and/or visible ESP timeline)
2. Visible H Company Earth Studio control (KMZ import + keyframes when possible)
3. Live research / route / elevation / camera
4. Validation flash (local allowlist and/or NemoClaw)
5. Interactive modify + blend (if time)
6. Architecture closer

---

# Scenarios

## Primary

Cycling downtown (`cycling_downtown`)

Picnic Lookout, Presidio → Arguello Blvd & Geary Blvd

Live Demo prefers H Company generating / importing the route KMZ.

## Backup

Yosemite wingsuit (`yosemite_backup`)

Clouds Rest Peak → Tunnel View (Yosemite Valley entrance)

Team drops prepared KMZ into `assets/golden/yosemite_backup/`

Camera plan + terrain service enforce safe altitudes

Never rely on live internet for backup.

---

# Judging Flow (~1:45 preferred; cut to ~1:30 if needed)

0:00

User enters primary prompt (or one-click golden run)

“Cycling downtown”

---

0:10

Research / route artifacts appear

Prefer live Decision agents

Warm-cache is acceptable if live fails; do not stall

---

0:20

Elevation profile sampled (terrain DEM)

Constraint story ready (clearance floor)

---

0:25

Validation gate lights up (NemoClaw preferred / mandatory adapter; local allowlist fallback)

Irreversible action approved (import / open / apply project)

---

0:30

Camera plan shots shown briefly

Optional: show a blocked illegal skim rejected by constraints

---

0:40

H Company operates Google Earth Studio (warm session)

Imports KMZ

Writes keyframes (Lab / Product path; Demo may open golden ESP if apply is flaky)

Saves editable project

Playback or scrub so judges see motion

---

1:05

Timeline review score (soft / expected golden scores OK)

---

1:15

User modification (if time / Lab)

“Zoom faster into landfall”

Agent patches window + blends forward

Timeline updates smoothly into existing path

Else skip to deliverables

---

1:30

Deliverables

Show ESP as primary outcome

Play cool MP4 (pre-rendered golden allowed and preferred for reliability)

Live render is a bonus only if already warm

---

1:40

One-line architecture

Decision → Terrain constraints → Studio execution → Modify/blend → Validation

Point at artifacts + H Company + ValidationPort (NemoClaw-ready)

---

1:45 / 1:30

Stop cleanly

---

# Judge Talking Points

Technicality

Autonomous desktop operation (H Company adapter)

Artifact-driven architecture

Terrain elevation constraints (code, not prompts alone)

ValidationPort — local allowlist + NemoClaw when available

Self-review rubrics (even with soft demo gates)

Interactive modify + smooth reconnect

Creativity

AI cinematographer

Not merely an animation generator

Usefulness

Teachers, journalists, researchers, travel creators

Editable Earth Studio projects + geographic story briefs

Track Alignment

H Company — desktop operation / KMZ / keyframes

NemoClaw — validation (real integration when possible; local gate always)

---

# Live vs Guaranteed

| Beat | Prefer | Guaranteed fallback |
|------|--------|---------------------|
| Research / route / camera / elevation | Live agents + DEM | Warm-cached golden artifacts + cycling_downtown elevation fixture |
| Earth Studio | Live CU KMZ import + keyframe apply + save ESP | Rehearsed CU; else open golden ESP; else cut to recording |
| Interactive modification | Live patch + blend | Prerecorded modify beat |
| Final video | Cool golden MP4 (and/or short live render) | Same MP4 from disk |
| Validation | NemoClaw allowlisted approval | Local allowlist; show log/UI |

ESP outranks a flaky live render. Cool video outranks a flaky live Decision run.

---

# Backup Plan

Always prepare

One continuous screen recording of the successful judging run (including modify beat if claimed)

One completed Earth Studio project (primary + Yosemite)

One rendered cool MP4 per scenario

One architecture diagram / closer slide

Prepared Yosemite KMZ (no altitude required)

Cached cycling_downtown elevation fixture

Never rely on live internet.

If CU flakes mid-judging: cut to recording without apology, keep talking track alignment.

---

# Operator script (Prompt 10)

Use the timed checklist: `scripts/judging_1m30.md`  
Backup media folder: `assets/recordings/`  
Camera-only iterate: `uv run geowave retune <project> --dense --altitude-boost 5`
