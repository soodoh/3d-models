"""Tests for the upstream-shaped keys and walls of the Charybdis Nano."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

from build123d import Box, Cylinder, Plane, Pos, Rectangle, Vector, loft

from print_models.models import _charybdis_nano_shell as case_model

# (half, point inside the wall, point outside it), in right-half coordinates.
WALL_POINTS = (
    ("right", (-73.0, -44.0, 8.0), (-73.0, -44.0, 12.0)),
    ("right", (-73.0, -44.0, 8.0), (-73.0, -44.0, 1.0)),
    ("right", (-64.0, -54.0, 13.0), (-66.0, -54.0, 17.0)),
    ("right", (-99.0, -7.0, 5.0), (-98.0, -7.0, 14.0)),
    ("left", (-99.0, 10.0, 14.0), (-104.0, 10.0, 14.0)),
    ("left", (-28.0, 65.7, -5.0), (-28.0, 60.0, -5.0)),
)


class CharybdisNanoShellTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.halves = {
            side: (case_model.build_half(has_ball, 13.9, 2.75), case_model.key_layout(has_ball))
            for side, has_ball in (("right", True), ("left", False))
        }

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

    def test_walls_follow_the_upstream_surface(self) -> None:
        # Pairs of points just inside and just outside upstream's walls, from its sections.
        for name, inside, outside in WALL_POINTS:
            case = self.halves[name][0]
            with self.subTest(half=name, inside=inside):
                self.assertTrue(case.is_inside(Vector(*inside), 1e-6))
                self.assertFalse(case.is_inside(Vector(*outside), 1e-6))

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
