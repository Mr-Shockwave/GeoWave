# System Architecture

Version: Phase 1 Demo-Safe MVP

---

# Overview

GeoStory Agent is organized as an artifact-driven autonomous AI production pipeline.

Every stage consumes artifacts produced by previous stages and outputs new artifacts.

Agents never directly modify another agent's work.

The entire workflow is coordinated by a central Orchestrator.

```
User
    │
    ▼
Project Planner
    │
Research Agent
    │
Route Planner
    │
Camera Planner
    │
Keyframe Compiler
    │
Desktop Operator (H Company)
    │
Timeline Reviewer
    │
(Lab retry loop optional)
    │
Render / Present MP4
    │
Video Reviewer
    │
Memory Update (scaffold)
```

NemoClaw validation is invoked by the Orchestrator on irreversible actions.

---

# Three System Layers

## Layer 1 — Decision

Responsible for reasoning.

Examples:

- understanding user intent
- researching locations
- deciding camera language
- planning route
- generating animation plan
- compiling keyframe tables (deterministic)

Decision agents NEVER operate software.

---

## Layer 2 — Execution

Responsible for operating software.

Examples:

- browser interaction
- Google Earth Studio
- importing KML/KMZ
- playing / scrubbing timeline
- saving projects
- rendering (when attempted)

Execution agents NEVER decide artistic direction.

Execution is primarily handled by H Company Computer Use Agent.

Phase 1 Demo mode keeps CU short and rehearsed.

---

## Layer 3 — Evaluation

Responsible for quality assurance.

Examples:

- timeline inspection
- camera smoothness expectations
- target visibility
- motion score
- retry recommendation

Evaluation never performs software operations.

---

# Phase 1 Modes

## Demo mode

Guaranteed judging path.

Golden artifacts + cool MP4 allowed.

CU: KMZ import + play on warm session.

NemoClaw: demo allowlist Auto Approval.

Soft review gates.

## Lab mode

Attempt compiler → CU keyframe apply.

Retries OK.

Failures do not block Demo Done.

## Product mode

If Demo Done early: export human brief

Research + KMZ + Camera Plan

CU optional.

---

# Main Components

## Orchestrator

Brain of the project.

Responsibilities:

- manage execution order
- maintain project state
- dispatch artifacts
- retry failed stages (Lab)
- coordinate review
- select Demo / Lab / Product behavior
- invoke NemoClaw validation

---

## Decision Agents

Project Planner

↓

Research Agent

↓

Route Planner

↓

Camera Planner

↓

Keyframe Compiler

---

## Execution Agent

Desktop Operator

Implemented through H Company Computer Use.

Phase 1 capabilities (Demo):

- Browser / Earth Studio focus
- KMZ import
- Open / play prepared or generated project
- Save
- Optional render start

Phase 1 Lab stretch:

- Apply keyframes.json via UI

---

## Evaluation Agents

Timeline Reviewer

Video Reviewer

Memory Manager (scaffold)

Guideline Manager (scaffold)

---

## Validation Agent

NVIDIA NemoClaw

https://github.com/NVIDIA/NemoClaw

Required in Phase 1 (main sponsor).

---

# Sponsor Responsibilities

## H Company

Owns ONLY software interaction.

Never decides:

- story
- camera language
- route

Only executes.

---

## NemoClaw

Responsible for validation.

Every irreversible action passes through validation.

Examples:

Generate project

Overwrite project

Delete project

Import KMZ

Export render

Auto Approval

Policy checks

Demo judging uses an allowlist policy so the run does not stall.

---

## Gradium

Phase 2.

Voice interaction only.

---

# Retry Loop

Lab / full autonomy path:

```
Decision
↓
Execution
↓
Evaluation
↓
Pass ?
↓
Yes → Continue
No
↓
Retry (best-of / revise plan)
↓
Max Retry
↓
Human Review or present best artifact
```

Demo mode:

Do not deadlock on score thresholds.

Prefer presenting the cool golden MP4.

---

# Retry Policy

Default maximum retries (Lab):

3

After budget exhausted:

↓

Present best artifact

or

Human review

Demo mode does not require exhausting retries on stage.

---

# Human Modes

Auto Approval

Default for Demo (allowlisted)

Review scores inform presentation; they do not hard-block Demo Done.

Manual Review

Human approval required after selected stages.

---

# Artifact Flow

Every stage outputs immutable artifacts.

Artifacts become the input of downstream agents.

No downstream agent edits upstream artifacts.

If changes are required

↓

Generate a new artifact version.

---

# Phase Separation

Phase 1

Google Earth Studio (narrow CU)

Google Maps / Search (Decision)

Golden scenarios + soft gates

Real NemoClaw integration

Cool structured frontend

Phase 2

Open-world exact geolocation rigor

Full CU keyframing + smoothness fine-tuning

Hard autonomous quality gates

Cold-session reliability

Premiere

After Effects

Blender

Voice

Storyboarding

Director Mode

---

# Guiding Principle

Reason

↓

Execute

↓

Evaluate

↓

Improve

Demo mode adds:

Guarantee the show

↓

Then push Lab reliability
