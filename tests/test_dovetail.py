"""Geometry tests for shared sliding-dovetail primitives."""

from __future__ import annotations

import unittest

from build123d import Axis

from print_models.dovetail import trapezoidal_panel
from print_models.models.dutch_blitz_storage_box import _lid_dovetail_blank


class TrapezoidalPanelTests(unittest.TestCase):
    def test_builds_centered_x_and_y_axis_panels(self) -> None:
        for axis in ("x", "y"):
            with self.subTest(axis=axis):
                panel = trapezoidal_panel(
                    length=10.0,
                    bottom_width=8.0,
                    height=2.0,
                    side_inset=2.0,
                    extrusion_axis=axis,
                )
                bounding_box = panel.bounding_box()
                bottom_box = panel.faces().sort_by(Axis.Z)[0].bounding_box()
                top_box = panel.faces().sort_by(Axis.Z)[-1].bounding_box()

                self.assertTrue(panel.is_valid)
                self.assertEqual(len(panel.solids()), 1)
                self.assertAlmostEqual(bounding_box.size.Z, 2.0)
                if axis == "x":
                    self.assertAlmostEqual(bounding_box.min.X, -5.0)
                    self.assertAlmostEqual(bounding_box.max.X, 5.0)
                    self.assertAlmostEqual(bottom_box.size.Y, 8.0)
                    self.assertAlmostEqual(top_box.size.Y, 4.0)
                else:
                    self.assertAlmostEqual(bounding_box.min.Y, -5.0)
                    self.assertAlmostEqual(bounding_box.max.Y, 5.0)
                    self.assertAlmostEqual(bottom_box.size.X, 8.0)
                    self.assertAlmostEqual(top_box.size.X, 4.0)

    def test_front_inset_shortens_only_the_top_front(self) -> None:
        panel = trapezoidal_panel(
            length=10.0,
            bottom_width=8.0,
            height=2.0,
            side_inset=1.0,
            extrusion_axis="y",
            front_inset=3.2,
        )
        bottom_box = panel.faces().sort_by(Axis.Z)[0].bounding_box()
        top_box = panel.faces().sort_by(Axis.Z)[-1].bounding_box()

        self.assertAlmostEqual(bottom_box.min.Y, -5.0)
        self.assertAlmostEqual(bottom_box.max.Y, 5.0)
        self.assertAlmostEqual(top_box.min.Y, -1.8)
        self.assertAlmostEqual(top_box.max.Y, 5.0)
        self.assertAlmostEqual(top_box.size.Y, 6.8)

    def test_rejects_invalid_dimensions_and_axis(self) -> None:
        invalid_parameters = (
            {"length": 0.0},
            {"bottom_width": 0.0},
            {"height": 0.0},
            {"side_inset": -0.1},
            {"side_inset": 4.0},
            {"front_inset": -0.1},
            {"front_inset": 10.0},
            {"extrusion_axis": "z"},
        )
        defaults = {
            "length": 10.0,
            "bottom_width": 8.0,
            "height": 2.0,
            "side_inset": 1.0,
            "extrusion_axis": "x",
            "front_inset": 0.0,
        }
        for overrides in invalid_parameters:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                trapezoidal_panel(**(defaults | overrides))

    def test_dutch_blitz_lid_blank_tapers_across_the_front_opening(self) -> None:
        panel = _lid_dovetail_blank(95.362904, 61.820216, 3.076608)
        bounding_box = panel.bounding_box()

        self.assertAlmostEqual(bounding_box.size.X, 95.362904)
        self.assertAlmostEqual(bounding_box.size.Y, 61.820216)
        self.assertAlmostEqual(bounding_box.size.Z, 3.076608)
        self.assertAlmostEqual(panel.volume, 17727.993396242426, places=6)


if __name__ == "__main__":
    unittest.main()
