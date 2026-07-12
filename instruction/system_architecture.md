# System Architecture

Version: Phase 1 MVP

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
Desktop Operator (H Company)
    │
Timeline Reviewer
    │
Desktop Operator
    │
Timeline Reviewer
    │
...
    │
Render
    │
Video Reviewer
    │
Memory Update
```

---

# Three System Layers

The project follows three logical layers.

## Layer 1 — Decision

Responsible for reasoning.

Examples:

- understanding user intent
- researching locations
- deciding camera language
- planning route
- generating animation plan

Decision agents NEVER operate software.

---

## Layer 2 — Execution

Responsible for operating software.

Examples:

- browser interaction
- Google Maps
- Google Earth Studio
- Google Earth Pro
- importing KML/KMZ
- moving keyframes
- rendering

Execution agents NEVER decide artistic direction.

Execution is primarily handled by H Company Computer Use Agent.

---

## Layer 3 — Evaluation

Responsible for quality assurance.

Examples:

- timeline inspection
- camera smoothness
- target visibility
- motion score
- retry recommendation

Evaluation never performs software operations.

---

# Main Components

## Orchestrator

Brain of the project.

Responsibilities:

- manage execution order
- maintain project state
- dispatch artifacts
- retry failed stages
- coordinate review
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

---

## Execution Agent

Desktop Operator

Implemented through H Company Computer Use.

Capabilities:

- Browser control
- Google Earth Studio
- Google Maps
- Google Earth Pro
- File operations
- Rendering

---

## Evaluation Agents

Timeline Reviewer

Video Reviewer

Memory Manager

Guideline Manager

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

Export render

Auto Approval

Policy checks

---

## Gradium

Phase 2.

Voice interaction only.

---

# Retry Loop

Every execution stage follows the same lifecycle.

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

Retry

↓

Evaluation

↓

...

↓

Max Retry

↓

Human Review
```

---

# Retry Policy

Default maximum retries:

3

After 3 failures

↓

Human review

or

Project stop

---

# Human Modes

Auto Approval

Default

Review score determines continuation.

Manual Review

Human approval required after each completed stage.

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

Google Earth Studio

Google Maps

Google Earth Pro

Phase 2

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

Everything in the repository follows this rule.