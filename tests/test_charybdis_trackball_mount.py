"""Tests for the Charybdis trackball bearing ring and lens adapter."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

from print_models.catalog import load_models
from print_models.models.charybdis_trackball_mount import build, contact_directions

BALL_RADIUS_MM = 17.0


class CharybdisTrackballMountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = build()

    def test_catalog_exposes_model(self) -> None:
        self.assertIn("charybdis_trackball_mount", load_models())

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids().vals()), 1)
                self.assertTrue(part.val().isValid())

    def test_board_face_sits_at_the_datasheet_distance_from_the_ball(self) -> None:
        board_face_z = self.parts["bearing_ring"].val().BoundingBox().zmin

        self.assertAlmostEqual(-BALL_RADIUS_MM - board_face_z, 5.8, places=3)

    def test_ball_rests_only_on_the_bearings(self) -> None:
        import cadquery as cq

        ball = cq.Workplane("XY").sphere(BALL_RADIUS_MM + 0.4).val()

        self.assertLess(self.parts["bearing_ring"].val().intersect(ball).Volume(), 1e-3)

    def test_assembled_parts_do_not_overlap(self) -> None:
        import cadquery as cq

        shapes = {name: part.val() for name, part in self.parts.items()}
        ring_bottom = shapes["bearing_ring"].BoundingBox().zmin
        shapes["lens_adapter"] = shapes["lens_adapter"].translate((0, 0, ring_bottom))
        board = cq.Workplane("XY", origin=(0, 0, ring_bottom - 1.6)).circle(19.0).extrude(1.6)
        shapes["sensor_board"] = board.val()
        shapes["ball"] = cq.Workplane("XY").sphere(BALL_RADIUS_MM).val()
        for first, second in combinations(shapes, 2):
            with self.subTest(parts=(first, second)):
                self.assertLess(shapes[first].intersect(shapes[second]).Volume(), 1e-3)

    def test_ring_supports_the_back_of_every_bearing(self) -> None:
        import cadquery as cq

        ring = self.parts["bearing_ring"].val()
        for direction in contact_directions():
            behind = cq.Vector(*direction) * (BALL_RADIUS_MM + 2.5 + 0.6)
            with self.subTest(direction=direction):
                self.assertTrue(ring.isInside(behind, 1e-6))

    def test_bearing_pockets_are_open_toward_the_ball(self) -> None:
        import cadquery as cq

        ring = self.parts["bearing_ring"].val()
        for direction in contact_directions():
            with self.subTest(direction=direction):
                center = cq.Vector(*direction) * (BALL_RADIUS_MM + 1.25)
                self.assertFalse(ring.isInside(center, 1e-6))

    def test_lens_adapter_fits_inside_the_ring(self) -> None:
        ring = self.parts["bearing_ring"].val()
        adapter = self.parts["lens_adapter"].val().translate((0, 0, ring.BoundingBox().zmin))

        self.assertLess(ring.intersect(adapter).Volume(), 1e-3)

    def test_board_screws_match_the_sensor_board_spacing(self) -> None:
        import cadquery as cq

        ring = self.parts["bearing_ring"].val()
        angle = math.atan2(-16.97, 7.37)
        for sign in (1, -1):
            hole = cq.Vector(18.5 * sign * math.cos(angle), 18.5 * sign * math.sin(angle), -22.0)
            self.assertFalse(ring.isInside(hole, 1e-6))

    def test_board_bosses_hold_a_three_mm_insert_below_the_top_housing(self) -> None:
        import cadquery as cq

        ring = self.parts["bearing_ring"].val()
        top_of_insert_z = ring.BoundingBox().zmin + 3.0
        for x_mm, y_mm in ((7.37, -16.97), (-7.37, 16.97)):
            scale = (18.5 + 2.9) / 18.5
            wall = cq.Vector(x_mm * scale, y_mm * scale, top_of_insert_z)
            self.assertTrue(ring.isInside(wall, 1e-6))
            self.assertFalse(ring.isInside(cq.Vector(wall.x, wall.y, -18.9), 1e-6))

    def test_rejects_unusable_dimensions(self) -> None:
        for bad in (
            {"board_to_ball_gap_mm": 4.0},
            {"bearing_diameter_mm": 0.0},
            {"bearing_fit_clearance_mm": -0.1},
            {"lens_adapter_thickness_mm": 3.0},
        ):
            with self.subTest(parameters=bad), self.assertRaises(ValueError):
                build(**bad)


if __name__ == "__main__":
    unittest.main()
