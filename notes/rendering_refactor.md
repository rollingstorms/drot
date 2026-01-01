# Drot Rendering Refactor & Hardware Acceleration Migration

Purpose: refactor Drot into a tactile instrument with near-zero perceived
latency, arbitrary edits (delete/move/modify any stroke), and a rendering
pipeline that uses available hardware (GPU when present, CPU-optimized
otherwise) while Groggy remains the authoritative raw store.

---

## Product Constraints

### Hard Requirements

- No O(n) undo/redo with session size.
- Arbitrary delete/undo/redo (not just last stroke) with minimal work.
- Millions of nodes possible in store; interactive view must stay fast.
- Hardware-aware: run great on CPU-only; opportunistically use GPU.
- Always project to pixels, but keep vector truth and allow re-projection.

### Performance Targets (Guiding Numbers)

- Pointer latency (pen -> pixel): < 16ms (ideally < 8ms).
- Undo/redo of single stroke: < 10-20ms typical.
- Delete selection (small): < 30ms typical.
- Smooth pan/zoom: 60 FPS in typical workloads.

---

## Truth Model: "Doc is Truth" + "Store is Truth"

Dual-truth system with strict separation:

### Document Truth (interactive truth)

- What the user currently sees and edits.
- Sequence of commands over stable IDs:
  - AddStroke, DeleteStroke, ModifyStroke, ReorderStroke, Clear, ...
- Owns: ordering (z), selection sets, visibility, tool modes, caches.

### Store Truth (raw truth)

- Groggy holds raw samples + metadata as the durable record.
- Canonical data for analysis, export, re-projection, replay.
- Store may lag behind doc (async), but converges.

Invariant: renderer must never depend on Groggy for frame-time work.

---

## Architecture (new system split)

1) Input capture (hot path)
- Captures raw pointer samples at device rate.
- Produces StrokeDraft continuously while drawing.
- Sends incremental updates to renderer without allocation spikes.

2) Document model + Commands (state engine)
- Document owns:
  - strokes: Dict[StrokeID, StrokeModel]
  - order: List[StrokeID] (z-order)
  - tombstones / visibility flags
  - selection: Set[StrokeID]
  - undo/redo stacks as Commands
- Commands are the only way to mutate doc state.

3) Renderer (projection engine)
- Converts doc objects to pixels.
- Supports layered caches so deletes/undo are O(1)/O(k).

4) Storage adapter (Groggy sync)
- Translates commands into store operations.
- Writes raw samples on stroke end; uses tombstones for deletes; flushes later.

---

## Rendering Strategy: Tiered Pipeline (CPU -> GPU)

### Tier 0: CPU-only, correctness-first, fast enough

Backend: Qt QGraphicsScene with per-stroke QGraphicsItem.
- Each stroke is a render item.
- Delete any stroke: remove one item.
- Undo delete: re-add item (preserve z-order).
- Modify stroke: update item geometry only.
- Coarse culling/composition "for free."

Holds up for thousands to tens of thousands of strokes.

### Tier 1: CPU-optimized caching (still Qt)

Add:
- Path caching (QPainterPath / polyline) per stroke.
- Precomputed bounds + spatial index for hit testing.
- Optional raster cache per stroke or per chunk.
- Dirty-region invalidation, not full scene churn.

### Tier 2: GPU scenegraph / tiled compositor

Move render core to:
- Qt Quick SceneGraph (QML) or OpenGL/Metal-backed renderer.
- Tile cache or texture atlas for stroke layers.
- Invalidate only impacted tiles on edits.

Key: Tier 2 is a backend swap, not a rewrite of doc/commands.

---

## Data Contracts

### StrokeModel (doc-level)

- id: StrokeID
- raw_points: list[(x,y,t,pressure,tilt...)] (authoritative for doc)
- style: color, width, brush, opacity, blend_mode
- smoothed_points: cached (optional)
- geom_cache: cached path / segments
- bbox: cached bounds

### Renderer API

- renderer.apply(command: Command)
- renderer.update_draft(points_delta) (during active stroke)
- renderer.commit_stroke(stroke_id) (on pen up)
- renderer.set_viewport(transform) (pan/zoom)
- Optional: renderer.set_backend("cpu"|"gpu")

### Store API (Groggy adapter)

- store.append_stroke_samples(stroke_id, raw_points, style/meta)
- store.tombstone(stroke_id) (fast)
- store.flush_deletes()
- store.snapshot_state() (optional checkpointing)

---

## Undo/Redo and Arbitrary Delete

Undo/redo must be command inversion, not "recompute drawing."
- Undo AddStroke -> DeleteStroke
- Undo DeleteStroke -> RestoreStroke (or AddStroke with same ID/z-index)
- Undo ModifyStroke -> restore previous geometry/style
- Undo ReorderStroke -> swap indices

Renderer work = apply command to one item, not redraw all items.

---

## Scaling to Millions of Nodes

You won’t keep millions of strokes/items on screen at once at full fidelity.

### Level-of-detail projection

- Store contains everything (millions).
- View projects only what matters for:
  - viewport
  - zoom level
  - active layers
  - time slice / filters

### Multi-resolution representation

- Far zoom: aggregated "stroke clusters" / simplified paths.
- Near zoom: full stroke geometry.

### Chunking

- Partition doc into regions (tiles / chunks / pages).
- Each chunk has its own item group or texture.
- Edits only touch local chunks.

---

## Migration Plan (phased, shippable)

### Phase 1 — Document + Command system (no renderer swap yet)

Deliverables
- drot/doc/document.py
- drot/doc/commands.py
- drot/doc/history.py (undo/redo)
- DrotField issues commands only.

Acceptance
- Current UI behaves same.
- Undo/redo uses command inversion.

### Phase 2 — Per-stroke items (Tier 0 renderer)

Deliverables
- drot/render/renderer_qgraphics.py
- drot/render/stroke_item.py
- drot/ui/view_graphics.py (QGraphicsView host)
- Basic selection + delete.

Acceptance
- Undo/redo/delete (any stroke) is instant and not O(n).

### Phase 3 — CPU optimization + selection tooling

Deliverables
- Geometry caching (stroke_geom.py)
- Bounding boxes + spatial index for hit-testing
- Lasso selection / multi-select
- Modify stroke style without rebuild

Acceptance
- Large sessions remain responsive.
- Selection operations are fast.

### Phase 4 — Store adapter decoupling + async sync

Deliverables
- drot/store/adapter.py
- Stroke-end sync to Groggy
- Tombstone deletes + periodic flush
- Crash-safe save points (optional)

Acceptance
- UI never blocks on store.
- Recovery/reload path works.

### Phase 5 — GPU backend prototype (Tier 2)

Deliverables
- drot/render/backend_gpu.py (prototype)
- Same renderer API, different backend
- Tile cache + invalidation on edit

Acceptance
- Backend switch possible.
- Performance gains demonstrated in stress tests.

Status: Deferred until renderer choice is finalized (Qt vs alternative).

---

## Toolbox Overlay (Tab)

### Purpose

Tab opens a modular toolbox overlay for tools, brush settings (pipeline params),
effects, selection info, and quick actions. It is registry‑driven and dispatches
commands (no direct doc mutation).

### Behavior

- Tab down: show overlay (hold‑to‑show default).
- Tab up: hide overlay unless pinned.
- Optional toggle: Ctrl+Tab or single‑tap mode.

### Modules (target)

drot/ui/toolbox/
  overlay.py
  registry.py
  panels/
    tools.py
    brush_settings.py
    effects.py
    selection.py
    info.py
    quick_actions.py
  layout.py
  state.py

### Panel Contract

- id, title, order
- when(ctx) -> bool
- build_widget(ctx) -> QWidget
- optional on_open/on_close

### Migration Steps

Phase T0 — Overlay skeleton
- Overlay widget + registry
- Tools panel + Quick Actions panel
- Tab hold‑to‑show behavior

Phase T1 — Brush settings + effects
- Bind brush params to pipeline recipes
- View vs commit op toggles

Phase T2 — Selection + info
- Selection panel
- Perf HUD

---

## Target File/Module Layout

drot/
  ui/
    field.py                # thin controller, input events -> doc commands
    window.py
    view_graphics.py        # Tier 0 view
    view_gpu.py             # later
    toolbox/
      overlay.py
      registry.py
      panels/
        tools.py
        brush_settings.py
        effects.py
        selection.py
        info.py
        quick_actions.py
      layout.py
      state.py
  doc/
    document.py
    commands.py
    history.py
    selection.py
  render/
    renderer.py             # interface
    renderer_qgraphics.py   # Tier 0/1
    backend_gpu.py          # Tier 2
    stroke_item.py
    stroke_geom.py
    lod.py                  # LOD projection rules
  store/
    adapter.py              # Groggy integration
    serialize.py            # session persistence
  core/
    capture.py
    models.py

---

## Hardware Strategy (pragmatic and aggressive)

CPU-first optimizations (always)
- Avoid allocations in pointer-move hot path (reuse buffers).
- Precompute smoothed geometry on stroke-end, not per-frame.
- Cache paths, bounds, and simplified LOD geometry.
- Use chunked invalidation, not global repaint.

GPU opportunism
- Detect GPU capability and backend availability.
- Prefer a backend model where:
  - geometry stays on CPU as vectors,
  - rasterization/compositing happens on GPU,
  - edits invalidate minimal tiles.

---

## Benchmarking Discipline

Create a bench runner with:
- draw 1k / 10k / 100k strokes
- random deletes
- heavy pan/zoom
- measure frame time, undo time, memory

---

## Risks and Mitigations

- Two truths drift: command log + periodic reconciliation; store is eventually
  consistent.
- Qt item explosion: chunking + LOD + grouping; if still too slow, Tier 2 GPU.
- Refactor stall: phased plan keeps shipping each phase with tangible wins.
- Complexity creep: renderer API stays stable; backends become swappable.

---

## Immediate Next Steps

1. Add doc/ with Document + Command + History.
2. Change ui/field.py to produce commands only.
3. Implement renderer_qgraphics.py and swap to QGraphicsView.
4. Add DeleteSelection + hit-test.
5. Only after that: talk GPU.
