# State Machine

Version: Phase 1a.1 (Earth Studio demo path)

Status: Binding

Authority: subordinate to `phase1a_demo_scope.md`

---

# Purpose

Finite state machine for:

1. Initial Milton (or single place/trail) production in **Google Earth Studio**
2. Interactive NL / human modification with **smooth reconnect**

If a transition is not listed, it is illegal.

---

# Design Rules

1. One project → one active state.
2. Artifacts are versioned; never overwritten.
3. Constraint failures never enter desktop apply states.
4. User may hand-edit the Earth Studio project; agent treats Studio + artifacts as reconcilable sources of truth via a sync/review step.
5. Modifications always create a new `camera_plan` version + blend window, then re-constrain.
6. Irreversible actions (`RENDER`, overwrite export) are `gated`.
7. Demo repair/mod budgets are small (fail fast to HUMAN_REVIEW or backup).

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

side exits: HUMAN_REVIEW | FAILED | CANCELLED
```

---

# State definitions

## INIT
Create project folder.

## INTAKE
Normalize user request (Milton demo, place, or trail). Capture duration prefs if any.

## RESEARCH
`research.md` — places, coords, sources, confidence.

## ROUTE
`route.json` + `route.kml` / `route.kmz`.

## ELEVATION_PROFILE
Terrain service samples corridor → `elevation_profile.json` (elevations, slope, uncertainty).

## CAMERA_PLAN
`camera_plan.yaml` from research + route + elevation + cinematic guidelines.

## CONSTRAINT_CHECK
Code gate: clearance, envelopes, schema.  
Fail → `MOD_PATCH_PLAN` / `REPAIR` path or `FAILED`.

## DESKTOP_SETUP
Open/focus Google Earth Studio; project new/open; screenshot proof.

## DESKTOP_IMPORT
Import KMZ/KML; verify track present.

## DESKTOP_APPLY_KEYFRAMES
Execute Layer-A Studio ops (`KEYFRAME_UPSERT`, `KEYFRAME_MOVE_TIME`, `SET_EASE`, …).

## DESKTOP_VERIFY
Readback / screenshot / compare expected keyframes within tolerance.

## TIMELINE_REVIEW
Score timeline vs plan + constraint audit.

## AWAIT_USER
Idle success state for interaction:

- user manually edits keyframes in Studio, or
- user sends NL modification, or
- user approves deliver/render

## MOD_INTAKE
Parse modification intent  
Example: “zoom faster between 0:08–0:14” → structured `mod_intent.json`.

## MOD_PATCH_PLAN
Change only the affected segment of camera plan (speeds, altitudes, easings).

## MOD_BLEND
Rebuild a **blend window** after the patch so motion reconnects smoothly to the unchanged forward path (see `interactive_modification.md`).

Then always return to `CONSTRAINT_CHECK`.

## RENDER_APPROVAL / RENDERING
Optional gated preview MP4.

## DELIVER
ESP project path + artifacts + optional render + modification history.

## HUMAN_REVIEW / FAILED / CANCELLED / COMPLETE
Paused or terminal.

---

# Legal transitions (core)

| From | To | Guard |
|---|---|---|
| INIT | INTAKE | project dir exists |
| INTAKE | RESEARCH | config.valid |
| RESEARCH | ROUTE | research ready |
| ROUTE | ELEVATION_PROFILE | route.valid |
| ELEVATION_PROFILE | CAMERA_PLAN | profile.ok OR degraded_with_warning |
| CAMERA_PLAN | CONSTRAINT_CHECK | schema_ok |
| CONSTRAINT_CHECK | DESKTOP_SETUP | legal (first apply) |
| CONSTRAINT_CHECK | DESKTOP_APPLY_KEYFRAMES | legal AND studio already open (mod apply) |
| CONSTRAINT_CHECK | MOD_PATCH_PLAN | illegal AND repair_budget > 0 |
| CONSTRAINT_CHECK | FAILED | illegal AND no budget |
| DESKTOP_SETUP | DESKTOP_IMPORT | studio.ready |
| DESKTOP_IMPORT | DESKTOP_APPLY_KEYFRAMES | import.verified |
| DESKTOP_APPLY_KEYFRAMES | DESKTOP_VERIFY | ops completed or partial |
| DESKTOP_VERIFY | TIMELINE_REVIEW | verify.complete |
| DESKTOP_VERIFY | DESKTOP_APPLY_KEYFRAMES | mismatch AND retries < max |
| TIMELINE_REVIEW | AWAIT_USER | score ≥ pass OR human accepts |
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
| RENDERING | DELIVER | render.success OR skipped |
| DELIVER | COMPLETE | manifest ok |
| ANY | CANCELLED | user cancel |
| ANY | HUMAN_REVIEW | escalate |

---

# Why this matches the vision

- Studio keyframes are the editable animation substrate
- H Company executes; it does not invent cinema
- Users can hand-edit **or** ask for changes
- Agent modifications are segment patches + blend, not full replans by default
- Terrain profile is a first-class stage before camera planning
