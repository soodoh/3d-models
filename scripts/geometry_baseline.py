#!/usr/bin/env python3
"""Record or check reference measurements for every registered model.

``check`` rebuilds each case and compares it with ``tests/geometry_baselines.json``. ``record``
replaces the stored measurements, so run it only when a geometry change is intended.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = PROJECT_ROOT / "tests" / "geometry_baselines.json"
RELATIVE_TOLERANCE = 1e-5
ABSOLUTE_TOLERANCE = 1e-3

# Every registered model is also covered with its default parameters.
VARIANTS: dict[str, dict[str, dict[str, Any]]] = {
    "gridfinity_box": {
        "dividers": {
            "unit_width": 3,
            "unit_depth": 2,
            "unit_height": 4,
            "horizontal_dividers": "1",
            "vertical_dividers": "1,2",
        },
        "thick_wall_dividers": {
            "unit_width": 2,
            "unit_depth": 2,
            "unit_height": 4,
            "wall_thickness_mm": 1.6,
            "vertical_dividers": "1",
        },
        "partial_dividers": {
            "unit_width": 3,
            "unit_depth": 2,
            "unit_height": 4,
            "vertical_dividers": "1.5@0-1",
        },
        "scoops": {"unit_width": 2, "unit_depth": 2, "unit_height": 6, "scoops": True},
        "solid": {"unit_width": 2, "unit_depth": 2, "unit_height": 3, "solid": True},
        "lipless": {"unit_width": 2, "unit_depth": 1, "unit_height": 3, "stackable_lip": False},
        "raised_floor": {
            "unit_width": 2,
            "unit_depth": 2,
            "unit_height": 6,
            "raised_floors": "0-1@0-1:19",
        },
        "auto_split": {"unit_width": 7, "unit_depth": 2, "unit_height": 3},
        "explicit_split": {
            "unit_width": 2,
            "unit_depth": 4,
            "unit_height": 3,
            "split_depth": "2",
        },
        "ziplock_text": {
            "unit_width": 2,
            "unit_depth": 5,
            "unit_height": 3,
            "lid_style": "ziplock",
            "lid_text": "Snack",
        },
        "ziplock_width_axis": {
            "unit_width": 4,
            "unit_depth": 2,
            "unit_height": 4,
            "lid_style": "ziplock",
        },
        "wrap": {"unit_width": 2, "unit_depth": 5, "unit_height": 9, "lid_style": "wrap"},
        "ziplock_split": {
            "unit_width": 2,
            "unit_depth": 7,
            "unit_height": 3,
            "lid_style": "ziplock",
        },
    },
    "gridfinity_irregular_box": {"short": {"unit_height": 4}},
    "gridfinity_sloped_tray": {"shallow_angle": {"angle_degrees": 12.0}},
    "gridfinity_cup_holder": {"tight": {"radial_clearance_mm": 0.4}},
    "gridfinity_spice_jar_holder": {"tight": {"fit_clearance_mm": 0.5}},
    "gridfinity_spice_combo_holder": {"tight": {"fit_clearance_mm": 0.5}},
    "gridfinity_whiskey_snifter": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_small_snifter": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_double_jigger": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_oxo_angled_jigger": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_tea_cup": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_shot_glass": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_oxo_cocktail_strainer": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_large_strainer": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_hawthorne_strainer": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_silverware_set": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_teaspoon": {"tight": {"fit_clearance_mm": 0.8}},
    "gridfinity_exact_fit_baseplate": {
        "small_with_full_plate": {
            "outer_width": 300.0,
            "outer_depth": 130.0,
            "include_full_plate": True,
        }
    },
    "gridfinity_shims": {"chamfered": {"chamfer_mm": 0.2}},
    "dutch_blitz_storage_box": {
        "three_decks_plain": {"divider_count": 3, "logo_depth": 0.0, "side_logo_depth": 0.0}
    },
    "five_crowns_storage_box": {"plain_lid": {"part": "lid", "logo_raise": False}},
    "monopoly_deal_storage_box": {"plain_lid": {"part": "lid", "logo_raise": False}},
    "ratchet_toothpaste_tube_squeezer": {"wide": {"tube_width_mm": 60.0}},
    "oxo_ice_cream_scoop_trigger_keeper": {"wide": {"handle_span_mm": 36.0}},
    "platypus_quickdraw_backflush_adapter": {"loose": {"bottle_fit_adjustment_mm": 0.2}},
    "charybdis_nano": {
        "wireless": {"variant": "wireless"},
        "wireless_small_battery": {
            "variant": "wireless",
            "part": "bottom_plate",
            "battery_width_mm": 21.0,
        },
        "top_usb": {"part": "controller", "usb_center_mm": 2.0},
        "wide_trackball_gap": {"part": "trackball", "board_to_ball_gap_mm": 6.0},
    },
}

Case = tuple[str, str]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "record"))
    parser.add_argument("models", nargs="*", help="Limit to these models. Defaults to all.")
    parser.add_argument("--jobs", type=int, default=4, help="Parallel builds. Defaults to 4.")
    parser.add_argument("--stl-dir", type=Path, help="Also export every part as STL here.")
    args = parser.parse_args()

    measured: dict[str, Any] = {}
    cases = select_cases(args.models)
    with ProcessPoolExecutor(args.jobs, mp_context=get_context("spawn")) as pool:
        futures = {pool.submit(measure_case, case, args.stl_dir): case for case in cases}
        for future in as_completed(futures):
            name = "/".join(futures[future])
            try:
                measured[name], seconds = future.result()
            except Exception:
                pool.shutdown(wait=False, cancel_futures=True)
                print(f"Could not build {name}", file=sys.stderr)
                raise
            print(f"built {name} in {seconds:.1f}s", flush=True)

    stored = json.loads(BASELINE_PATH.read_text()) if BASELINE_PATH.exists() else {}
    if args.action == "record":
        kept = stored if args.models else {}
        BASELINE_PATH.write_text(json.dumps(kept | measured, indent=2, sort_keys=True) + "\n")
        print(f"Recorded {len(measured)} cases in {BASELINE_PATH.relative_to(PROJECT_ROOT)}")
        return

    expected = {
        name: parts
        for name, parts in stored.items()
        if not args.models or name.partition("/")[0] in args.models
    }
    differences = compare(expected, measured)
    if differences:
        print("\n".join(differences), file=sys.stderr)
        raise SystemExit(f"{len(differences)} geometry differences from the baseline")
    print(f"All {len(measured)} cases match the baseline")


def select_cases(models: list[str]) -> list[Case]:
    """List the cases to build."""
    from print_models.catalog import load_models

    registered = load_models()
    unknown = (set(models) | set(VARIANTS)) - set(registered)
    if unknown:
        raise SystemExit(f"Unknown models: {', '.join(sorted(unknown))}")
    return [
        (name, variant)
        for name in (models or registered)
        for variant in ("default", *VARIANTS.get(name, {}))
    ]


def measure_case(case: Case, stl_dir: Path | None) -> tuple[dict[str, Any], float]:
    """Build one case and return the measurements of each part plus the build time."""
    from print_models.catalog import load_models
    from print_models.cli import normalize_exportables
    from print_models.shapes import export_shape

    name, variant = case
    module = load_models()[name]
    overrides = {} if variant == "default" else VARIANTS[name][variant]
    started = time.perf_counter()
    result = module.build(**(module.PARAMETERS | overrides))
    seconds = time.perf_counter() - started

    parts = normalize_exportables(name, result)
    # Measure before exporting: a bounding box grows slightly once its shape has been meshed.
    measurements = {part_name: measure(part) for part_name, part in parts.items()}
    if stl_dir is not None:
        target = stl_dir / name / variant
        target.mkdir(parents=True, exist_ok=True)
        for part_name, part in parts.items():
            export_shape(part, target / f"{part_name}.stl")
    return measurements, seconds


def measure(part: Any) -> dict[str, Any]:
    from print_models.shapes import measure_shape

    return {
        key: [round(number, 6) for number in value]
        if isinstance(value, tuple)
        else round(value, 6)
        if isinstance(value, float)
        else value
        for key, value in vars(measure_shape(part)).items()
    }


def compare(expected: Any, actual: Any, path: str = "") -> list[str]:
    """Describe every value that is missing, unexpected, or outside tolerance."""
    if isinstance(expected, Mapping) and isinstance(actual, Mapping):
        differences = [f"{path}{key}: missing" for key in expected.keys() - actual.keys()]
        differences += [f"{path}{key}: not in baseline" for key in actual.keys() - expected.keys()]
        for key in sorted(expected.keys() & actual.keys()):
            differences += compare(expected[key], actual[key], f"{path}{key} ")
        return differences
    if isinstance(expected, list):
        pairs = zip(expected, actual, strict=True)
        matches = all(
            math.isclose(a, b, rel_tol=RELATIVE_TOLERANCE, abs_tol=ABSOLUTE_TOLERANCE)
            for a, b in pairs
        )
    elif isinstance(expected, float):
        matches = math.isclose(
            expected, actual, rel_tol=RELATIVE_TOLERANCE, abs_tol=ABSOLUTE_TOLERANCE
        )
    else:
        matches = expected == actual
    return [] if matches else [f"{path.strip()}: expected {expected}, got {actual}"]


if __name__ == "__main__":
    main()
