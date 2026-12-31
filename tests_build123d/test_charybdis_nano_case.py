"""Tests for the parametric Charybdis Nano case."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

from build123d import Box, Cylinder, Plane, Pos, Rectangle, Sphere, Vector, loft

from print_models.catalog import load_models
from print_models.models import charybdis_nano_case as case_model
from print_models.models import charybdis_trackball_mount as trackball_model


class CharybdisNanoCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = case_model.build()
        cls.grid, cls.thumbs = case_model.key_layout()
        # Undo the left half's mirroring so both halves share the key layout.
        cls.halves = {
            "right": (cls.parts["right_case"], cls.thumbs[:2]),
            "left": (cls.parts["left_case"].mirror(Plane.YZ), cls.thumbs),
        }

    def test_catalog_exposes_model(self) -> None:
        self.assertIn("charybdis_nano_case", load_models())

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids()), 1)
                self.assertTrue(part.is_valid)

    def test_key_layout_matches_the_upstream_case(self) -> None:
        # Opening centers measured from the upstream right case mesh.
        measured = {
            (0, -1): (-83.33, 5.58, 19.50),
            (0, 1): (-83.08, 49.22, 19.76),
            (2, -1): (-45.67, 8.17, 0.86),
            (4, 1): (-1.71, 36.48, 3.36),
        }
        for position, center in measured.items():
            with self.subTest(position=position):
                self.assertLess(math.dist(self.grid[position].center, center), 0.6)

    def test_switches_and_keycaps_clear_the_case(self) -> None:
        for name, (case, thumbs) in self.halves.items():
            envelopes = [
                envelope
                for key in [*self.grid.values(), *thumbs]
                for envelope in (_switch(key), _keycap(key))
            ]
            with self.subTest(half=name):
                self.assertLess(_overlap(case, envelopes), 0.01)

    def test_keycaps_do_not_touch_each_other(self) -> None:
        for first, second in combinations([*self.grid.values(), *self.thumbs], 2):
            if math.dist(first.center, second.center) < 30.0:
                self.assertLess(_overlap(_keycap(first), [_keycap(second)]), 0.01)

    def test_every_switch_plate_is_solid_beside_its_opening(self) -> None:
        for name, (case, thumbs) in self.halves.items():
            for key in [*self.grid.values(), *thumbs]:
                for x, y in ((8.0, 0.0), (-8.0, 0.0), (0.0, 8.0), (0.0, -8.0)):
                    with self.subTest(half=name, center=key.center, side=(x, y)):
                        point = Vector(*key.point(x, y, case_model.PLATE_TOP_MM - 0.7))
                        self.assertTrue(case.is_inside(point, 1e-6))

    def test_ball_assembly_fits_inside_the_right_half(self) -> None:
        plane = Plane(
            origin=case_model.BALL_CENTER,
            x_dir=(case_model.BALL_AXIS[2], 0.0, -case_model.BALL_AXIS[0]),
            z_dir=case_model.BALL_AXIS,
        )
        parts = [plane * part for part in [*trackball_model.build().values(), Sphere(17.0)]]
        neighbors = [_switch(key) for key in [*self.grid.values(), *self.thumbs[:2]]]
        neighbors += [_keycap(key) for key in [*self.grid.values(), *self.thumbs[:2]]]
        for name in ("right_case", "right_bottom_plate", "right_controller_holder"):
            with self.subTest(part=name):
                self.assertLess(_overlap(self.parts[name], parts), 0.01)
        for part in parts:
            self.assertLess(_overlap(part, neighbors), 0.01)

    def test_controller_holder_fits_the_rear_opening(self) -> None:
        for side in ("right", "left"):
            holder = self.parts[f"{side}_controller_holder"]
            others = [self.parts[f"{side}_{part}"] for part in ("case", "bottom_plate")]
            with self.subTest(side=side):
                self.assertLess(_overlap(holder, others), 0.01)

    def test_bottom_plate_screws_line_up_with_inserts(self) -> None:
        plate = self.parts["right_bottom_plate"]
        case = self.parts["right_case"]
        for x, y in case_model.screw_positions(True, self.grid, self.thumbs):
            with self.subTest(screw=(x, y)):
                self.assertFalse(plate.is_inside(Vector(x, y, -15.0), 1e-6))
                self.assertFalse(case.is_inside(Vector(x, y, -12.0), 1e-6))
                self.assertTrue(case.is_inside(Vector(x, y, -6.5), 1e-6))

    def test_exported_cases_are_closed_meshes(self) -> None:
        for name in ("right_case", "left_case"):
            vertices, triangles = self.parts[name].tessellate(0.1, 0.1)
            points = [tuple(round(value, 5) for value in v) for v in vertices]
            edges: dict[frozenset, int] = {}
            for triangle in triangles:
                corners = [points[index] for index in triangle]
                for a, b in zip(corners, corners[1:] + corners[:1], strict=True):
                    edge = frozenset((a, b))
                    if len(edge) == 2:
                        edges[edge] = edges.get(edge, 0) + 1
            with self.subTest(part=name):
                self.assertEqual([edge for edge, count in edges.items() if count % 2], [])

    def test_adjusted_layouts_still_build(self) -> None:
        for changes in (
            {"column_spread_mm": 0.5, "wall_thickness_mm": 2.5},
            {"column_spread_mm": 1.0},
            {"thumb_offset_x_mm": -2.0, "thumb_offset_z_mm": 2.0, "floor_z_mm": -16.0},
            {"row_tilt_degrees": 12.0, "row_rise_mm": 2.2},
        ):
            with self.subTest(changes=changes):
                parts = case_model.build(**changes)
                for name in ("right_case", "left_case"):
                    self.assertEqual(len(parts[name].solids()), 1)
                    self.assertTrue(parts[name].is_valid)

    def test_invalid_dimensions_are_rejected(self) -> None:
        for changes in (
            {"switch_opening_mm": 12.0},
            {"wall_thickness_mm": 0.0},
            {"floor_z_mm": -5.0},
            {"bottom_plate_thickness_mm": 1.0},
            {"fit_clearance_mm": -0.1},
            {"row_spacing_mm": 15.0},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                case_model.build(**changes)


def _switch(key):
    """MX switch body and pins below the plate."""
    top = case_model.PLATE_TOP_MM
    body = Pos(0, 0, top - 2.5) * Box(13.8, 13.8, 5.0)
    return _plane(key) * (body + Pos(0, 0, top - 4.3) * Cylinder(6.0, 8.0))


def _keycap(key):
    bottom = case_model.KEYCAP_BOTTOM_MM + 0.05
    cap = loft(
        [Pos(0, 0, bottom) * Rectangle(18.1, 18.1), Pos(0, 0, bottom + 9.0) * Rectangle(13, 13)]
    )
    return _plane(key) * cap


def _plane(key) -> Plane:
    return Plane(origin=key.center, x_dir=key.x_axis, z_dir=key.normal)


def _overlap(shape, others) -> float:
    return sum(solid.volume for other in others for solid in (shape & other).solids())


if __name__ == "__main__":
    unittest.main()
