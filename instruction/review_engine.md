# Review Engine

Version: Phase 1

---

# Philosophy

Rendering is expensive.

Poor animations should never be rendered.

The system therefore contains two review stages.

Timeline Review
↓

Render
↓

Video Review

Timeline Review is considered the primary review stage.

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

Example

Visibility

94

Motion

90

Composition

88

Cinematic

95

Story

91

Technical

97

Overall

92.8

---

# Pass Threshold

Default

90

Below

↓

Retry

---

# Retry Threshold

80–89

↓

Modify Camera Plan

↓

Rebuild Timeline

↓

Review Again

Below

80

↓

Major Planning Revision

---

# Retry Limit

Maximum

3

If exceeded

↓

Human Review

or

Stop

---

# Timeline Review

Timeline Review examines

NOT

rendered pixels.

Instead it evaluates

Timeline

Keyframes

Camera path

Movement parameters

Expected output

---

# Video Review

Video Review confirms

Rendered output

Frame stability

Unexpected artifacts

Visual correctness

Render success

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

Default

Enabled

If

Overall Score ≥ 90

↓

Continue

Else

↓

Retry

---

# Future Review

Phase 2

Semantic story review

Emotion

Pacing

Voice synchronization

Scene diversity

Director score