# Artifact Specifications

Version: Phase 1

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

Elevation

Estimated animation duration

Imported source

Confidence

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

## 4 Earth Studio Project

Contains

Project path

ESP file

Timeline version

Import log

Execution log

---

## 5 Timeline Review

timeline_review.json

Contains

Overall score

Individual rubric scores

Detected problems

Improvement suggestions

Retry recommendation

---

## 6 Video Review

video_review.json

Contains

Final score

Visual stability

Target visibility

Smoothness

Overall quality

---

## 7 Render

Rendered MP4

Preview GIF

Thumbnail

Metadata

---

## 8 Project Log

Every action executed.

Never deleted.

---

# Artifact Rules

Every downstream artifact references upstream artifacts.

Example

camera_plan

depends on

research

+

route

Timeline Review

depends on

camera_plan

+

earthstudio_project

No artifact directly edits another artifact.