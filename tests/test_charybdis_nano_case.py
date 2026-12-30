"""Tests for the parametric Charybdis Nano case."""

from __future__ import annotations

import math
import unittest
from itertools import combinations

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
            "right": (cls.parts["right_case"].val(), cls.thumbs[:2]),
            "left": (cls.parts["left_case"].val().mirror("YZ"), cls.thumbs),
        }

    def test_catalog_exposes_model(self) -> None:
        self.assertIn("charybdis_nano_case", load_models())

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids().vals()), 1)
                self.assertTrue(part.val().isValid())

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
        import cadquery as cq

        for name, (case, thumbs) in self.halves.items():
            for key in [*self.grid.values(), *thumbs]:
                for x, y in ((8.0, 0.0), (-8.0, 0.0), (0.0, 8.0), (0.0, -8.0)):
                    with self.subTest(half=name, center=key.center, side=(x, y)):
                        point = cq.Vector(*key.point(x, y, case_model.PLATE_TOP_MM - 0.7))
                        self.assertTrue(case.isInside(point, 1e-6))

    def test_ball_assembly_fits_inside_the_right_half(self) -> None:
        import cadquery as cq

        plane = cq.Plane(
            origin=case_model.BALL_CENTER,
            xDir=(case_model.BALL_AXIS[2], 0.0, -case_model.BALL_AXIS[0]),
            normal=case_model.BALL_AXIS,
        )
        parts = [part.val() for part in trackball_model.build().values()]
        parts.append(cq.Workplane("XY").sphere(17.0).val())
        parts = [part.moved(cq.Location(plane)) for part in parts]
        neighbors = [_switch(key) for key in [*self.grid.values(), *self.thumbs[:2]]]
        neighbors += [_keycap(key) for key in [*self.grid.values(), *self.thumbs[:2]]]
        for name in ("right_case", "right_bottom_plate", "right_controller_holder"):
            with self.subTest(part=name):
                self.assertLess(_overlap(self.parts[name].val(), parts), 0.01)
        for part in parts:
            self.assertLess(_overlap(part, neighbors), 0.01)

    def test_controller_holder_fits_the_rear_opening(self) -> None:
        for side in ("right", "left"):
            holder = self.parts[f"{side}_controller_holder"].val()
            others = [self.parts[f"{side}_{part}"].val() for part in ("case", "bottom_plate")]
            with self.subTest(side=side):
                self.assertLess(_overlap(holder, others), 0.01)

    def test_bottom_plate_screws_line_up_with_inserts(self) -> None:
        import cadquery as cq

        plate = self.parts["right_bottom_plate"].val()
        case = self.parts["right_case"].val()
        for x, y in case_model.screw_positions(True, self.grid, self.thumbs):
            with self.subTest(screw=(x, y)):
                self.assertFalse(plate.isInside(cq.Vector(x, y, -15.0), 1e-6))
                self.assertFalse(case.isInside(cq.Vector(x, y, -12.0), 1e-6))
                self.assertTrue(case.isInside(cq.Vector(x, y, -6.5), 1e-6))

    def test_exported_cases_are_closed_meshes(self) -> None:
        for name in ("right_case", "left_case"):
            vertices, triangles = self.parts[name].val().tessellate(0.1, 0.1)
            points = [tuple(round(value, 5) for value in v.toTuple()) for v in vertices]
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
                    self.assertEqual(len(parts[name].solids().vals()), 1)
                    self.assertTrue(parts[name].val().isValid())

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
    import cadquery as cq

    plane = cq.Plane(origin=key.center, xDir=key.x_axis, normal=key.normal)
    top = case_model.PLATE_TOP_MM
    body = cq.Workplane(plane).workplane(offset=top - 5.0).rect(13.8, 13.8).extrude(5.0)
    pins = cq.Workplane(plane).workplane(offset=top - 8.3).circle(6.0).extrude(8.0)
    return body.union(pins).val()


def _keycap(key):
    import cadquery as cq

    plane = cq.Plane(origin=key.center, xDir=key.x_axis, normal=key.normal)
    cap = cq.Workplane(plane).workplane(offset=case_model.KEYCAP_BOTTOM_MM + 0.05)
    return cap.rect(18.1, 18.1).workplane(offset=9.0).rect(13.0, 13.0).loft().val()


def _overlap(shape, others) -> float:
    return sum(shape.intersect(other).Volume() for other in others)


if __name__ == "__main__":
    unittest.main()
