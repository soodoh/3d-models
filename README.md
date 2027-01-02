# 3D Models

A workspace for generating parametric models for 3D printing with Python. Models are built with
[build123d](https://build123d.readthedocs.io/).

## Setup

The project uses Python 3.12 and [uv](https://docs.astral.sh/uv/). `uv.lock` pins every dependency,
including the CAD kernel, so everyone builds the same geometry.

```bash
uv sync
source .venv/bin/activate  # fish: source .venv/bin/activate.fish
```

uv downloads Python 3.12 if it is missing.

Verify linting and formatting with:

```bash
python -m ruff check .
python -m ruff format --check .
```

Apply safe lint fixes and formatting with:

```bash
python -m ruff check --fix .
python -m ruff format .
```

## Generate models

List available models:

```bash
generate-model list
```

Describe model parameters:

```bash
generate-model describe calibration_cube
```

Export STL and STEP files:

```bash
generate-model export calibration_cube --format stl --format step
```

Override parameters with `--param key=value`:

```bash
generate-model export calibration_cube \
  --param size=25 \
  --param hole_diameter=6 \
  --format stl
```

Generate every starter model:

```bash
generate-model export --all --format stl --format step
```

Generated files are written to `build/` by default and ignored by git. Model and
preview filenames are sanitized and capped at 64 characters, including the extension. This
leaves room for the layer height, filament, printer, print time, and G-code extension that stock
PrusaSlicer profiles append while keeping the sliced filename below the 103-character
`FILE_PATH_MAX_LEN` used by PrusaLink and Prusa CORE One+ Buddy firmware. Overlong names are
shortened deterministically with a hash to reduce collision risk between parameterized models.

## Preview and inspect models

Use `preview.py` for fast iteration before opening a slicer. It renders SVG previews,
prints geometry stats, and can optionally export final files.

```bash
python preview.py gridfinity_box --views isometric,top,front,right
python preview.py gridfinity_box --preview-format svg --views top,front
python preview.py gridfinity_box --preview-format both --views isometric,top
python preview.py gridfinity_box --no-preview --param unit_width=3 --param unit_depth=4
python preview.py gridfinity_box --no-preview --no-inspect --export stl --export step
```

The Makefile wraps the same workflow for convenience:

```bash
make preview MODEL=gridfinity_box VIEWS=top,front
make preview MODEL=gridfinity_box PREVIEW_FORMAT=svg
make inspect MODEL=gridfinity_box PARAMS='unit_width=3 unit_depth=4'
make export MODEL=gridfinity_box EXPORT_FORMATS='stl step'
```

Previews are written to `build/previews/` by default. PNG is the default for quick visual
review. Previews are drawn as SVG line art, and PNG previews are rasterized from that SVG with
Pillow. Final exports are written to `build/`
by default.

## Add a new model

1. Copy `src/print_models/models/template.py` to a new file.
2. Fill out `NAME`, `DESCRIPTION`, `PARAMETERS`, and `build()`.
3. Add the module path to `MODEL_MODULES` in `src/print_models/catalog.py`.
4. Run `generate-model describe your_model` and export it.

Model conventions:

- Use millimeters for dimensions.
- Keep parameters printable and documented.
- Export STL for slicers and STEP for editable CAD handoff.
- Prefer fillets/chamfers on sharp edges where they improve print quality.

## Included models

- `dutch_blitz_storage_box`: editable rebuild for Dutch Blitz card storage box
  lid/container variants.
- `five_crowns_storage_box`: editable rebuild for a Five Crowns sliding deck box.
- `monopoly_deal_storage_box`: editable rebuild for a Monopoly Deal sliding deck box.
- `gridfinity_box`: Gridfinity storage box with an optional stacking lip
  (`stackable_lip=false` to remove it) or an opt-in matching dovetail lid
  (`lid_style=ziplock|wrap`), no magnet/screw holes, optional 0.4 mm raised `lid_text`,
  scoops, solid filled mode (`solid=true`), decimal-unit dividers, raised floors, and
  automatic Gridfinity-boundary splitting for oversized boxes (default safe area:
  240 x 210 mm for a Prusa CORE One+).
  Dovetail modes use a hole-free, lipless reference body with a 2.4 mm minimum wall,
  7.4 mm interior floor, and 7 mm per height unit. The short-box minimum preserves at
  least 1.2 mm of usable cavity below the lid. The low-coordinate end has the profiled
  stop; the lid withdraws through the open high-coordinate end along the longest
  footprint axis. Raised lid text runs along the fixed-width rail opposite the opening.
  Wrap boxes add an asymmetric semicircular roll trough and raised shelf, scaling only when
  the available cross span or height is smaller than the 2U x 9U reference. Raised floors
  must stop below the lid ceiling; wrap pads and dividers fully buried by the raised shelf
  are rejected. Lids use the box's split planes; lid seam bars keep every tile connected.
  Split box parts are exact clips and never include generated lattice supports.
- `gridfinity_exact_fit_baseplate`: dynamically tiled Gridfinity baseplate that fills an exact
  outer footprint with the largest centered standard grid that fits. Defaults to a 407 mm x 298 mm
  footprint split for a Prusa CORE One+ safe print area.
- `gridfinity_shims`: simple parametric shim pack for tightening Gridfinity baseplates or bins
  in drawers. Defaults to 84 mm long, 5 mm tall shims in 1, 1.5, and 2 mm widths.
- `charybdis_nano`: handwired split keyboard with a trackball, for nice!nano controllers. Use
  `variant=wired` (default) for USB-C with a TRRS cable between the halves, or `variant=wireless` for
  batteries and nice!view displays. Use `part=case`, `bottom_plate`, `controller`, `display`, or
  `trackball` to export one group.

## Attribution

`charybdis_nano` is derived from the [Charybdis](https://github.com/Bastardkb/Charybdis) and
[Skeletyl](https://github.com/Bastardkb/Skeletyl) keyboards by Quentin Lebastard (Bastard
Keyboards), licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This model and anything
exported from it are shared under the same license.
