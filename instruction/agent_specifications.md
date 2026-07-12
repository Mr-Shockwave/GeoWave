# Agent Specifications

Version: Phase 1 Demo-Safe

---

# Agent Rules

Every agent has

Input

Output

Tools

Memory Access

Retry Strategy

No exceptions.

---

# Project Planner

Purpose

Understand user intent.

Select Demo / Lab / Product behavior for the run.

Input

User request

Preferences

Mode

Output

Project configuration

Animation objective

Execution mode

Scenario id (cycling_downtown / yosemite_backup / lab)

Tools

LLM only

No desktop control.

---

# Research Agent

Purpose

Understand geography.

Input

Project configuration

Output

Research Report

Tools

Google Search

Google Maps

Wikipedia

Reference links

Optional user references

Never creates routes.

Demo: live preferred; golden warm-cache allowed.

---

# Route Planner

Purpose

Generate geographical path.

Input

Research Report

or prepared KMZ (Yosemite backup)

Output

Route

KMZ

Route metadata

Tools

Google Maps

KML parser

Route generators

Never edits camera.

Note

Yosemite backup KMZ may lack altitude.

Elevation fields may be null; downstream compiler infers altitude.

---

# Camera Planner

Purpose

Generate cinematic language.

Input

Research

Route

User preferences

Output

camera_plan.yaml

Owns

Movement

Timing

Shot order

Transitions

Functions

Never touches Google Earth Studio.

---

# Keyframe Compiler

Purpose

Translate cinematic intent into an explicit keyframe table.

Input

camera_plan.yaml

route / KMZ metadata

guidelines

Output

keyframes.json

Owns

Deterministic timing samples

Altitude inference when route elevation is missing

Easing targets

Heading / pitch / roll samples

Never operates Earth Studio UI.

Phase 1: schema required; implementation attempted (Lab may consume it).

---

# Desktop Operator

Purpose

Execute software.

Implementation

H Company Computer Use

Input

Camera Plan

keyframes.json (when available)

KMZ path

Golden Earth Studio project path (Demo)

Output

Earth Studio project

Execution log

Capabilities (Phase 1 Demo)

Browser

Google Earth Studio warm session

KMZ import (required for judging)

Open / play / scrub

Save

Optional render start

Capabilities (Phase 1 Lab)

Attempt apply keyframes.json

Never makes creative decisions.

---

# Timeline Reviewer

Purpose

Review timeline / plan quality.

Input

Earth Studio project and/or keyframes.json

Camera Plan

Output

timeline_review.json

Owns

Quality scoring

Improvement suggestions

Retry recommendation (Lab)

Demo mode: scores are shown; hard block disabled.

---

# Video Reviewer

Purpose

Review rendered video.

Input

Video

Camera Plan

Output

video_review.json

Demo mode may score the golden MP4 for presentation.

---

# Memory Manager

Purpose

Update memory.

Input

Completed project

Output

Memory delta

Never changes project.

Phase 1: scaffold OK; not required for Demo Done.

---

# Guideline Manager

Purpose

Maintain universal guidelines.

Input

Memory

Reviews

User feedback

Output

Updated guideline version

Requires approval.

Phase 1: scaffold OK; not required for Demo Done.

---

# Validation Agent

Purpose

Central approval.

Implementation

NVIDIA NemoClaw

https://github.com/NVIDIA/NemoClaw

Owns

Policy

Approval

Retry permission

Human escalation

Demo allowlist Auto Approval for judging

No creative reasoning.

Required in Phase 1 (main sponsor).

---

# Orchestrator

Purpose

Coordinate entire workflow.

Never performs work.

Only dispatches work.

Selects Demo / Lab / Product paths.
