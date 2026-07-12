# Phase 1a — Demo Path Scope Freeze

Version: Phase 1a.1 (hybrid with MS-GeoWave demo-safe)

Status: Binding for MVP construction

Index: `00_index.md`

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
"Cycling downtown"
```

Route (binding primary scenario `cycling_downtown`):

Picnic Lookout, Presidio Park → Arguello Blvd & Geary Blvd (San Francisco downhill bicycle)

Live Demo prefers H Company generating / importing the route KMZ when available.

Also accepted in the same MVP template (same pipeline):

- one named place
- one short polyline / KML / KMZ trail

Backup scenario: `yosemite_backup` (Clouds Rest → Tunnel View). Team drops KMZ into `assets/golden/yosemite_backup/`.

Out of scope: multi-scene documentaries, reference-video mimicry as planner input, Premiere/AE.

---

# What “done” means for the demo

Live or replay-backed (~2 minutes stage time):

1. Research resolves Cycling downtown geography (Picnic Lookout → Arguello & Geary)
2. Route + elevation profile artifacts appear (live KMZ via H Company preferred)
3. Camera plan (3–6 shots) passes terrain clearance
4. H Company operates **Google Earth Studio**: import KMZ, upsert keyframes, save project
5. Timeline review score shown
6. One interactive modification demo, e.g.  
   “Zoom faster through the descent section”  
   → agent patches that segment and **smooth-reconnects** to the unchanged forward path
7. Deliverables: **Earth Studio project (ESP) mandatory**; cool **MP4 important** (live or golden)
8. Validation gate visible: **NemoClaw adapter mandatory**; local allowlist is fallback if NemoClaw is unreachable; advanced NemoClaw policy strongly recommended

Backup mandatory: prerecorded Studio run + modification example + golden ESP/MP4 packs (incl. Yosemite).

---

# In scope

- Artifact-first Cycling downtown (or single-place / trail) path
- Earth Studio semantic keyframe ops (not pixel planning)
- Terrain elevation service for clearance + terrain shape along path
- Constraint engine (`MIN_CLEARANCE_M`, motion envelopes)
- H Company DesktopExecutor adapter
- Timeline review (primary) before expensive render
- **Interactive modification loop** (NL edit → patch → blend → constrain → apply)
- Human-editable Studio project as first-class outcome
- `ValidationPort`: **NemoClaw adapter mandatory** (https://github.com/NVIDIA/NemoClaw); local allowlist always present as fallback; advanced NemoClaw usage optional but strongly recommended
- Demo / Lab / Product modes and golden packs (see `demo_strategy.md`)
- Thin status UI: artifacts, scores, “modify” input

---

# Explicitly out of scope for Phase 1a

- Google Earth Pro as animation executor
- Multi-location documentaries / storyboards
- Gradium voice
- Premiere / AE / Blender
- Memory promotion / auto guideline learning
- Demo death if NemoClaw is briefly unreachable (adapter is mandatory; local allowlist fallback must keep Demo alive)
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
| Cool MP4 (live or golden) | Important judging beat; ESP remains primary product outcome |

---

# Acceptance tests

1. Cycling downtown research + route with elevation profile
2. Camera plan compiles to Studio `KEYFRAME_UPSERT` ops
3. Forced 5m AGL hill skim rejected by constraints (never sent to H Company)
4. Studio: open → import KMZ → apply ≥3 keyframes → save → verify
5. NL modification “zoom faster in section X” produces new camera_plan version with blend window
6. Post-mod path is C1-ish smooth at join points (no instant heading/alt jumps beyond envelopes)
7. Dry-run works with MockExecutor + fixture DEM
8. NemoClaw adapter is wired behind `ValidationPort` (local allowlist fallback tested)

---

# Doc authority order

See `00_index.md`. Short form:

1. `phase1a_demo_scope.md` (this file)
2. `state_machine.md`
3. `desktop_execution_contract.md` / `interactive_modification.md` / `terrain_elevation_service.md` / `error_taxonomy.md`
4. Broader Phase 1 docs
5. `demo_strategy.md` (judging choreography + backups)
