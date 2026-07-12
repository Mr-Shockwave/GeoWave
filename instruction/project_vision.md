# GeoStory Agent

Version: MVP v1 Demo-Safe

Status: Phase 1 / Phase 1a

Authority: see `00_index.md`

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

Sponsors are **adapters behind ports we own**. See `sponsor_coupling.md`.

## H Company

Responsible for desktop interaction.

It controls browser applications and desktop applications through Computer Use.

Phase 1 / 1a responsibilities:

- operating Google Earth Studio (warm session for judging)
- importing KMZ
- writing / updating keyframes from Layer-A semantic ops
- saving the editable Studio project (ESP)
- optional render when reliable

H Company never determines cinematic language.

It only executes behind `DesktopExecutor` (live adapter or `MockExecutor` for CI / backup).

---

## NVIDIA NemoClaw

Responsible for validation of irreversible actions.

https://github.com/NVIDIA/NemoClaw

**Both paths are first-class:**

1. **Local allowlist gate** — always available for Demo Done and dry-run
2. **NemoClaw adapter** — integrate when possible; same `ValidationPort` interface

Every irreversible action passes through validation (local and/or NemoClaw).

Examples:

Generate / overwrite project

Import into Earth Studio

Render

Export

Delete

Network access

Auto Approval enables policy-based approval (demo allowlist for judging).

Manual mode pauses for user confirmation.

Talk track names NemoClaw; demo reliability must not require it live.

---

## Gradium

Phase 2 only.

Voice interaction.

Live modification.

Interactive directing.

---

# Phase 1 Goal

Ship a demo-safe judging experience that is still cool and useful (~1:30–2:00).

Input:

Locked golden scenarios

Primary: Cycling downtown — Picnic Lookout → Arguello & Geary (`cycling_downtown`)

Backup: Yosemite wingsuit Clouds Rest → Tunnel View (`yosemite_backup`)

Optional lab: natural language / arbitrary KMZ

Interactive modifications after first cut, e.g. “zoom faster in this section”

Output (priority):

1. **Google Earth Studio project (ESP)** — primary, user-editable keyframes (mandatory)
2. **Cool MP4** — important; pre-rendered golden allowed in Demo mode; live render is a bonus
3. Visible artifact spine (research, route, elevation profile, camera plan, reviews)
4. H Company Studio beat (KMZ import + keyframe apply when possible)
5. Validation beat (local allowlist and/or NemoClaw)

Terrain elevation sampling (MapLibre-compatible DEM / equivalent) constrains camera altitude before keyframes are applied.

Agent modifications patch a time window and blend forward so the remaining path reconnects smoothly.

Optional Product mode: Research + KMZ + Camera Plan brief even without perfect CU.

---

# Non Goals (Phase 1)

Phase 1 intentionally excludes or defers:

Open-world exact disaster-footprint geolocation as a hard requirement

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

Research / plan / elevation artifacts (live preferred; golden OK)

H Company operating Earth Studio (KMZ import; keyframes when possible)

Editable ESP as the primary deliverable

Cool final animation (golden MP4 allowed)

Validation gate (local allowlist and/or NemoClaw)

Optional: one interactive modification + smooth blend

Without requiring perfect open-world autonomy.

## Lab Done

Compiler → CU keyframe apply attempted with measurable success rate.

Terrain constraint rejects illegal skim in unit test.

## Product Done

Human-usable geographic cinematography brief export.
