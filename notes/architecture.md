# Drot Architecture (MVP)

## Layers

- UI (PySide6): window + field + event loop.
- Capture: drot samples and stroke segmentation.
- Representation: curve/graph derivations (incremental).
- Storage: Groggy is the source of truth for samples and derived attributes.

## MVP Loop

1. Pointer down starts a stroke.
2. Pointer move records samples and updates render.
3. Pointer up finalizes stroke.

## Groggy Bridge

- Each sample becomes a node with attributes (sample dicts stored on nodes).
- Edges connect temporal neighbors with distance/dt.
- Smoothing should be implemented as a Groggy builder algorithm operating on
  temporal neighbors within a stroke subgraph.

## Drot Wrappers

- `DrotStore` owns the global Groggy graph.
- `DrotRef` and `StrokeRef` are lightweight views over node IDs and
  attribute-filtered subgraphs (no duplicate storage).
