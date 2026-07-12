# Review Engine

Version: Phase 1 Demo-Safe

---

# Philosophy

Rendering is expensive.

Poor animations should never be rendered in Lab mode when avoidable.

Demo mode prioritizes a cool guaranteed MP4 over hard quality deadlocks.

The system contains two review stages.

Timeline Review
↓

Render or Present MP4
↓

Video Review

Timeline Review remains the primary planning review stage.

---

# Review Categories

Every review consists of six independent scores.

Each score ranges from

0

↓

100

The overall score is NOT a simple average.

Some categories have higher weight.

---

# Review Rubrics

## 1 Target Visibility

Weight

25%

Checks

• Is the intended target visible?

• Is it centered?

• Is it occluded?

• Is the camera too far?

• Is altitude appropriate?

---

## 2 Camera Motion

Weight

20%

Checks

Motion continuity

Abrupt movement

Acceleration

Deceleration

Natural movement

Camera stability

---

## 3 Composition

Weight

15%

Checks

Subject placement

Rule of thirds

Balanced framing

Horizon quality

Tilt

Perspective

---

## 4 Cinematic Language

Weight

15%

Checks

Correct movement choice

Orbit suitability

Zoom appropriateness

Transition quality

Movement diversity

---

## 5 Story Continuity

Weight

15%

Checks

Logical sequence

Location continuity

Camera continuity

Narrative progression

---

## 6 Technical Quality

Weight

10%

Checks

Timeline consistency

Keyframe spacing

Ease curves

Rendering configuration

Import correctness

---

# Overall Score

Weighted combination of the six categories.

Example overall

92.8

---

# Pass Thresholds (Phase 1)

## Demo mode

No hard block on judging.

Scores are computed and displayed.

Cool golden MP4 may present even if live timeline score is below Lab thresholds.

## Lab mode

Soft continue threshold

80

Retry / revise band

70–79

Major planning revision

Below 70

Best-of after max retries

Present best artifact rather than infinite failure

## Aspirational (Phase 2 autonomy)

90+

Hard gate before export when CU keyframing is reliable

---

# Retry Limit

Maximum (Lab)

3

If exceeded

↓

Present best artifact

or

Human Review

or

Stop

Demo does not exhaust retries on stage.

---

# Timeline Review

Prefers machine-readable inputs when available:

keyframes.json

camera_plan.yaml

route metadata

Earth Studio export dumps if obtainable

NOT only rendered pixels.

If machine-readable timeline cannot be extracted, score plan + compiler output and mark confidence low.

---

# Video Review

Video Review confirms

Rendered output

Frame stability

Unexpected artifacts

Visual correctness

Render success

Demo may run Video Review against the golden MP4 for UI credibility.

Cinematic categories should not re-fail a Demo presentation after a cool video is chosen.

---

# Human Review Mode

Every review produces

Review report

Annotated issues

Suggested changes

The user may

Accept

Modify

Reject

---

# Auto Approval

Demo

NemoClaw allowlist decides irreversible actions.

Review scores inform narration, not deadlock.

Lab

If overall score ≥ soft threshold

↓

Continue

Else

↓

Retry / best-of

---

# Future Review

Phase 2

Hard ≥90 autonomy gate when earned

Semantic story review

Emotion

Pacing

Voice synchronization

Scene diversity

Director score

CU-assisted smoothness fine-tuning loops
