# Interactive Modification

Version: Phase 1a.1

Authority: `phase1a_demo_scope.md`

---

# Why this exists

Earth Studio keyframes are the shared substrate:

- H Company writes them
- the user can edit them by hand in Studio
- the agent can modify them from natural language

The hard part is not “change one keyframe.”  
The hard part is **changing a section without breaking the path that continues afterward**.

---

# User modes

## 1. Manual Studio edit
User tweaks keyframes directly in Google Earth Studio.

Agent path:

```text
AWAIT_USER → DESKTOP_VERIFY → TIMELINE_REVIEW → AWAIT_USER
```

Optionally reconcile into a new `camera_plan` version (“read back timeline → artifact sync”) so later NL mods start from truth.

## 2. Natural-language modification
Examples:

- “Zoom faster through the landfall section”
- “Stay higher over Tampa Bay”
- “Make the orbit slower and smoother”
- “Hold on the coastline two seconds longer”

Agent path:

```text
MOD_INTAKE → MOD_PATCH_PLAN → MOD_BLEND → CONSTRAINT_CHECK → apply/verify/review
```

---

# Artifacts

## `mod_intent.json`

```yaml
id: mod_001
project_id: ...
source_camera_plan: camera_plan@v3
utterance: "Zoom faster between landfall approach and downtown reveal"
window:
  mode: time | shot_ids | place_name
  t0_s: 8.0
  t1_s: 14.0
goals:
  - type: increase_zoom_speed
    factor: 1.4
constraints_inherited: true
```

## `camera_plan` patch version

New immutable version. Never edit v3 in place.

## `blend_window.json`

Describes how the patched segment reconnects to the untouched forward path.

```yaml
patch_window: { t0_s: 8.0, t1_s: 14.0 }
blend_window: { t0_s: 14.0, t1_s: 18.0 }   # forward reconnect
anchor_before: keyframe_at_7_5             # unchanged left boundary
anchor_after: keyframe_at_18_0             # unchanged right target
method: cubic_hermite | ease_match | resample
preserve_forward_from_s: 18.0
```

---

# Algorithm (MVP)

Given plan P and intent M:

1. **Locate window**  
   Map utterance → time/shot window (from shot ids, place names, or explicit times).

2. **Patch locally**  
   Apply goal inside `[t0, t1]` only  
   Examples:
   - faster zoom → compress time spacing and/or steeper altitude/range deltas in window
   - higher altitude → raise `altitude_m` with clearance re-check
   - longer hold → insert/extend dwell keyframes

3. **Define blend window**  
   Default: next 2–4 seconds (or until next major shot boundary) after `t1`.

4. **Smooth reconnect**  
   At `t1+`, camera attributes must meet the **unchanged** forward keyframe at blend end:
   - match lat/lon/alt/heading/tilt within tolerances at blend end
   - enforce max Δheading/Δalt rates inside blend
   - prefer Hermite / ease continuity over linear jumps

5. **Constraint check**  
   Sample terrain on patched + blend camera path.  
   Illegal → auto-raise altitude or widen blend; else ask user.

6. **Compile → Studio ops**  
   Only rewrite keyframes in `[t0, blend_end]`.  
   Forward path after blend end stays untouched when possible.

7. **Verify join**  
   Read back boundary keyframes; fail if discontinuity > envelopes.

---

# Smooth reconnect definition (MVP pass criteria)

At blend end keyframe:

- attribute error within verify tolerances
- no heading jump > `MAX_JOIN_HEADING_DELTA_DEG` from previous frame spacing
- no altitude jump > `MAX_JOIN_ALT_DELTA_M`
- clearance legal throughout patch + blend

This is “C0/C1 enough for demo,” not offline film-grade spline perfection.

---

# What the agent must not do on a small mod

- Full replan from RESEARCH by default
- Rewrite the entire timeline
- Emit pixel drags as the patch language
- Apply Studio changes before constraint check

---

# Demo beat (Milton)

1. Show initial Studio timeline flying Milton approach  
2. User: “Zoom faster into landfall”  
3. UI shows mod_intent + highlighted patch/blend windows  
4. Agent updates keyframes only in that region  
5. Playback continues smoothly into the existing forward path
