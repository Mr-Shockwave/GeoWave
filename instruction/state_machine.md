# Orchestrator State Machine

Version: Phase 1

---

Every project follows the same deterministic state machine.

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

Desktop Execution

↓

Timeline Review

↓

Iteration

↓

Timeline Approved

↓

Render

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

---

## Research Review

Verify

Location correctness

Coordinate confidence

Missing references

---

## Route Planning

Generate

Route

KMZ

Camera targets

Output

route.kmz

route.json

---

## Route Review

Validate

Path

Continuity

Distance

Camera feasibility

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

---

## Desktop Execution

H Company executes

Google Earth Studio

Imports

Keyframes

Animation

Timeline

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

---

## Iteration

If score below threshold

↓

Modify camera plan

↓

Repeat execution

---

## Timeline Approved

Proceed to rendering.

---

## Render

Produce final video.

Only in Auto Approval mode.

Manual mode exports project only.

---

## Video Review

Evaluate

Render quality

Frame stability

Visual correctness

Final score

---

## Completed

Update

Project Memory

User Memory

Guidelines

Logs

---

# Failure State

Any state may transition to

FAILED

Reasons

Exceeded retries

Tool failure

Missing resource

Validation rejected

Human cancellation

---

# Pause State

Any manual review pauses execution.

Resume continues from current state.

---

# Auto Approval

Default

```
Review Score

↓

Threshold Met

↓

Continue

Else

↓

Retry

Else

↓

Human Review
```

---

# Maximum Retry

Default

3

Future

Adaptive retry count

Based on confidence.