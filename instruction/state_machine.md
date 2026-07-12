# Orchestrator State Machine

Version: Phase 1 Demo-Safe

---

Every project follows the same deterministic state machine.

Demo mode may skip or soften some review hard-stops.

```
Created

↓

Research

↓

Research Review

↓

Route Planning

↓

Route Review

↓

Camera Planning

↓

Camera Review

↓

Keyframe Compile

↓

Desktop Execution

↓

Timeline Review

↓

Iteration (Lab)

↓

Timeline Approved / Demo Present

↓

Render or Present Golden MP4

↓

Video Review

↓

Completed
```

---

# State Definitions

## Created

Receive user request.

Create project folder.

Initialize artifacts.

Select mode: Demo / Lab / Product.

Select scenario: primary / yosemite_backup / lab.

---

## Research

Determine

Locations

Coordinates

References

Trail

Supporting material

Output

research.md

Demo may load golden research if live research fails or is timeboxed.

---

## Research Review

Verify

Location correctness

Coordinate confidence

Missing references

Soft in Demo mode.

---

## Route Planning

Generate

Route

KMZ

Camera targets

or load prepared KMZ (Yosemite)

Output

route.kmz

route.json

Altitude may be absent.

---

## Route Review

Validate

Path

Continuity

Distance

Camera feasibility

Soft in Demo mode.

---

## Camera Planning

Generate

camera_plan.yaml

Movement sequence

Timing

Transitions

Orbit

Zoom

Follow Trail

---

## Camera Review

Evaluate

Movement diversity

Target framing

Motion continuity

Expected smoothness

Soft in Demo mode.

---

## Keyframe Compile

Produce keyframes.json

Infer altitude when KMZ lacks elevation

Demo may still proceed with golden Earth Studio project if compile is incomplete.

---

## Desktop Execution

H Company executes

Google Earth Studio (warm session)

Imports KMZ (required judging beat)

Opens / plays project

Optional: apply keyframes (Lab)

Optional: save / start render

---

## Timeline Review

Evaluate

Heading

Pitch

Altitude

Target

Speed

Ease

Frame continuity

Review Score

Demo: present scores; do not hard-fail the show.

---

## Iteration

Lab only by default

If score below Lab threshold

↓

Modify camera plan / recompile

↓

Repeat execution

---

## Timeline Approved / Demo Present

Lab: proceed to rendering when soft/lab threshold met or best-of chosen.

Demo: proceed to present cool MP4 (golden allowed).

---

## Render or Present Golden MP4

Demo: play pre-rendered cool MP4 unless a warm render is already ready.

Lab / Auto Approval: attempt real render when reliable.

Manual mode may export project only.

---

## Video Review

Evaluate

Render quality

Frame stability

Visual correctness

Final score

Demo may annotate golden MP4 scores for UI.

---

## Completed

Update

Project Memory (if scaffold enabled)

User Memory (optional)

Guidelines (optional)

Logs

---

# Failure State

Any state may transition to

FAILED

Reasons

Exceeded retries (Lab)

Tool failure

Missing resource

Validation rejected (non-allowlisted)

Human cancellation

Demo mode should prefer PAUSE + fallback artifact over FAILED when possible.

---

# Pause State

Any manual review pauses execution.

Resume continues from current state.

---

# Auto Approval

Demo default

```
Irreversible action
↓
NemoClaw allowlist policy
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

Lab default

3

Demo

Do not burn judging time on retries.

Future

Adaptive retry count

Based on confidence.
