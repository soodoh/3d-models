"""Tests for the enclosed wireless Charybdis Nano case."""

from __future__ import annotations

import unittest
from collections import Counter

from build123d import Box, Cylinder, Plane, Pos, Rectangle, Sphere, loft

from print_models.catalog import load_models
from print_models.models import charybdis_nano_case as nano
from print_models.models import charybdis_nano_wireless_case as model
from print_models.models import charybdis_trackball_mount as trackball

# Places in the upstream case that are open from above, as (x, y) in right-half coordinates.
CLOSED_ABOVE = (
    (-55.2, 27.0),
    (-35.5, 27.0),
    (-12.5, 15.0),
    (-74.0, 5.0),
    (8.8, 15.0),
    (8.8, 35.0),
    (-88.0, -11.0),
    (-78.0, -9.0),
    (-96.0, 19.0),
)


class CharybdisNanoWirelessCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = model.build()
        # Undo the left half's mirroring so both halves share one coordinate frame.
        cls.halves = {
            side: {
                name: cls.parts[f"{side}_{name}"]
                if side == "right"
                else cls.parts[f"{side}_{name}"].mirror(Plane.YZ)
                for name in ("case", "bottom_plate", "controller_tray")
            }
            for side in ("right", "left")
        }

    def test_catalog_exposes_model(self) -> None:
        self.assertIn("charybdis_nano_wireless_case", load_models())

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids()), 1)
                self.assertTrue(part.is_valid)

    def test_exported_meshes_are_closed(self) -> None:
        for name, part in self.parts.items():
            vertices, triangles = part.tessellate(0.1, 0.1)
            points = [tuple(round(value, 5) for value in v) for v in vertices]
            edges: Counter[frozenset] = Counter()
            for triangle in triangles:
                corners = [points[index] for index in triangle]
                if len(set(corners)) == 3:
                    edges.update(
                        frozenset(edge)
                        for edge in zip(corners, corners[1:] + corners[:1], strict=True)
                    )
            with self.subTest(part=name):
                self.assertEqual([edge for edge, count in edges.items() if count != 2], [])

    def test_printed_parts_do_not_overlap(self) -> None:
        for side, half in self.halves.items():
            case, plate, tray = half.values()
            retainer = _retainer(self.parts["display_retainer"])
            for name, first, second in (
                ("case and plate", case, plate),
                ("case and tray", case, tray),
                ("plate and tray", plate, tray),
                ("case and retainer", case, retainer),
                ("tray and retainer", tray, retainer),
            ):
                with self.subTest(half=side, parts=name):
                    self.assertLess(_overlap(first, [second]), 0.01)

    def test_switches_and_keycaps_clear_everything(self) -> None:
        retainer = _retainer(self.parts["display_retainer"])
        for side, half in self.halves.items():
            keys = nano.key_layout(side == "right").values()
            switches = [_switch(key) for key in keys]
            with self.subTest(half=side):
                self.assertLess(_overlap(half["case"], switches), 0.01)
                self.assertLess(_overlap(half["case"], [_keycap(key) for key in keys]), 0.01)
                for part in (half["bottom_plate"], half["controller_tray"], retainer):
                    self.assertLess(_overlap(part, switches), 0.01)

    def test_electronics_fit_together_inside_each_half(self) -> None:
        electronics = {
            "controller": _controller(),
            "display": _display(),
            "battery": _battery(),
        }
        retainer = _retainer(self.parts["display_retainer"])
        for side, half in self.halves.items():
            switches = [_switch(key) for key in nano.key_layout(side == "right").values()]
            for name, item in electronics.items():
                others = [part for key, part in electronics.items() if key != name]
                with self.subTest(half=side, item=name):
                    self.assertLess(
                        _overlap(item, [*half.values(), retainer, *switches, *others]), 0.01
                    )

    def test_display_window_shows_the_visible_area(self) -> None:
        # Visible area of the nice!view, measured from the board's pin end.
        visible = Pos((4.6 + 29.9) / 2.0 - 18.0, 0.0, 0.0) * Box(25.2, 10.7, 6.0)
        for side, half in self.halves.items():
            with self.subTest(half=side):
                self.assertLess(_overlap(half["case"], [model.display_plane() * visible]), 0.01)

    def test_trackball_parts_fit_the_enclosed_right_half(self) -> None:
        plane = Plane(
            origin=nano.BALL_CENTER,
            x_dir=(nano.BALL_AXIS[2], 0.0, -nano.BALL_AXIS[0]),
            z_dir=nano.BALL_AXIS,
        )
        parts = [plane * part for part in [*trackball.build().values(), Sphere(17.0)]]
        for name, part in self.halves["right"].items():
            with self.subTest(part=name):
                self.assertLess(_overlap(part, parts), 0.01)

    def test_tray_slides_in_from_below(self) -> None:
        for side, half in self.halves.items():
            for drop_mm in (1.0, 3.0, 6.0, 10.0, 15.0):
                with self.subTest(half=side, drop=drop_mm):
                    moved = Pos(0.0, 0.0, -drop_mm) * half["controller_tray"]
                    self.assertLess(_overlap(half["case"], [moved]), 0.01)

    def test_gaps_in_the_upstream_case_are_closed(self) -> None:
        for side, half in self.halves.items():
            for x, y in CLOSED_ABOVE:
                probe = Pos(x, y, 20.0) * Cylinder(0.2, 60.0)
                with self.subTest(half=side, point=(x, y)):
                    self.assertGreater(_overlap(half["case"], [probe]), 0.05)

    def test_wires_can_reach_the_trackball_sensor(self) -> None:
        passage = Pos(-43.0, -8.0, -11.5) * Box(12.0, 15.0, 4.0)
        self.assertLess(_overlap(self.halves["right"]["case"], [passage]), 0.01)

    def test_invalid_dimensions_are_rejected(self) -> None:
        for changes in (
            {"battery_length_mm": 38.0},
            {"battery_width_mm": 31.0},
            {"fit_clearance_mm": -0.1},
            {"switch_opening_mm": 12.0},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                model.build(**changes)


def _controller():
    """A nice!nano with its USB port and parts, on two low-profile sockets with wire tails."""
    x = model.BOARD_CENTER_X_MM
    rear, bottom = model.BOARD_REAR_Y_MM, model.BOARD_BOTTOM_Z_MM
    board = _block((x - 9.0, x + 9.0), (rear - 33.3, rear), (bottom, bottom + 1.6))
    board += _block((x - 7.0, x + 7.0), (rear - 31.0, rear - 7.0), (bottom, bottom + 3.2))
    board += _block((x - 4.6, x + 4.6), (rear - 6.0, rear + 1.2), (bottom - 0.8, bottom + 2.4))
    for side in (-1, 1):
        row = x + side * model.SOCKET_ROW_MM
        front = rear - model.BOARD_MM[0] + 0.5
        board += _block((row - 1.25, row + 1.25), (front, front + 30.5), (bottom - 3.1, bottom))
        board += _block((row - 0.3, row + 0.3), (front + 2, front + 28), (bottom - 6.0, bottom))
    return board


def _display():
    """A nice!view board, its glass, and the parts on its back."""
    top = -model.DISPLAY_SKIN_MM
    board = Pos(0, 0, top - 0.9 - 0.5) * Box(36.2, 14.2, 1.0)
    board += Pos(-0.5, 0, top - 0.45) * Box(31.0, 14.0, 0.9)
    board += Pos(0, 0, top - 2.4) * Box(33.0, 10.5, 1.0)
    return model.display_plane() * board


def _battery():
    """A 502530 cell with its protection board."""
    x, y = model.BATTERY_CORNER
    floor = model.FLOOR_Z_MM
    return _block((x + 0.2, x + 25.8), (y + 0.1, y + 31.9), (floor, floor + 5.5))


def _retainer(part):
    """Place the printed retainer against the back of a display board."""
    back = model.DISPLAY_SKIN_MM + model.DISPLAY_GLASS_MM + model.DISPLAY_PCB_MM
    return model.display_plane() * (Pos(0.0, 0.0, -back - model.RETAINER_MM) * part)


def _block(x, y, z):
    size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    return Pos(sum(x) / 2.0, sum(y) / 2.0, sum(z) / 2.0) * Box(*size)


def _switch(key):
    """MX switch body and pins below the plate."""
    body = Pos(0, 0, -2.5) * Box(13.8, 13.8, 5.0)
    return _plane(key) * (body + Pos(0, 0, -4.3) * Cylinder(6.0, 8.0))


def _keycap(key):
    """A keycap at rest."""
    bottom = nano.KEYCAP_BOTTOM_MM + 0.05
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
