# Guideline System

Version: Phase 1 Demo-Safe

---

# Philosophy

Memory stores experience.

Guidelines store policy.

They are separate.

---

# Guideline Layers

Universal Guidelines

↓

User Preferences

↓

Project Overrides

Priority

Project

>

User

>

Universal

---

# Universal Guidelines

Examples

Never generate abrupt camera movement.

Avoid unnecessary altitude changes.

Avoid excessive spinning.

Prefer smooth easing.

Keep target visible.

Never hide the main landmark.

Minimize sudden heading changes.

Avoid camera clipping.

Avoid excessive zoom speed.

When KMZ lacks altitude, infer conservative clearances above terrain; do not claim survey precision.

---

# User Preferences

Examples

Long cinematic shots

Fast travel style

High altitude

Aggressive zoom

Low orbit

Frequent rotations

Drone style

Satellite style

News style

Documentary style

Wingsuit / descent style

---

# Project Overrides

Examples

"Only use Orbit"

"Use Follow Trail"

"No Zoom"

"15 second animation"

"Demo mode: present golden MP4"

These override every other preference.

---

# Updating Guidelines

Guidelines are NEVER automatically edited.

Memory proposes changes.

Guideline Manager reviews.

Human approval required.

Phase 1 may ship read-only guidelines; live update loop is not required for Demo Done.

---

# Guideline Categories

Camera

Movement

Transitions

Altitude

Timing

Rendering

Review

Memory

Safety

Performance

Demo policy

---

# AI Constraints

Maximum retries (Lab)

3

Maximum render retries

2

Maximum review loops (Lab)

3

Maximum planning loops (Lab)

3

Demo mode

Do not exhaust retries during judging.

---

# Cost Protection

The system tracks

LLM usage

Desktop operations

Rendering count

Estimated cost

If estimated cost exceeds threshold

↓

Human approval required

Demo allowlist should pre-approve expected judging actions to avoid mid-run stalls.

---

# Phase 2

Adaptive guidelines

Project templates

Organization guidelines

Shared guideline libraries

Hard autonomy thresholds when CU reliability is earned
