# Drot (Working Title)

## 0. Terminology

**drot** *(noun / verb)*
A minimal act of drawing used to capture thought in motion; a structured mark made before language or interpretation.

* As a **noun**: a drot is an atomic unit of gesture
* As a **verb**: to drot is to record intent through motion

In this system:

* A *sample* is a raw measurement
* A *drot* is a meaningful, time‑ordered unit of captured gesture

This terminology is used throughout the document.

---

## 1. Purpose & Vision

This project is a **minimal, high‑performance sketchpad application** designed to act as both:

1. A *frictionless surface for thinking* (quick diagrams, sketches, ideation)
2. A *live data capture and inference environment* for experimenting with ML and structural representations

The application intentionally starts as **less than MS Paint**:

* No tools
* No palettes
* No menus
* Just a window and a cursor

with these hidden from view, but planned in the long term and added to the background. there will be lots of key commands

The long‑term intent is  a drawing app, and a **research and demonstration platform** for:

* Real‑time inference on human input
* Structural representations (graphs, curves, trajectories)
* Extremely fast feedback loops
* A concrete, end‑to‑end example application powered by a graph‑centric backend (e.g. Groggy)

This document defines the **baseline system architecture**, **data model**, and **execution loop**, with scalability as a first‑class constraint.

---

## 2. Core Design Constraints

### 2.1 UX Constraints

* Instant startup
* Zero configuration
* No mode switching
* Press → draw → release
* Smooth, paper‑like feel
* Mouse, trackpad, or stylus compatible

### 2.2 Performance Constraints

* Sub‑frame latency for input capture
* Incremental processing (no batch waits)
* Avoid unnecessary allocations
* Designed for real‑time inference hooks

### 2.3 Architectural Constraints

* **Python UI layer** (fast iteration, portability)
* **Rust‑backed compute layer** (via Python bindings via Groggy)
* No hard dependency on network or services
* Single‑process, single‑window baseline
* Scales from toy to research‑grade without redesign

### 2.4 ML / Data Constraints

* Data must be ML‑ready *by construction*
* Avoid pixel‑only representations when possible
* Preserve temporal order
* Preserve geometry and direction
* Support multiple derived views (graph, curves (and auto bezier curving), stats via groggy algorithms)
* Extremely fine and augmented detail

---

## 3. Conceptual Model

The sketchpad is treated as a **continuous signal generator**, not a bitmap editor.

At the lowest level, the system records **drots**, composed of:

* Time
* Position (x, y)
* Velocity
* Direction
* Pressure (if available)

From this, higher‑order representations are derived as graphs:

* Stroke segments
* Curves / splines
* Simplified paths
* Feature vectors for inference

Nothing is discarded unless explicitly down‑sampled.

---

## 4. Data Representation Layers

### 4.1 Raw Input Layer

```text
Drot Sample:
{
  t: timestamp,
  x: float,
  y: float,
  dx: float,
  dy: float,
  speed: float,
}
```

Captured at pointer‑event frequency.

---

### 4.2 Stroke Layer

A drot sequence is a **time‑ordered sequence of drots** between press and release.

```text
Stroke = [Sample₀, Sample₁, ..., Sampleₙ]
```

---

### 4.3 Curve / Geometry Layer

Derived representations:

* Polyline
* Bezier / spline fit
* Simplified curve (RDP or similar)

Used for:

* Visual smoothing
* Feature extraction
* Structural analysis

---

### 4.4 Graph Layer (Structural View)

Each stroke can be viewed as a graph:

* Nodes = sampled points or keypoints
* Edges = temporal adjacency or geometric relations

```text
Node:
  id
  x, y
  t

Edge:
  src → dst
  weight = distance | time | curvature
```

This is the **bridge to Groggy** (or similar systems).

---

## 5. System Architecture

```text
┌─────────────────────────┐
│        UI Layer         │  (Python)
│  - Window               │
│  - Canvas               │
│  - Event Capture        │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Input Processing      │
│  - Sample buffering     │
│  - Velocity calc        │
│  - Stroke segmentation  │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│ Representation Layer    │
│  - Curve fitting        │
│  - Graph construction   │
│  - Feature extraction   │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Inference / Analysis   │
│  - (Groggy placeholder) │
│  - Real‑time feedback   │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Rendering Layer       │
│  - Smoothed strokes     │
│  - Overlays (optional)  │
└─────────────────────────┘
```

---

## 6. Execution Model

### 6.1 Event‑Driven Core Loop

* UI emits pointer events
* Events are converted to samples
* Samples update the active stroke
* Derived structures are updated incrementally
* Rendering updates continuously

No blocking operations in the UI thread.

---

## 7. High‑Level Pseudocode

```python
initialize_window()
initialize_drot_state()

while application_running:
    event = poll_input_event()

    if event.type == POINTER_DOWN:
        start_new_stroke(event)

    elif event.type == POINTER_MOVE:
        drot = record_drot(event)
        update_stroke(sample)
        update_curves()
        update_graph()
        run_inference_if_needed()

    elif event.type == POINTER_UP:
        finalize_stroke()

    render()
```

---

## 8. Main Algorithm (Granular)

### 8.1 Sampling

```python
sample = {
    t: now(),
    x: event.x,
    y: event.y,
}
sample.dx, sample.dy = diff(previous_sample)
sample.speed = norm(dx, dy)
```

---

### 8.2 Stroke Update

```python
current_drot_sequence.append(drot)
```

---

### 8.3 Curve Smoothing (Incremental)

* Use rolling window
* Avoid recomputing full fit
* Update control points locally

---

### 8.4 Graph Construction (Incremental)

```python
node_id = add_node(drot)
add_edge(prev_node_id, node_id)
```

Optional:

* Curvature edges
* Long‑range geometric edges

---

### 8.5 Inference Hook (Placeholder)

```python
def run_analysis(graph, features):
    # Placeholder for Groggy algorithms
    pass
```

---

## 9. Rendering Strategy

* Draw smoothed curves, not raw points
* Double buffering if needed
* Decouple rendering resolution from sampling resolution

---

## 10. Scaling Roadmap (Not Implemented Yet)

* Multiple layers / pages
* Tool system (still invisible by default)
* Model‑driven suggestions
* Gesture recognition
* Replay / time travel
* Export to datasets

---

## 11. Guiding Principle

> Treat drawing as data first, pixels second.

This sketchpad is a **sensor**, not a paintbrush.

---

*This document is the foundation. Future iterations will extend this directory with implementation files, experiments, and design notes.*

