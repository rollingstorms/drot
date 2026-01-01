# Drot Refactor/Migration Plan

## Phase 1 — Registries + UI wiring

Tasks
- Wire command registry + dispatcher into view (done)
- Keymap layering (default + user overrides) and chord support
- Menu specs -> Qt menubar (done) + add Save As/Open
- Toolbox overlay panels: tools/quick actions (done), add brush settings + selection
- Project save/load stubs via `drot/io/project` (done) + session path handling

Tests
- `test_command_registry_dispatch`
- `test_keymap_resolve_default`
- `test_menu_builds_actions`
- `test_toolbox_overlay_show_hide`
- `test_project_save_load_roundtrip_minimal`

## Phase 2 — Pipeline engine (commit/view lanes)

Tasks
- `drot/pipeline/engine.py` + op interface
- Minimal ops: resample, smooth_light, smooth_heavy, bbox, project_path
- Pipeline registry + brush recipe (pencil)
- On pen-up: run commit pipeline -> derived attrs in `StrokeModel`
- View pipeline: render geometry per stroke on invalidation

Tests
- `test_pipeline_commit_outputs_bbox`
- `test_pipeline_view_selects_lod`
- `test_brush_recipe_applies_ops`
- `test_pipeline_cache_key_stable`

## Phase 3 — Renderer integration + selection tooling

Tasks
- Renderer consumes pipeline render primitives (not raw samples)
- Selection lasso + hit index + multi-select
- Style update command without geometry rebuild
- Store adapter decoupling (doc commands -> store ops)
- Ensure delete/undo are O(1) per stroke

Tests
- `test_lasso_selection_hits_expected`
- `test_style_update_does_not_rebuild_geometry`
- `test_delete_undo_single_stroke_fast`
- `test_store_adapter_tombstone_flush`

## Phase 4 — Performance + IO expansion

Tasks
- LOD caching, viewport invalidation, chunking/tile grouping
- Benchmark harness: 1k/10k/100k strokes, random deletes, pan/zoom
- Async store sync + periodic flush
- Exporters: PNG first, then SVG
- Importers: SVG + image background

Tests
- `test_bench_runs_smoke`
- `test_export_png_outputs_file`
- `test_import_svg_creates_strokes`
- `test_view_pipeline_cache_invalidation`

## Phase 5 — GPU backend prototype

Tasks
- GPU renderer backend stub + backend switch
- Tile cache + invalidation
- Perf regression tests + backend parity tests

Tests
- `test_renderer_backend_switch`
- `test_gpu_backend_parity_smoke`
- `test_perf_regression_thresholds`

Status
- Deferred pending renderer choice (Qt vs alternative). Focus on CPU path + pipeline.
