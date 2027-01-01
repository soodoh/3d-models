"""Tests for the parametric Charybdis Nano case."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

from build123d import Box, Cylinder, Plane, Pos, Rectangle, Sphere, Vector, loft

from print_models.catalog import load_models
from print_models.models import charybdis_nano_case as case_model
from print_models.models import charybdis_trackball_mount as trackball_model

# (part, volume, relative tolerance, bounding box minimum, bounding box maximum)
UPSTREAM_PARTS = (
    ("right_case", 49029.5, 0.03, (-115.03, -58.05, -8.0), (12.94, 70.02, 38.24)),
    ("left_case", 42341.5, 0.02, (-115.03, -50.84, -8.0), (12.94, 70.02, 34.01)),
    ("right_bottom_plate", 8999.9, 0.015, (-114.23, -55.21, -10.0), (11.44, 68.52, -8.0)),
    ("left_bottom_plate", 9256.6, 0.015, (-114.23, -50.04, -10.0), (11.44, 68.52, -8.0)),
)
# (half, point inside the wall, point outside it), in right-half coordinates.
WALL_POINTS = (
    ("right", (-73.0, -44.0, 8.0), (-73.0, -44.0, 12.0)),
    ("right", (-73.0, -44.0, 8.0), (-73.0, -44.0, 1.0)),
    ("right", (-64.0, -54.0, 13.0), (-66.0, -54.0, 17.0)),
    ("right", (-99.0, -7.0, 5.0), (-98.0, -7.0, 14.0)),
    ("left", (-99.0, -3.0, 3.0), (-98.0, -3.0, 12.0)),
    ("left", (-99.0, 10.0, 14.0), (-104.0, 10.0, 14.0)),
    ("left", (-28.0, 65.7, -5.0), (-28.0, 60.0, -5.0)),
)


class CharybdisNanoCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = case_model.build()
        # Undo the left half's mirroring so both halves share one coordinate frame.
        cls.halves = {
            "right": (cls.parts["right_case"], case_model.key_layout(True)),
            "left": (cls.parts["left_case"].mirror(Plane.YZ), case_model.key_layout(False)),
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
                # The mesh centers are halfway through the plate, below the switch's top face.
                key = self.halves["right"][1][position]
                middle = key.point(0.0, 0.0, -case_model.PLATE_MM / 2.0)
                self.assertLess(math.dist(middle, center), 2.2)

    def test_halves_match_the_upstream_size(self) -> None:
        # Volume and bounding box of the upstream v3 cases and flush bottom plates. The plates are
        # compared from their own underside, because upstream models them at another height.
        for name, volume, tolerance, minimum, maximum in UPSTREAM_PARTS:
            part = self.parts[name]
            if name.startswith("left"):
                part = part.mirror(Plane.YZ)
            box = part.bounding_box()
            with self.subTest(part=name):
                self.assertAlmostEqual(part.volume / volume, 1.0, delta=tolerance)
                for actual, expected in ((box.min, minimum), (box.max, maximum)):
                    self.assertLess(math.dist((actual.X, actual.Y, actual.Z), expected), 0.6)

    def test_walls_follow_the_upstream_surface(self) -> None:
        # Pairs of points just inside and just outside upstream's walls, from its sections.
        for name, inside, outside in WALL_POINTS:
            case = self.halves[name][0]
            with self.subTest(half=name, inside=inside):
                self.assertTrue(case.is_inside(Vector(*inside), 1e-6))
                self.assertFalse(case.is_inside(Vector(*outside), 1e-6))

    def test_switches_and_keycaps_clear_the_case(self) -> None:
        for name, (case, keys) in self.halves.items():
            envelopes = [
                envelope for key in keys.values() for envelope in (_switch(key), _keycap(key))
            ]
            with self.subTest(half=name):
                self.assertLess(_overlap(case, envelopes), 0.01)

    def test_keycaps_do_not_touch_each_other(self) -> None:
        for name, (_, keys) in self.halves.items():
            for first, second in combinations(keys.values(), 2):
                if math.dist(first.center, second.center) < 30.0:
                    with self.subTest(half=name, centers=(first.center, second.center)):
                        self.assertLess(_overlap(_keycap(first), [_keycap(second)]), 0.01)

    def test_every_switch_plate_is_solid_beside_its_opening(self) -> None:
        for name, (case, keys) in self.halves.items():
            for key in keys.values():
                for x, y in ((8.0, 0.0), (-8.0, 0.0), (0.0, 8.0), (0.0, -8.0)):
                    with self.subTest(half=name, center=key.center, side=(x, y)):
                        point = Vector(*key.point(x, y, -0.7))
                        self.assertTrue(case.is_inside(point, 1e-6))

    def test_ball_assembly_fits_inside_the_right_half(self) -> None:
        plane = Plane(
            origin=case_model.BALL_CENTER,
            x_dir=(case_model.BALL_AXIS[2], 0.0, -case_model.BALL_AXIS[0]),
            z_dir=case_model.BALL_AXIS,
        )
        parts = [plane * part for part in [*trackball_model.build().values(), Sphere(17.0)]]
        keys = self.halves["right"][1].values()
        neighbors = [shape(key) for key in keys for shape in (_switch, _keycap)]
        for name in ("right_case", "right_bottom_plate"):
            with self.subTest(part=name):
                self.assertLess(_overlap(self.parts[name], parts), 0.01)
        for part in parts:
            self.assertLess(_overlap(part, neighbors), 0.01)

    def test_rear_opening_takes_the_upstream_adapters(self) -> None:
        for name, (case, _) in self.halves.items():
            with self.subTest(half=name):
                self.assertFalse(case.is_inside(Vector(-80.0, 65.0, 2.0), 1e-6))
                for (x, y), _ in case_model.ADAPTER_TABS:
                    self.assertFalse(case.is_inside(Vector(x, y, -2.0), 1e-6))
                    self.assertTrue(case.is_inside(Vector(x, y - 4.0, -2.0), 1e-6))

    def test_rear_opening_edges_match_upstream(self) -> None:
        # (point, whether upstream is solid there), about 0.15 mm to each side of its edges.
        points = (
            ((-93.25, 64.0, 0.5), True),
            ((-92.9, 64.0, 0.5), False),
            ((-91.65, 65.3, 2.3), True),
            ((-91.25, 65.3, 2.3), False),
            ((-92.0, 64.0, 2.3), False),
            ((-63.73, 63.0, 4.5), False),
            ((-62.88, 64.0, 2.0), False),
            ((-62.58, 64.0, -2.0), True),
            ((-62.95, 60.0, -2.0), False),
            ((-62.65, 60.0, -2.0), True),
        )
        for name, (case, _) in self.halves.items():
            for point, solid in points:
                with self.subTest(half=name, point=point):
                    self.assertEqual(case.is_inside(Vector(*point), 1e-6), solid)

    def test_clip_notches_match_upstream(self) -> None:
        for name, (case, keys) in self.halves.items():
            for position, key in keys.items():
                front_notch = not (name == "right" and isinstance(position, str))
                for y, solid in ((7.2, False), (-7.2, not front_notch)):
                    with self.subTest(half=name, key=position, y=y):
                        point = Vector(*key.point(0.0, y, -2.5))
                        self.assertEqual(case.is_inside(point, 1e-6), solid)

    def test_bottom_plate_screws_line_up_with_inserts(self) -> None:
        halves = (("right", case_model.RIGHT_SCREWS), ("left", case_model.LEFT_SCREWS))
        for side, screws in halves:
            plate = self.parts[f"{side}_bottom_plate"]
            if side == "left":
                plate = plate.mirror(Plane.YZ)
            case = self.halves[side][0]
            for x, y in screws:
                with self.subTest(half=side, screw=(x, y)):
                    self.assertFalse(plate.is_inside(Vector(x, y, -9.0), 1e-6))
                    self.assertFalse(case.is_inside(Vector(x, y, -6.0), 1e-6))
                    walls = [
                        case.is_inside(Vector(x + dx, y + dy, -6.0), 1e-6)
                        for dx, dy in ((3.4, 0), (-3.4, 0), (0, 3.4), (0, -3.4))
                    ]
                    self.assertTrue(all(walls))

    def test_bottom_plates_touch_but_do_not_enter_the_cases(self) -> None:
        for side in ("right", "left"):
            with self.subTest(side=side):
                case, plate = self.parts[f"{side}_case"], self.parts[f"{side}_bottom_plate"]
                self.assertLess(_overlap(case, [plate]), 0.01)
                self.assertAlmostEqual(
                    case.bounding_box().min.Z, plate.bounding_box().max.Z, places=4
                )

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

    def test_adjusted_fits_still_build(self) -> None:
        for changes in (
            {"switch_opening_mm": 14.1, "insert_hole_diameter_mm": 5.8},
            {"bottom_plate_thickness_mm": 3.0},
        ):
            with self.subTest(changes=changes):
                for part in case_model.build(**changes).values():
                    self.assertEqual(len(part.solids()), 1)
                    self.assertTrue(part.is_valid)

    def test_invalid_dimensions_are_rejected(self) -> None:
        for changes in (
            {"switch_opening_mm": 12.0},
            {"insert_hole_diameter_mm": 7.0},
            {"bottom_plate_thickness_mm": 1.0},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                case_model.build(**changes)


def _switch(key):
    """MX switch body and pins below the plate."""
    top = 0.0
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
