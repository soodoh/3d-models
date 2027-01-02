"""Tests for the Charybdis trackball bearing ring and lens adapter."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

from build123d import Cylinder, Pos, Sphere, Vector

from print_models.models._charybdis_nano_trackball import build, contact_directions

BALL_RADIUS_MM = 17.0


class CharybdisNanoTrackballTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = build()

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids()), 1)
                self.assertTrue(part.is_valid)

    def test_board_face_sits_at_the_datasheet_distance_from_the_ball(self) -> None:
        board_face_z = self.parts["bearing_ring"].bounding_box().min.Z

        self.assertAlmostEqual(-BALL_RADIUS_MM - board_face_z, 5.8, places=3)

    def test_ball_rests_only_on_the_bearings(self) -> None:
        ball = Sphere(BALL_RADIUS_MM + 0.4)

        self.assertLess(_overlap(self.parts["bearing_ring"], ball), 1e-3)

    def test_assembled_parts_do_not_overlap(self) -> None:
        shapes = dict(self.parts)
        ring_bottom = shapes["bearing_ring"].bounding_box().min.Z
        shapes["lens_adapter"] = Pos(0, 0, ring_bottom) * shapes["lens_adapter"]
        shapes["sensor_board"] = Pos(0, 0, ring_bottom - 0.8) * Cylinder(19.0, 1.6)
        shapes["ball"] = Sphere(BALL_RADIUS_MM)
        for first, second in combinations(shapes, 2):
            with self.subTest(parts=(first, second)):
                self.assertLess(_overlap(shapes[first], shapes[second]), 1e-3)

    def test_sensor_wire_joints_clear_the_ring_and_lens_adapter(self) -> None:
        # Six joints, 2.54 mm apart, 15.2 mm from the line through the sensor board's two screws.
        ring_bottom = self.parts["bearing_ring"].bounding_box().min.Z
        adapter = Pos(0, 0, ring_bottom) * self.parts["lens_adapter"]
        turn = math.atan2(7.37, 16.97)
        for index in range(6):
            x, y = 15.2, -6.1 + 2.54 * index
            center = (
                x * math.cos(turn) - y * math.sin(turn),
                x * math.sin(turn) + y * math.cos(turn),
            )
            joint = Pos(*center, ring_bottom + 0.6) * Cylinder(1.1, 1.2)
            with self.subTest(joint=index + 1):
                self.assertLess(_overlap(self.parts["bearing_ring"], joint), 1e-3)
                self.assertLess(_overlap(adapter, joint), 1e-3)

    def test_ring_supports_the_back_of_every_bearing(self) -> None:
        ring = self.parts["bearing_ring"]
        for direction in contact_directions():
            behind = Vector(*direction) * (BALL_RADIUS_MM + 2.5 + 0.6)
            with self.subTest(direction=direction):
                self.assertTrue(ring.is_inside(behind, 1e-6))

    def test_bearing_pockets_are_open_toward_the_ball(self) -> None:
        ring = self.parts["bearing_ring"]
        for direction in contact_directions():
            with self.subTest(direction=direction):
                center = Vector(*direction) * (BALL_RADIUS_MM + 1.25)
                self.assertFalse(ring.is_inside(center, 1e-6))

    def test_lens_window_position_matches_upstream(self) -> None:
        # Window corners measured from upstream's adapter, relative to its screw cutouts.
        corners = ((-3.18, -8.88), (-10.39, 7.79), (1.17, 12.79), (8.38, -3.87))
        center = Vector(-1.0, 1.96, 1.0)
        for first, second in zip(corners, corners[1:] + corners[:1], strict=True):
            middle = (Vector(*first, 1.0) + Vector(*second, 1.0)) * 0.5
            outward = (middle - center).normalized() * 0.1
            with self.subTest(edge=(first, second)):
                adapter = self.parts["lens_adapter"]
                self.assertFalse(adapter.is_inside(middle - outward, 1e-6))
                self.assertTrue(adapter.is_inside(middle + outward, 1e-6))

    def test_lens_adapter_fits_inside_the_ring(self) -> None:
        ring = self.parts["bearing_ring"]
        adapter = Pos(0, 0, ring.bounding_box().min.Z) * self.parts["lens_adapter"]

        self.assertLess(_overlap(ring, adapter), 1e-3)

    def test_board_screws_match_the_sensor_board_spacing(self) -> None:
        ring = self.parts["bearing_ring"]
        angle = math.atan2(-16.97, 7.37)
        for sign in (1, -1):
            hole = Vector(18.5 * sign * math.cos(angle), 18.5 * sign * math.sin(angle), -22.0)
            self.assertFalse(ring.is_inside(hole, 1e-6))

    def test_board_bosses_hold_a_three_mm_insert_below_the_top_housing(self) -> None:
        ring = self.parts["bearing_ring"]
        top_of_insert_z = ring.bounding_box().min.Z + 3.0
        for x_mm, y_mm in ((7.37, -16.97), (-7.37, 16.97)):
            scale = (18.5 + 2.9) / 18.5
            wall = Vector(x_mm * scale, y_mm * scale, top_of_insert_z)
            self.assertTrue(ring.is_inside(wall, 1e-6))
            self.assertFalse(ring.is_inside(Vector(wall.X, wall.Y, -18.9), 1e-6))

    def test_housing_and_cover_match_the_upstream_size(self) -> None:
        # Volumes measured from the upstream trackball_top and sensor_cover meshes.
        for name, volume in (("top_housing", 3718.0), ("sensor_cover", 1853.0)):
            with self.subTest(part=name):
                self.assertAlmostEqual(self.parts[name].volume / volume, 1.0, delta=0.01)

    def test_cover_screw_heads_sit_below_the_surface(self) -> None:
        cover = self.parts["sensor_cover"]
        bottom_z = cover.bounding_box().min.Z
        for x_mm, y_mm in ((7.37, -16.97), (-7.37, 16.97)):
            with self.subTest(screw=(x_mm, y_mm)):
                self.assertFalse(cover.is_inside(Vector(x_mm + 2.8, y_mm, bottom_z + 0.9), 1e-6))
                self.assertTrue(cover.is_inside(Vector(x_mm + 2.0, y_mm, bottom_z + 3.0), 1e-6))

    def test_rejects_unusable_dimensions(self) -> None:
        for bad in (
            {"board_to_ball_gap_mm": 4.0},
            {"bearing_diameter_mm": 0.0},
            {"bearing_fit_clearance_mm": -0.1},
            {"lens_adapter_thickness_mm": 3.0},
        ):
            with self.subTest(parameters=bad), self.assertRaises(ValueError):
                build(**bad)


def _overlap(first, second) -> float:
    return sum(solid.volume for solid in (first & second).solids())


if __name__ == "__main__":
    unittest.main()
