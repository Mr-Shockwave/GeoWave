# Agent Specifications

Version: Phase 1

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

Input

User request

Preferences

Output

Project configuration

Animation objective

Execution mode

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

---

# Route Planner

Purpose

Generate geographical path.

Input

Research Report

Output

Route

KMZ

Route metadata

Tools

Google Maps

KML parser

Route generators

Never edits camera.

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

# Desktop Operator

Purpose

Execute software.

Implementation

H Company Computer Use

Input

Camera Plan

Output

Earth Studio project

Execution log

Capabilities

Browser

Google Earth Studio

Google Maps

Google Earth Pro

Filesystem

Rendering

Never makes creative decisions.

---

# Timeline Reviewer

Purpose

Review timeline.

Input

Earth Studio project

Camera Plan

Output

timeline_review.json

Owns

Quality scoring

Improvement suggestions

Retry decision

---

# Video Reviewer

Purpose

Review rendered video.

Input

Video

Camera Plan

Output

video_review.json

---

# Memory Manager

Purpose

Update memory.

Input

Completed project

Output

Memory delta

Never changes project.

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

---

# Validation Agent

Purpose

Central approval.

Implementation

NVIDIA NemoClaw

Owns

Policy

Approval

Retry permission

Human escalation

No creative reasoning.

---

# Orchestrator

Purpose

Coordinate entire workflow.

Never performs work.

Only dispatches work.