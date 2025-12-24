# Agent Guidance

- Groggy is the source of truth for all drot data; store sample dicts as node
  attributes and use Groggy for CRUD operations.
- Prefer lightweight wrapper refs (`DrotRef`, `StrokeRef`) over storing copies.
- Prefer Groggy algorithms or builder DSL for smoothing and feature extraction.
- Keep Python UI thin; avoid duplicating data storage outside Groggy unless
  needed for immediate rendering.
- Favor bulk operations and lowest-complexity paths to reduce lag; defer heavy
  work to stroke end or explicit user actions.
