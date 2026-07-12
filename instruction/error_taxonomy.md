# Execution Error Taxonomy (Phase 1a)

Version: Phase 1a.1

Authority: `phase1a_demo_scope.md`

---

# Premise

After Google Earth Studio control works, **most failures will be silly AI decisions**, not missing clicks:

- flying into terrain / skimming ridges
- whip pans, illegal tilt, impossible zoom rates
- modifications that break the forward path
- looking at the wrong subject

Therefore:

1. **Prevent** with terrain elevation service + code envelopes
2. **Detect** with Studio verify + screenshots + join checks
3. **Classify** with stable error codes
4. Prompts/manuals for taste — not as the only safety layer

---

# Error shape

```yaml
error:
  code: CONSTRAINT_TERRAIN_COLLISION
  class: prevented
  stage: CONSTRAINT_CHECK
  message: "clearance 4.2m < min 10m at t=12.0s"
  expected: { min_clearance_m: 10 }
  actual: { clearance_m: 4.2, terrain_m: 84.0, camera_alt_m: 88.2 }
  evidence:
    - artifacts/elevation/profile.json
    - artifacts/camera/camera_plan_v4.yaml
  retry_hint: raise_altitude_or_reroute
```

---

# Retry classes

| Class | Meaning | Handling |
|---|---|---|
| `prevented` | blocked before Studio apply | patch/repair plan |
| `retryable_local` | CUA/UI fluke | retry op ≤2 |
| `retryable_recompile` | bad cinematic/geometry/mod decision | new camera_plan version |
| `needs_human` | auth, ambiguity, oscillation | HUMAN_REVIEW / backup |
| `fatal` | unrecoverable | FAILED |
| `cancelled` | user stop | CANCELLED |

---

# A. Constraint / AI-decision errors (primary)

| Code | When | Class |
|---|---|---|
| `CONSTRAINT_TERRAIN_COLLISION` | keyframe clearance &lt; min | prevented |
| `CONSTRAINT_SEGMENT_INTERSECTS_TERRAIN` | samples between keyframes clip terrain | prevented |
| `CONSTRAINT_TILT_ILLEGAL` | tilt outside envelope | prevented |
| `CONSTRAINT_YAW_RATE_ILLEGAL` | heading rate too high | prevented |
| `CONSTRAINT_CLIMB_RATE_ILLEGAL` | altitude rate too high | prevented |
| `CONSTRAINT_ZOOM_RATE_ILLEGAL` | zoom/range rate too high | prevented |
| `DECISION_WRONG_SUBJECT` | framed wrong place | recompile |
| `DECISION_NO_REVEAL` | no establish before detail | recompile |
| `DECISION_DURATION_INFEASIBLE` | timing impossible | recompile |
| `REPAIR_OSCILLATION` | patches fight each other | needs_human |
| `REPAIR_NO_PROGRESS` | score flat | needs_human |

Unit test: forced 5m AGL skim → `CONSTRAINT_TERRAIN_COLLISION`, never calls H Company.

---

# B. Interactive modification / blend errors

| Code | When | Class |
|---|---|---|
| `MOD_WINDOW_UNRESOLVED` | cannot map utterance to time/shots | needs_human |
| `MOD_PATCH_EMPTY` | intent parsed but no keyframes changed | recompile |
| `MOD_BLEND_DISCONTINUITY` | join to forward path exceeds envelopes | recompile |
| `MOD_BLEND_OVERWRITES_FORWARD` | patch illegally rewrote post-blend path | fatal / recompile |
| `MOD_JOIN_VERIFY_FAIL` | Studio readback at blend end mismatches | retryable_local then recompile |
| `MOD_MANUAL_SYNC_REQUIRED` | user hand-edited Studio; artifacts stale | needs_human or sync job |

---

# C. Terrain service errors

| Code | When | Class |
|---|---|---|
| `TERRAIN_SAMPLE_FAIL` | tile/API failure | retryable_local / needs_human |
| `TERRAIN_DATA_UNCERTAIN` | coarse zoom / high uncertainty | inflate margin or needs_human |
| `TERRAIN_PROFILE_MISSING` | camera plan without profile | fatal for apply |

---

# D. Studio desktop / verify errors

| Code | When | Class |
|---|---|---|
| `SESSION_LAUNCH_FAIL` | Studio didn’t open | retryable_local / needs_human |
| `SESSION_AUTH_REQUIRED` | Google auth | needs_human |
| `IMPORT_VERIFY_FAIL` | KMZ missing after import | retryable_local |
| `OP_TARGET_NOT_FOUND` | UI control missing | retryable_local |
| `OP_TIMEOUT` | UI didn’t settle | retryable_local |
| `OP_DRAG_UNCALIBRATED` | timeline px/sec wrong (Layer C) | retryable_local |
| `DESKTOP_VERIFY_MISMATCH` | keyframe readback off tolerance | retryable_local |
| `VERIFY_ATTRIBUTE_CLAMPED` | Studio clamped values | recompile |
| `RENDER_TIMEOUT` / `RENDER_OUTPUT_MISSING` | gated render issues | retryable_local |

---

# E. Orchestration / safety

| Code | Class |
|---|---|
| `STATE_ILLEGAL_TRANSITION` | fatal |
| `ARTIFACT_MISSING` | fatal |
| `RETRY_BUDGET_EXCEEDED` | needs_human |
| `COST_BUDGET_EXCEEDED` | needs_human |
| `IRREVERSIBLE_WITHOUT_GATE` | fatal |
| `USER_CANCELLED` | cancelled |

---

# Handling sketch

```text
Terrain illegal before apply     → raise alt / repath; never Studio apply
Segment clip between keyframes   → densify + lift corridor altitudes
Mod “zoom faster” join break     → widen blend window / retarget hermite
Studio verify mismatch           → retry op; then recompile
User hand-edited timeline        → sync readback before next NL mod
Auth / terrain down              → HUMAN_REVIEW or Milton fixtures
```

---

# Minimum codes for spike

1. `CONSTRAINT_TERRAIN_COLLISION`
2. `CONSTRAINT_SEGMENT_INTERSECTS_TERRAIN`
3. `MOD_BLEND_DISCONTINUITY`
4. `DESKTOP_VERIFY_MISMATCH`
5. `IMPORT_VERIFY_FAIL`
6. `TERRAIN_SAMPLE_FAIL`
7. `SESSION_AUTH_REQUIRED`
8. `RETRY_BUDGET_EXCEEDED`
9. `USER_CANCELLED`
