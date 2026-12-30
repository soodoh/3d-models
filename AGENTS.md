# AGENTS.md

## Repository purpose

This repository builds parametric, 3D-printable models with Python 3.12, CadQuery, and build123d. New and ported models use build123d. Keep model source editable and deterministic; dimensions are in millimeters unless explicitly documented otherwise.

## Setup and common commands

Run commands from the repository root.

```bash
uv sync

MODEL=gridfinity_shims
.venv/bin/generate-model list
.venv/bin/generate-model describe "$MODEL"
.venv/bin/python preview.py "$MODEL" --no-preview
.venv/bin/python preview.py "$MODEL" --views isometric,top,front,right
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m unittest discover -s tests_build123d
.venv/bin/python scripts/geometry_baseline.py check
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
```

For a focused test module, use:

```bash
.venv/bin/python -m unittest tests.test_gridfinity_box
```

## Model export policy

- **Generate model deliverables only as STL files.** Do not export STEP, 3MF, SVG, or another model format, even though the CLI supports them.
- Use an explicit STL format so tool defaults cannot produce additional formats:

```bash
MODEL=gridfinity_shims
.venv/bin/generate-model export "$MODEL" --format stl --out-dir build
.venv/bin/generate-model export --all --format stl --out-dir build
```

- Do not run bare `make export`, `make export-all`, or `make all`; the Makefile currently defaults to both STL and STEP. Ignore README examples that include `--format step` or `EXPORT_FORMATS='stl step'`.
- After export, inspect the output directory and remove any accidentally generated non-STL model files before finishing.
- PNG or SVG preview images may be created under `build/previews/` when needed for visual validation, but they are previews, not model deliverables.
- Keep generated files under `build/` or `exports/`. Both directories are ignored except for their `.gitkeep` files; do not commit generated artifacts unless the user explicitly requests it.

## Repository map

- `src/print_models/models/`: canonical parametric model implementations.
- `src/print_models/catalog.py`: registry of models exposed by `generate-model`.
- `src/print_models/cli.py`: model description, parameter parsing, and export behavior.
- `preview.py`: geometry inspection, preview rendering, and export helper.
- `src/print_models/gridfinity.py`: Gridfinity bins, filled decks, and baseplates in build123d.
- `src/print_models/models/_cadquery_gridfinity_box.py`: CadQuery box kept only for models that are not ported yet. Do not use it in new code.
- `src/print_models/shapes.py`: measuring, exporting, and drawing results from either CAD library.
- `tests/`: `unittest` tests, including geometry-policy coverage.
- `tests_build123d/`: tests for build123d code, run as a separate process.
- `docs/stl_validation.md`: baseline-mesh comparison procedure.
- `scripts/geometry_baseline.py`: checks each model's measurements against `tests/geometry_baselines.json`.
- `src/print_models/cadquery_speedups.py`: temporary workaround for a slow CadQuery lookup.
- `scripts/validate_stl_match.py`: lightweight bidirectional STL comparison tool.
- `exports/source/`: local reference meshes and images when present; treat them as validation inputs, not editable model source.

## Adding or changing models

- Follow the structure of an existing module in `src/print_models/models/`.
- Define `NAME`, `DESCRIPTION`, `PARAMETERS`, optional `PRINT_NOTES`, and a `build()` function.
- Set `CAD_LIBRARY = "build123d"` in build123d models. Models without it are treated as CadQuery.
- Return one shape or a mapping of stable part names to shapes.
- Register new modules in `MODEL_MODULES` in `src/print_models/catalog.py`.
- Keep dimensions parameterized and printable. Validate invalid, empty, negative, and geometry-breaking parameter combinations early with clear errors.
- Prefer shared helpers and existing model patterns over parallel implementations.
- Use fillets or chamfers where they improve printing, while preserving intended fit and tolerances.
- Build geometry parametrically. Never import an STL reference mesh into CadQuery as implementation geometry; downloaded meshes are validation baselines only.

## build123d and CadQuery

The repository is moving from CadQuery to build123d. Their CAD kernels crash Python when both run in one process, in either import order.

- Use only one of the two libraries in a model, and never import `print_models.gridfinity` from a CadQuery model or from `tests/`.
- Import CAD libraries and `print_models.gridfinity` inside functions, because the catalog loads every model module in one process.
- Code that builds several models must give each library its own process, using `group_by_library` from `catalog.py`.
- When porting a model, move its tests to `tests_build123d/` and match its existing geometry baseline without re-recording it.
- Put tests for build123d code in `tests_build123d/` and run that directory on its own.
- Compare results between the libraries through recorded measurements or exported STL files.

## Code conventions

- Support the Python range declared in `pyproject.toml` (`>=3.12,<3.13`). Change dependencies with `uv add` or `uv lock`, and commit `uv.lock`.
- Follow the Ruff configuration in `pyproject.toml`: 100-character lines and the `E`, `F`, `I`, `UP`, and `B` rule sets.
- Preserve type annotations and descriptive parameter names. Do not add lint or type-check suppression comments.
- Keep imports at module scope unless a local import intentionally avoids loading heavy CAD dependencies before model construction.
- Update tests when changing parameter parsing, output naming, splitting, fit, or other geometry policy.

## Validation expectations

- Match validation effort to the change scope; generating an artifact is not itself a source-code change.
- **Export-only request:** when the task only exports an existing model and makes no relevant source, dependency, or environment changes, run the explicit STL export and inspect the output directory. Do not run tests, geometry inspection, preview rendering, or baseline-mesh comparison unless the user requests them.
- **Existing code with new parameters:** export the requested STL. Use geometry inspection or a preview only for novel or edge-case parameter combinations where dimensions or printability need a sanity check; do not run the full test suite.
- **Model-specific Python change:** run the corresponding focused test module. Inspect representative geometry, render relevant orthographic/isometric previews, and export the final STL in one `preview.py` invocation when possible so CadQuery builds the model only once:

```bash
.venv/bin/python -m unittest tests.test_gridfinity_box
.venv/bin/python preview.py "$MODEL" \
  --views isometric,top,front,right \
  --export stl \
  --export-dir build
```

- Review the combined command's bounding box, extents, volume, area, center of mass, critical clearances, wall thicknesses, orientation, mating parts, and split interfaces as applicable. Do not repeat separate inspect, preview, and export builds after an equivalent combined run succeeds.
- **Shared or cross-model Python change:** run the full `unittest` suite when changing shared CAD helpers, CLI/export/filename behavior, catalog machinery, or behavior affecting multiple models. A model-only implementation or registration entry does not by itself require the full suite.
- **Geometry baselines:** after changing a model or shared geometry code, run `scripts/geometry_baseline.py check` (add model names to limit it). If the change is intended, run `record` for the affected models only, review the JSON diff, and commit it with the change. Add a case for new models and new geometry options.
- After Python source or test changes, run Ruff lint and format checks in addition to the appropriately scoped tests.
- Export final model deliverables explicitly as STL only.
- Run reference-STL validation only when the task is matching a reference mesh or its acceptance criteria require mesh fidelity. Follow `docs/stl_validation.md`; compare coordinate frames and scalar geometry before bidirectional surface distances, and never rely on a one-sided distance alone.
- If a required check cannot run, report the exact command and reason rather than claiming validation succeeded.

## Change boundaries

- Do not hand-edit generated CAD outputs or cached files.
- `make clean` empties `build/` only. Never delete `exports/source/`, which holds local reference assets.
- Do not modify or replace reference assets in `exports/source/` unless the task explicitly requires it.
- Keep unrelated working-tree changes intact and avoid destructive Git operations.
- Ask before adding dependencies or changing the supported Python range.
- Keep this file current when repository commands, layout, output policy, or validation requirements change.
