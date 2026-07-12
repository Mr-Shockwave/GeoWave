# Artifact Specifications

Version: Phase 1 Demo-Safe

---

# Philosophy

Artifacts are the language between agents.

Agents NEVER communicate through hidden context.

Agents communicate ONLY through artifacts.

Every artifact is:

- versioned
- immutable
- reproducible
- independently reviewable

If an artifact changes

↓

create a new version.

---

# Artifact Lifecycle

Created

↓

Reviewed

↓

Approved

↓

Consumed

↓

Archived

Demo mode may load golden artifacts directly into Consumed-ready state for speed.

---

# Standard Metadata

Every artifact contains

id

project_id

parent_version

created_by

created_at

version

status

confidence

review_score

dependencies

scenario_id

mode

---

# Artifact Types

## 1 Research Report

Output

research.md

Purpose

Summarize all geographical information.

Contains

Location

Coordinates

Sources

Confidence

Suggested viewpoints

Known landmarks

Possible camera targets

Potential route

---

## 2 Route

route.json

route.kml

route.kmz

Contains

Ordered points

Distance

Heading

Elevation (optional; may be null)

Estimated animation duration

Imported source

Confidence

Yosemite backup may ship elevation-null KMZ.

---

## 3 Camera Plan

camera_plan.yaml

Contains

Shot list

Transitions

Timing

Functions

Altitude

Heading

Pitch

Roll

Target

Ease

Expected result

---

## 4 Keyframes

keyframes.json

Contains

Sampled camera samples over time

Altitude (inferred if needed)

Heading

Pitch

Roll

Target

Easing targets

Compiler version

Source camera_plan version

Source route version

---

## 5 Earth Studio Project

Contains

Project path

ESP file

Timeline version

Import log

Execution log

CU mode used (demo_import_play / lab_apply_keyframes)

---

## 6 Timeline Review

timeline_review.json

Contains

Overall score

Individual rubric scores

Detected problems

Improvement suggestions

Retry recommendation

gate_mode (demo_present / lab_soft / lab_hard_future)

---

## 7 Video Review

video_review.json

Contains

Final score

Visual stability

Target visibility

Smoothness

Overall quality

source (live_render / golden_mp4)

---

## 8 Render

Rendered MP4

Preview GIF

Thumbnail

Metadata

Golden MP4 path allowed as Demo present artifact

---

## 9 Project Log

Every action executed.

Every NemoClaw decision.

Every CU action attempted.

Never deleted.

---

## 10 Product Brief (optional Phase 1)

brief_pack.zip or folder

Contains

research.md

route.kmz

camera_plan.yaml

README for human Earth Studio operators

---

# Artifact Rules

Every downstream artifact references upstream artifacts.

Example

camera_plan

depends on

research

+

route

keyframes

depends on

camera_plan

+

route

Timeline Review

depends on

camera_plan

+

keyframes and/or earthstudio_project

No artifact directly edits another artifact.
