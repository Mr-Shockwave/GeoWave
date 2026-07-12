# GeoStory Agent

Version: MVP v1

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

The project should never depend on autonomous execution.

---

## 4. Continuous Improvement

The system continuously accumulates:

Project memory

Global guideline updates

User preferences

Each layer is isolated.

---

# Core Sponsors

## H Company

Responsible for desktop interaction.

It controls browser applications and desktop applications through Computer Use.

Responsibilities include:

- operating Google Earth Studio

- importing KMZ

- modifying keyframes

- exporting projects

- rendering

- operating browser pages

H Company never determines cinematic language.

It only executes.

---

## NVIDIA NemoClaw

Responsible for validation.

Every irreversible action passes through validation.

Examples:

Generate route

Overwrite project

Render

Export

Delete

Network access

Auto Approval enables policy-based approval.

Manual mode pauses for user confirmation.

---

## Gradium

Phase 2 only.

Voice interaction.

Live modification.

Interactive directing.

---

# Phase 1 Goal

Input:

Natural language location request

or

Multiple locations

or

KML/KMZ trail

Optional:

Desired animation duration

Desired camera functions

Reference videos

Reference articles

Images

Interactive modifications after first cut, e.g. “zoom faster in this section”

Output:

Google Earth Studio project (primary — user-editable keyframes)

or

Automatically rendered animation

depending on approval mode.

Terrain elevation sampling (MapLibre-compatible DEM / equivalent) constrains camera altitude before keyframes are applied.

Agent modifications patch a time window and blend forward so the remaining path reconnects smoothly.

---

# Non Goals

Phase 1 intentionally excludes:

Premiere

After Effects

Blender

Automatic music generation

Narration generation

Complex storyboard generation

Multi-scene documentaries

These belong to later phases.

---

# Success Criteria

The MVP succeeds if it can autonomously:

Research

↓

Generate route

↓

Generate camera plan

↓

Operate Google Earth Studio

↓

Review timeline

↓

Iterate

↓

Produce a smooth animation

without manual software operation.