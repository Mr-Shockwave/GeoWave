# Orchestrator State Machine

Version: Phase 1a.1 (Earth Studio demo path) + Demo-Safe modes

Status: Binding for construction

Authority: subordinate to `phase1a_demo_scope.md`

See also: `demo_strategy.md` (judging fallbacks), `interactive_modification.md`, `terrain_elevation_service.md`

---

# Purpose

Finite state machine for:

1. Initial Milton (or single place/trail) production in **Google Earth Studio**
2. Interactive NL / human modification with **smooth reconnect**
3. Demo-safe operation via Demo / Lab / Product modes and golden fallbacks

If a transition is not listed, it is illegal.

Demo mode may skip or soften some review hard-stops and may substitute golden artifacts when live stages fail (see Soft Demo Rules).

---

# Design Rules

1. One project → one active state.
2. Artifacts are versioned; never overwritten.
3. Constraint failures never enter desktop apply states.
4. User may hand-edit the Earth Studio project; agent treats Studio + artifacts as reconcilable sources of truth via a sync/review step.
5. Modifications always create a new `camera_plan` version + blend window, then re-constrain.
6. Irreversible actions (`RENDER`, overwrite export, import/apply when policy says so) are `gated` via `ValidationPort`.
7. Demo repair/mod budgets are small (fail fast to HUMAN_REVIEW or backup).
8. Primary deliverable is the editable ESP; MP4 is important but may be golden in Demo mode.

---

# Modes (set at INIT)

| Mode | Behavior |
|---|---|
| **Demo** | Soft review gates; golden artifacts / ESP / MP4 allowed; prefer show over retries |
| **Lab** | Attempt live keyframe apply + modify/blend; measure success rate |
| **Product** | Human-usable brief export even if CU is incomplete |

Select scenario: `primary` / `yosemite_backup` / `lab`.

---

# States

```text
INIT
→ INTAKE
→ RESEARCH
→ ROUTE
→ ELEVATION_PROFILE          # terrain service samples route corridor
→ CAMERA_PLAN
→ CONSTRAINT_CHECK
→ DESKTOP_SETUP              # Earth Studio
→ DESKTOP_IMPORT             # KMZ / assets
→ DESKTOP_APPLY_KEYFRAMES
→ DESKTOP_VERIFY
→ TIMELINE_REVIEW
→ AWAIT_USER                 # user may edit Studio manually or type a mod
→ MOD_INTAKE                 # optional NL modification
→ MOD_PATCH_PLAN             # local segment change
→ MOD_BLEND                  # smooth reconnect to forward path
→ CONSTRAINT_CHECK           # re-enter
→ DESKTOP_APPLY_KEYFRAMES    # patch apply
→ DESKTOP_VERIFY
→ TIMELINE_REVIEW
→ RENDER_APPROVAL `gated`    # optional for demo
→ RENDERING                  # optional
→ DELIVER
→ COMPLETE

side exits: HUMAN_REVIEW | FAILED | CANCELLED | DEMO_FALLBACK
```

`DEMO_FALLBACK` loads golden ESP / MP4 / recording and continues the judging script without pretending the live stage succeeded.

---

# State definitions

## INIT

Create project folder.

Select mode: Demo / Lab / Product.

Select scenario: primary / yosemite_backup / lab.

## INTAKE

Normalize user request (Milton demo, place, or trail). Capture duration prefs if any.

## RESEARCH

`research.md` — places, coords, sources, confidence.

Demo may load golden research if live research fails or is timeboxed.

## ROUTE

`route.json` + `route.kml` / `route.kmz`.

May load prepared KMZ (Yosemite). Altitude may be absent on the KMZ.

## ELEVATION_PROFILE

Terrain service samples corridor → `elevation_profile.json` (elevations, slope, uncertainty).

Demo may use cached Milton / Yosemite elevation fixtures.

## CAMERA_PLAN

`camera_plan.yaml` from research + route + elevation + cinematic guidelines.

Optional compile step may also emit `keyframes.json` for Layer-A ops (Lab).

## CONSTRAINT_CHECK

Code gate: clearance, envelopes, schema.

Fail → `MOD_PATCH_PLAN` / repair path, `FAILED`, or (Demo) `DEMO_FALLBACK` after budget.

Illegal poses never call H Company.

## DESKTOP_SETUP

Open/focus Google Earth Studio; project new/open; screenshot proof.

Warm session preferred for judging.

## DESKTOP_IMPORT

Import KMZ/KML; verify track present.

Gated irreversible action when policy requires.

## DESKTOP_APPLY_KEYFRAMES

Execute Layer-A Studio ops (`KEYFRAME_UPSERT`, `KEYFRAME_MOVE_TIME`, `SET_EASE`, …).

Demo may open a prepared golden ESP if live apply is unreliable.

## DESKTOP_VERIFY

Readback / screenshot / compare expected keyframes within tolerance.

## TIMELINE_REVIEW

Score timeline vs plan + constraint audit.

Demo: present scores; do not hard-fail the show.

## AWAIT_USER

Idle success state for interaction:

- user manually edits keyframes in Studio, or
- user sends NL modification, or
- user approves deliver/render

## MOD_INTAKE

Parse modification intent → `mod_intent.json`.

Example: “zoom faster between 0:08–0:14”.

## MOD_PATCH_PLAN

Change only the affected segment of camera plan (speeds, altitudes, easings).

## MOD_BLEND

Rebuild a **blend window** after the patch so motion reconnects smoothly to the unchanged forward path (see `interactive_modification.md`).

Then always return to `CONSTRAINT_CHECK`.

## RENDER_APPROVAL / RENDERING

Optional gated preview MP4.

Demo: prefer pre-rendered cool MP4 unless a warm render is already ready.

## DELIVER

ESP project path (primary) + artifacts + optional render + modification history.

## HUMAN_REVIEW / FAILED / CANCELLED / COMPLETE / DEMO_FALLBACK

Paused, terminal, or judging-fallback paths.

---

# Legal transitions (core)

| From | To | Guard |
|---|---|---|
| INIT | INTAKE | project dir exists |
| INTAKE | RESEARCH | config.valid |
| RESEARCH | ROUTE | research ready OR demo_golden_research |
| ROUTE | ELEVATION_PROFILE | route.valid |
| ELEVATION_PROFILE | CAMERA_PLAN | profile.ok OR degraded_with_warning OR demo_fixture |
| CAMERA_PLAN | CONSTRAINT_CHECK | schema_ok |
| CONSTRAINT_CHECK | DESKTOP_SETUP | legal (first apply) |
| CONSTRAINT_CHECK | DESKTOP_APPLY_KEYFRAMES | legal AND studio already open (mod apply) |
| CONSTRAINT_CHECK | MOD_PATCH_PLAN | illegal AND repair_budget > 0 |
| CONSTRAINT_CHECK | FAILED | illegal AND no budget AND not Demo |
| CONSTRAINT_CHECK | DEMO_FALLBACK | illegal OR apply blocked AND Demo |
| DESKTOP_SETUP | DESKTOP_IMPORT | studio.ready |
| DESKTOP_IMPORT | DESKTOP_APPLY_KEYFRAMES | import.verified OR demo opens golden ESP |
| DESKTOP_APPLY_KEYFRAMES | DESKTOP_VERIFY | ops completed or partial |
| DESKTOP_VERIFY | TIMELINE_REVIEW | verify.complete OR demo soft-pass |
| DESKTOP_VERIFY | DESKTOP_APPLY_KEYFRAMES | mismatch AND retries < max |
| TIMELINE_REVIEW | AWAIT_USER | score ≥ pass OR human accepts OR Demo soft-pass |
| TIMELINE_REVIEW | MOD_PATCH_PLAN | soft fail AND budget > 0 |
| TIMELINE_REVIEW | HUMAN_REVIEW | hard fail / no budget |
| AWAIT_USER | MOD_INTAKE | user NL modification |
| AWAIT_USER | DESKTOP_VERIFY | user says they hand-edited Studio |
| AWAIT_USER | RENDER_APPROVAL | user wants render |
| AWAIT_USER | DELIVER | user accepts ESP |
| MOD_INTAKE | MOD_PATCH_PLAN | mod_intent.valid |
| MOD_PATCH_PLAN | MOD_BLEND | patch written |
| MOD_BLEND | CONSTRAINT_CHECK | blend written |
| RENDER_APPROVAL | RENDERING | approved |
| RENDER_APPROVAL | DELIVER | skip render |
| RENDERING | DELIVER | render.success OR skipped OR demo_golden_mp4 |
| DELIVER | COMPLETE | manifest ok |
| DEMO_FALLBACK | DELIVER | golden ESP/MP4/recording attached |
| ANY | CANCELLED | user cancel |
| ANY | HUMAN_REVIEW | escalate |

---

# Soft Demo Rules

- Soft research / route / camera / timeline review gates
- Do not burn judging time on retries
- Prefer `DEMO_FALLBACK` over `FAILED` when a golden pack exists
- Validation still runs (local allowlist minimum); show the gate UI even if NemoClaw is mocked

---

# Auto Approval

Demo default

```
Irreversible action
↓
ValidationPort (NemoClaw adapter if available, else local allowlist)
↓
Approve
↓
Continue
```

Lab / product quality path

```
Review Score
↓
Soft threshold met
↓
Continue
Else
↓
Retry / best-of
Else
↓
Human Review or present best
```

---

# Maximum Retry

Lab default: 3

Demo: do not burn judging time on retries.

Future: adaptive retry count based on confidence.

---

# Why this matches the vision

- Studio keyframes are the editable animation substrate (ESP primary)
- Cool MP4 remains an important judging beat (golden allowed)
- H Company executes; it does not invent cinema
- Users can hand-edit **or** ask for changes
- Agent modifications are segment patches + blend, not full replans by default
- Terrain profile is a first-class stage before camera planning
- Demo backups keep judging reliable without lying about product direction
