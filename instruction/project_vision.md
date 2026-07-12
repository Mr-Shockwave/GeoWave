# GeoStory Agent

Version: MVP v1 Demo-Safe

Status: Phase 1

---

# Vision

GeoStory Agent is an autonomous AI cinematographer capable of researching, planning, producing, reviewing and refining Google Earth Studio animations from natural language requests.

Unlike traditional animation tools, GeoStory Agent does not merely automate rendering.

It understands geographical stories.

It researches locations.

It plans cinematography.

It operates Google Earth Studio through H Company's Computer Use Agent.

It evaluates its own work.

It improves until the quality satisfies predefined review rubrics.

The long-term goal is to become an AI Director capable of orchestrating multiple creative software including Google Earth Studio, Google Earth Pro, Google Maps, Premiere Pro, After Effects, Blender and future desktop creative applications.

---

# Design Philosophy

The repository follows four principles.

## 1. Artifact First

Every stage produces an explicit artifact.

No agent modifies another agent's internal reasoning.

Agents only consume artifacts and produce new artifacts.

This enables reproducibility, debugging and future replacement of individual agents.

---

## 2. Decision / Execution / Evaluation

Every task belongs to exactly one category.

Decision

Execution

Evaluation

Decision agents never directly manipulate software.

Execution agents never make creative decisions.

Evaluation agents never perform execution.

---

## 3. Human Replaceable

Every automatic step must support:

Auto mode

Human review mode

Manual editing

Demo mode must never depend on flaky live execution alone.

---

## 4. Continuous Improvement

The system accumulates:

Project memory

Global guideline updates

User preferences

Each layer is isolated.

Phase 1 may scaffold memory; live learning is not required for Demo Done.

---

# Core Sponsors

## H Company

Responsible for desktop interaction.

It controls browser applications and desktop applications through Computer Use.

Phase 1 judging responsibilities:

- operating Google Earth Studio on a warm session
- importing KMZ
- opening / playing prepared or generated projects
- saving when required

Phase 2 responsibilities:

- full keyframe authorship from plans
- smoothness fine-tuning in the UI
- cold-session reliability

H Company never determines cinematic language.

It only executes.

---

## NVIDIA NemoClaw

Responsible for validation.

Phase 1 requires a **real** integration with the upstream project:

https://github.com/NVIDIA/NemoClaw

Every irreversible action passes through validation.

Examples:

Generate project

Overwrite project

Import into Earth Studio

Render

Export

Delete

Network access

Auto Approval enables policy-based approval (demo allowlist for judging).

Manual mode pauses for user confirmation.

---

## Gradium

Phase 2 only.

Voice interaction.

Live modification.

Interactive directing.

---

# Phase 1 Goal

Ship a demo-safe judging experience (~1:30) that is still cool and useful.

Input:

Locked golden scenarios

Primary: Hurricane Milton (or chosen primary event)

Backup: Yosemite wingsuit Clouds Rest → Tunnel View (KMZ without altitude)

Optional lab: natural language / arbitrary KMZ

Output:

Cool final MP4 (pre-rendered golden allowed in Demo mode)

Visible artifact spine

H Company KMZ import beat

NemoClaw approval beat

Optional Product mode: Research + KMZ + Camera Plan brief

---

# Non Goals (Phase 1)

Phase 1 intentionally excludes or defers:

Open-world exact disaster-footprint geolocation as a hard requirement

Full CU keyframe artistry and smoothness fine-tuning as the quality path

Hard score ≥90 deadlock before export

Cold Google login + cold render as the only judging path

Premiere

After Effects

Blender

Automatic music generation

Narration generation

Complex storyboard generation

Multi-scene documentaries

Gradium voice directing

These belong to Phase 2 (or later).

---

# Success Criteria

## Demo Done

Judges see:

Research / plan artifacts (live preferred)

H Company import KMZ and Earth Studio motion

NemoClaw validation

Cool final animation

Without requiring perfect open-world autonomy.

## Lab Done

Compiler → CU apply attempted with measurable success rate.

## Product Done

Human-usable geographic cinematography brief export.
