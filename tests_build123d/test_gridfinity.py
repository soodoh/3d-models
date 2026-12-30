"""Check the build123d Gridfinity core against measurements of the parts it replaces.

``cqgridfinity_references.json`` was measured from cq-gridfinity 0.5.7 on CadQuery 2.8.0.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

from build123d import CenterOf, Part

from print_models.gridfinity import Divider, gridfinity_baseplate, gridfinity_bin

REFERENCES = json.loads((Path(__file__).parent / "cqgridfinity_references.json").read_text())

BINS: dict[str, tuple[tuple[int, int, int], dict[str, Any]]] = {
    "default_5x5x8": ((5, 5, 8), {}),
    "one_1x1x3": ((1, 1, 3), {}),
    "short_2x1x1": ((2, 1, 1), {}),
    "short_2x2x2": ((2, 2, 2), {}),
    "wall05": ((2, 1, 3), {"wall": 0.5}),
    "wall12": ((2, 2, 4), {"wall": 1.2}),
    "wall25": ((2, 1, 4), {"wall": 2.5}),
    "lipless": ((2, 1, 3), {"lip": False}),
    "lipless24_div": (
        (2, 3, 4),
        {"wall": 2.4, "lip": False, "vertical_dividers": [Divider(1, 0, 3)]},
    ),
    "dividers": (
        (3, 2, 4),
        {
            "vertical_dividers": [Divider(1, 0, 2), Divider(2, 0, 2)],
            "horizontal_dividers": [Divider(1, 0, 3)],
        },
    ),
    "fractional": (
        (3, 2, 6),
        {
            "wall": 1.2,
            "vertical_dividers": [Divider(0.75, 0, 2)],
            "horizontal_dividers": [Divider(1.3, 0, 3)],
            "divider_thickness": 2.0,
        },
    ),
    "partial": (
        (3, 2, 4),
        {"vertical_dividers": [Divider(1.5, 0, 1)], "round_interior": False},
    ),
    "partial_h": (
        (3, 2, 4),
        {"horizontal_dividers": [Divider(1, 0.5, 3)], "round_interior": False},
    ),
    "scoops": ((2, 2, 6), {"scoops": True}),
    "scoops_div": (
        (3, 2, 5),
        {
            "scoops": True,
            "vertical_dividers": [Divider(1, 0, 2)],
            "horizontal_dividers": [Divider(1, 0, 3)],
        },
    ),
    "scoops_lipless": ((2, 1, 5), {"scoops": True, "lip": False}),
    "scoops_low": ((2, 1, 2), {"scoops": True}),
    "scoops_wall2": ((2, 1, 5), {"scoops": True, "wall": 2.0}),
    "solid": ((2, 2, 3), {"solid": True}),
    "solid_lipless": ((2, 2, 3), {"solid": True, "lip": False}),
}


class ReferenceTests(unittest.TestCase):
    def assert_matches(self, part: Part, expected: dict[str, Any]) -> None:
        box = part.bounding_box()
        self.assertTrue(part.is_valid)
        self.assertEqual(len(part.solids()), 1)
        self.assertEqual(len(part.faces()), expected["faces"])
        self.assertAlmostEqual(part.volume, expected["volume"], delta=1e-3)
        self.assertAlmostEqual(part.area, expected["area"], delta=1e-3)
        for actual, wanted in (
            (box.min, expected["min"]),
            (box.max, expected["max"]),
            (part.center(CenterOf.MASS), expected["center"]),
        ):
            for coordinate, wanted_coordinate in zip(actual, wanted, strict=True):
                self.assertAlmostEqual(coordinate, wanted_coordinate, delta=1e-5)

    def test_bins_match_the_original_library(self) -> None:
        self.assertEqual(BINS.keys(), REFERENCES["bins"].keys())
        for name, (size, options) in BINS.items():
            with self.subTest(name):
                self.assert_matches(gridfinity_bin(*size, **options), REFERENCES["bins"][name])

    def test_baseplates_match_the_original_library(self) -> None:
        for name, expected in REFERENCES["baseplates"].items():
            with self.subTest(name):
                columns, rows = map(int, name.split("x"))
                self.assert_matches(gridfinity_baseplate(columns, rows), expected)


class FitTests(unittest.TestCase):
    def test_bin_seats_in_a_baseplate_without_overlapping(self) -> None:
        overlap = gridfinity_bin(2, 1, 3) & gridfinity_baseplate(2, 1)
        self.assertLess(sum(solid.volume for solid in overlap.solids()) if overlap else 0, 1e-6)


class ValidationTests(unittest.TestCase):
    def test_solid_one_unit_bin_is_valid(self) -> None:
        self.assertTrue(gridfinity_bin(1, 1, 1, solid=True).is_valid)

    def test_rejects_unusable_dimensions(self) -> None:
        for size, options in (
            ((0, 1, 3), {}),
            ((1, 1, 0), {}),
            ((1, 1, 3), {"wall": 0.4}),
            ((1, 1, 3), {"wall": 2.6}),
            ((1, 1, 3), {"divider_thickness": 0}),
            ((1, 1, 1), {"scoops": True}),
        ):
            with self.subTest(size=size, **options), self.assertRaises(ValueError):
                gridfinity_bin(*size, **options)
        with self.assertRaises(ValueError):
            gridfinity_baseplate(1, 0)

    def test_refuses_to_load_beside_cadquery(self) -> None:
        result = subprocess.run(
            [sys.executable, "-c", "import cadquery, print_models.gridfinity"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("ImportError", result.stderr)


if __name__ == "__main__":
    unittest.main()
