# Phase 1a — Demo Path Scope Freeze

Version: Phase 1a.1

Status: Binding for MVP construction

---

# Product premise (corrected)

**Google Earth Studio** is the animation system of record.

Users give a natural-language request for places, a trail, or a story.

GeoStory:

1. Researches and plans a camera path
2. Applies it as **Earth Studio keyframes** via H Company
3. Lets the user **edit the Studio project themselves** and/or ask for NL modifications
4. Agent patches keyframes and **blends forward** so the rest of the path reconnects smoothly
5. Uses a **terrain elevation service** (MapLibre DEM tiles or equivalent) so illegal near-terrain moves never execute

Google Earth Pro is **not** the Phase 1a executor. It may remain an optional research aid only.

---

# Single demo job

Primary prompt:

```text
"Hurricane Milton"
```

Also accepted in the same MVP template (same pipeline):

- one named place
- one short polyline / KML / KMZ trail

Out of scope: multi-scene documentaries, reference-video mimicry, Premiere/AE.

---

# What “done” means for the demo

Live or replay-backed (~2 minutes stage time):

1. Research resolves Milton geography
2. Route + elevation profile artifacts appear
3. Camera plan (3–6 shots) passes terrain clearance
4. H Company operates **Google Earth Studio**: import KMZ, upsert keyframes, save project
5. Timeline review score shown
6. One interactive modification demo, e.g.  
   “Zoom faster through the landfall section”  
   → agent patches that segment and **smooth-reconnects** to the unchanged forward path
7. Deliverable: Earth Studio project (ESP) + optional short render if time allows

Backup mandatory: prerecorded Studio run + modification example.

---

# In scope

- Artifact-first Milton (or single-place / trail) path
- Earth Studio semantic keyframe ops (not pixel planning)
- Terrain elevation service for clearance + terrain shape along path
- Constraint engine (`MIN_CLEARANCE_M`, motion envelopes)
- H Company DesktopExecutor adapter
- Timeline review (primary) before expensive render
- **Interactive modification loop** (NL edit → patch → blend → constrain → apply)
- Human-editable Studio project as first-class outcome
- Local validation allowlist (NemoClaw optional)
- Thin status UI: artifacts, scores, “modify” input

---

# Explicitly out of scope for Phase 1a

- Google Earth Pro as animation executor
- Multi-location documentaries / storyboards
- Gradium voice
- Premiere / AE / Blender
- Memory promotion / auto guideline learning
- Full NemoClaw dependency
- Polished multi-page product UI

---

# Terrain policy (non-negotiable)

Before any Studio keyframe apply/patch:

1. Sample terrain along proposed camera path (and look-at ground track)
2. Reject if `camera_alt_msl < terrain_elev_m + MIN_CLEARANCE_M`
3. Default `MIN_CLEARANCE_M = 10` (raise in steep/uncertain DEM)
4. Reject illegal speed / heading / tilt envelopes
5. On modification, re-check the **patched segment + blend window**, not only the edited keyframes

AI may propose silly moves. **Code makes them illegal.**

---

# Measurement stack

| Signal | Use |
|---|---|
| Terrain elevation service (DEM tiles) | clearance, slope, terrain shape, repair altitudes |
| Earth Studio timeline readback / screenshots | did keyframes land; UI errors |
| Camera plan vs execution trace | apply/verify loop |
| Optional short preview render | Phase 1a nice-to-have, not required for demo pass |

---

# Acceptance tests

1. Milton research + route with elevation profile
2. Camera plan compiles to Studio `KEYFRAME_UPSERT` ops
3. Forced 5m AGL hill skim rejected by constraints (never sent to H Company)
4. Studio: open → import KMZ → apply ≥3 keyframes → save → verify
5. NL modification “zoom faster in section X” produces new camera_plan version with blend window
6. Post-mod path is C1-ish smooth at join points (no instant heading/alt jumps beyond envelopes)
7. Dry-run works with MockExecutor + fixture DEM

---

# Doc authority order

1. `phase1a_demo_scope.md` (this file)
2. `state_machine.md`
3. `desktop_execution_contract.md`
4. `interactive_modification.md`
5. `terrain_elevation_service.md`
6. `error_taxonomy.md`
7. older Phase 1 docs
