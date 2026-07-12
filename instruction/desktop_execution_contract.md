# Desktop Execution Contract (Phase 1a — Google Earth Studio)

Version: Phase 1a.1

Authority: `phase1a_demo_scope.md`

---

# App roles

| App | Role |
|---|---|
| **Google Earth Studio** | Primary. Timeline, keyframes, KMZ import, save ESP, render |
| Google Maps / search | Research |
| Google Earth Pro | Optional research aid only — **not** animation executor |
| Terrain elevation service | Backend clearance + terrain shape (see `terrain_elevation_service.md`) |

---

# Is “move keyframe by X pixels” a good idea?

## Short answer

**No as the planned action space. Yes only as a hidden Layer-C primitive inside a verified Studio procedure.**

Earth Studio’s value is exactly what you described: **keyframes are a clean, user-editable animation substrate**. The agent should speak in **time + camera attributes**, not screen pixels.

| Plan language | Verdict |
|---|---|
| `DragKeyframe(+42px)` | Bad — pixels ≠ seconds; zoom/DPI/timeline scale dependent |
| `KEYFRAME_UPSERT(time_s=8.0, altitude_m=1200, …)` | Good — matches Studio; user can see/edit same controls |
| Procedure uses pixel drag after measuring timeline px/sec | OK — only inside Layer B, then verify |

---

# Three-layer action space

```text
Layer A  Semantic Studio ops     ← camera plan / mod patch emit these
Layer B  Studio UI procedures    ← H Company adapter
Layer C  Motor primitives        ← click / type / drag-by-pixels ONLY here
```

---

# Layer A — Semantic ops (AI-facing)

## Session / project

| Op | Args |
|---|---|
| `STUDIO_SESSION_ENSURE` | — |
| `PROJECT_NEW` | `name` |
| `PROJECT_OPEN` | `path` |
| `PROJECT_SAVE` | `path` |
| `PROJECT_SAVE_AS` | `path` |

## Import

| Op | Args |
|---|---|
| `IMPORT_KMZ` | `path` |
| `IMPORT_KML` | `path` |

## Timeline / keyframes

| Op | Args | Meaning |
|---|---|---|
| `TIMELINE_SET_DURATION` | `seconds` | |
| `TIMELINE_SET_FPS` | `fps` | |
| `TIMELINE_GOTO` | `time_s` | |
| `KEYFRAME_UPSERT` | `time_s`, camera attrs, ease | create/update at time |
| `KEYFRAME_DELETE` | `time_s`, `attrs[]?` | |
| `KEYFRAME_MOVE_TIME` | `from_s`, `to_s` | retiming (e.g. zoom faster) |
| `SET_EASE` | `time_s`, `ease` | |
| `APPLY_PATCH_WINDOW` | `t0`, `t1`, ops[] | batch apply a mod blend window |

### Camera attrs

`latitude`, `longitude`, `altitude_m`, `heading_deg`, `tilt_deg`, `roll_deg`  
(+ target fields if Studio target track used)

### Example

```yaml
op: KEYFRAME_UPSERT
time_s: 8.0
attrs:
  latitude: 27.6648
  longitude: -82.5150
  altitude_m: 1200
  heading_deg: 45
  tilt_deg: 65
  roll_deg: 0
ease: ease_in_out
tolerance:
  altitude_m: 25
  angle_deg: 2
  time_s: 0.1
```

## Verify / evidence

| Op | Args |
|---|---|
| `READ_KEYFRAME` | `time_s`, `attrs[]` |
| `READ_DURATION` | — |
| `SCREENSHOT` | `path`, `region?` |
| `VERIFY_EQUALS` | expected + tolerance |

## Render / export (gated)

| Op | Args |
|---|---|
| `RENDER_START` | `preset`, `out_path` |
| `RENDER_WAIT` | `timeout_s` |
| `EXPORT_PROJECT` | `path` |

**Rule:** every mutating op followed by readback/verify before dependent mutates.

---

# Compilation

Camera Planner / Mod Patcher emit cinematic intent.  
A deterministic compiler turns shots + patches into Layer A ops.

Modification example (“zoom faster 8s–14s”):

```text
KEYFRAME_MOVE_TIME / retimed upserts inside window
SET_EASE on boundaries
APPLY_PATCH_WINDOW for blend region after 14s
VERIFY join keyframes
```

---

# Constraint gate before apply

Uses terrain elevation service + envelopes:

```text
illegal if clearance < MIN_CLEARANCE_M
illegal if segment samples hit inflated terrain
illegal if |Δheading|/Δt or |Δalt|/Δt beyond envelopes
```

On modifications, gate the **patch + blend window**, not the whole show only.

---

# Layer B sketch (`KEYFRAME_UPSERT`)

```text
1. constraints already passed
2. focus Earth Studio
3. TIMELINE_GOTO(time)
4. set attribute fields (typed values preferred over scrubbing)
5. ensure keyframe exists
6. READ_KEYFRAME + VERIFY
7. SCREENSHOT evidence
```

Pixel timeline drag only if typed entry unavailable — then calibrate px/sec and verify time.

---

# Layer C (hidden)

`CLICK`, `TYPE`, `HOTKEY`, `DRAG(dx,dy)`, `SCROLL`, `WAIT`, `FIND`

Never in `camera_plan.yaml` / `mod_intent.json`.

---

# Phase 1a spike minimum

1. `STUDIO_SESSION_ENSURE`
2. `PROJECT_NEW` / `PROJECT_SAVE`
3. `IMPORT_KMZ`
4. `KEYFRAME_UPSERT` × N
5. `READ_KEYFRAME` + `VERIFY_EQUALS`
6. One `KEYFRAME_MOVE_TIME` / retiming patch (modification demo)
7. Terrain-blocked illegal altitude unit test
