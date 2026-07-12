# Frontend Specification

Version: Phase 1 Demo-Safe

---

# Philosophy

The frontend visualizes execution.

It is NOT the intelligence.

Phase 1 keeps a cool, structured UI so judges can follow the spine in ~1:30 without reading a terminal.

If the timebox slips after Demo CU + NemoClaw are solid, cut Settings depth first — do not cut Project live status.

---

# Pages

Project

Review

Settings

---

# Project Page

Displays

User request / scenario

Mode badge: Demo / Lab / Product

Current stage

Artifacts

Execution log

Current scores

Timeline progress

H Company status

NemoClaw approval status

Buttons

Run golden primary

Run Yosemite backup

Pause

Resume

Cancel

Export brief (Product)

---

# Review Page

Displays

Timeline score

Video score

Individual rubric scores

Retry history (Lab)

Detected issues

Suggested improvements

Approval state (NemoClaw)

Soft-gate / Demo present indicator

---

# Settings Page

Contains

Mode: Demo / Lab / Product

Auto Approval

NemoClaw policy profile (demo allowlist vs strict)

Retry limits

Rendering settings

Camera preferences (lightweight)

Guideline viewer (read-only OK)

Memory viewer optional

Cut advanced editors if under time pressure.

---

# Artifact Viewer

Every artifact can be opened.

Examples

Research

Route / KMZ

Camera Plan

keyframes.json

Review

Logs

Golden MP4

---

# Live Status

Shows

Current state

Running agent

Current tool

Progress

Estimated completion

CU action currently attempted (e.g. Import KMZ)

Last NemoClaw decision

---

# Review Visualization

Example

Target Visibility

95

█████████░

Motion

90

█████████░

Composition

88

████████░░

Overall

92

PASS (Lab) / PRESENT (Demo)

---

# Auto Approval Indicator

Green

Enabled / allowlisted approve

Blue

Waiting Review

Red

Paused / rejected

---

# Visual Direction (Phase 1)

One clear composition for the Project page

Brand / product name readable as a hero signal on first load

Artifact stream + live stage as the main visual anchor

Avoid dashboard clutter: no stat-strip overload in the first viewport

Motion: stage transitions, artifact appear, approval flash (2–3 intentional motions)

---

# Phase 2

Voice control

Storyboard timeline

Interactive editing

Director dashboard

Multi-project management
