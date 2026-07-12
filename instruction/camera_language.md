# Camera Language

Version: Phase 1 Demo-Safe

---

# Philosophy

The Camera Planner is NOT generating Earth Studio UI keyframes.

It is generating cinematic intent.

The Keyframe Compiler turns intent into keyframes.json.

Desktop execution applies intent / keyframes into Earth Studio.

---

# Supported Movements

## Zoom

Purpose

Reveal

Approach

Departure

Use when

Introducing

Ending

Changing scale

Avoid

Repeated zooms

Tiny targets

---

## Orbit

Purpose

Show geometry

Buildings

Mountains

Landmarks

Use

Slow movement

Constant altitude

Avoid

Large cities

Long duration

---

## Point-to-Point

Purpose

Travel

Comparison

Story progression

Use

Multiple landmarks

Historical events

---

## Follow Trail

Purpose

Walking

Driving

Flight

Hiking

River

Race

Trail explanation

Wingsuit / descent paths

Requires

Valid KML/KMZ path geometry

Altitude on the KMZ is optional in Phase 1.

If elevation is missing (Yosemite backup):

↓

Keyframe Compiler infers altitude from guidelines + terrain heuristics

---

# Shot Structure

Every shot contains

Shot ID

Movement

Duration

Target

Altitude

Heading

Pitch

Roll

Transition

Expected Goal

Review Target

---

# Default Shot Length

Recommended

5–10 seconds

Exception

Travel shots

10–20 seconds

Overview shots

3–6 seconds

Judging total runtime should fit the cool final MP4 (typically under ~60–75s of picture for a 1:30 talk track).

---

# Transition Rules

Prefer

Ease In

Ease Out

Cross movement continuity

Avoid

Instant rotation

Altitude jumps

Heading jumps

Large roll changes

---

# Camera Principles

Always reveal before detail.

Move with intention.

Never move without purpose.

Every movement answers

Why?

---

# Phase 1 Scenario Notes

Primary golden scenario

Use prepared camera_plan that matches the cool MP4.

Yosemite backup

Follow Trail from Clouds Rest toward Tunnel View

No path altitude in KMZ

Emphasize descent / valley reveal without claiming survey-grade elevations

---

# Phase 2

Storyboards

Multi-scene planning

Camera rhythm

Director mode

CU-assisted smoothness fine-tuning

Hard autonomy quality loops
