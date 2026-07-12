# Tool Specifications

Version: Phase 1 Demo-Safe

---

# Philosophy

Tools execute.

Agents think.

---

# H Company Desktop

Purpose

Desktop interaction via Computer Use.

Phase 1 Demo capabilities

Mouse

Keyboard

Browser

Google Earth Studio warm session

KMZ import (required judging beat)

Open / play / scrub

Save

Optional render start

Phase 1 Lab stretch

Apply keyframes.json through the Earth Studio UI

Limitations

No planning

No artistic reasoning

Not the owner of research accuracy

Not the primary smoothness strategy

---

# Keyframe Compiler

Purpose

Deterministic translation:

camera_plan + route → keyframes.json

Must handle KMZ paths without altitude (Yosemite backup).

Altitude inference uses guidelines + terrain heuristics / elevation lookups when available.

Phase 1: schema required; implementation attempted.

---

# Google Search

Purpose

Location verification.

Output

Research evidence.

---

# Google Maps

Purpose

Coordinates

Route verification

Distance

Heading

POI

Optional elevation assists when available

---

# Google Earth Studio

Purpose

Animation production.

Supported Functions

Zoom

Point To Point

Orbit

Follow Trail

Camera Target

Special Attributes

Keyframes

Easing

Render

Export

---

# Google Earth Pro

Purpose

Manual exploration.

Optional data source.

---

# Filesystem

Purpose

Versioned storage.

No overwrite.

Only new versions.

Golden scenario assets live under versioned project / assets paths.

---

# KMZ Parser

Purpose

Import trails.

Export routes.

Validate geometry.

Must accept missing altitude / elevation.

---

# Video Parser

Purpose

Review rendered animation.

Extract

Frames

Motion

Scene boundaries

---

# NemoClaw

Purpose

Validation.

Implementation

https://github.com/NVIDIA/NemoClaw

Every irreversible action

↓

Validation

↓

Approve

↓

Continue

or

Reject

↓

Retry / escalate

Phase 1 Demo: allowlist Auto Approval policy for judging.

Phase 1 requires real integration (main sponsor), not a stub-only story.

---

# Logger

Purpose

Every action

Every tool call

Every retry

Every approval

Persistent.
