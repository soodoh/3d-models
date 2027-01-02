"""Tests for the combined Charybdis Nano model, in both variants."""

from __future__ import annotations

import unittest
from collections import Counter

from build123d import Box, Cylinder, Plane, Pos, Rectangle, Sphere, loft

from print_models.catalog import load_models
from print_models.models import _charybdis_nano_enclosure as enclosure
from print_models.models import _charybdis_nano_holder as holder
from print_models.models import _charybdis_nano_shell as nano
from print_models.models import _charybdis_nano_trackball as trackball
from print_models.models import charybdis_nano as model

WIDTH_MM, LENGTH_MM = 18.0, 33.0
GAP_MM = 0.25
FACE_Y_MM = holder.PORT_FACE_Y_MM
OUTSIDE_Y_MM = nano.REAR_PLUG_Y_MM[1]
CASE_PARTS = ("case", "bottom_plate", "controller_holder")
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


class VariantTests:
    """Checks that both variants must pass."""

    variant = ""

    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = model.build(variant=cls.variant)
        # Undo the left half's mirroring so both halves share one coordinate frame.
        cls.halves = {
            side: {
                name: cls.parts[f"{cls.variant}_{side}_{name}"]
                if side == "right"
                else cls.parts[f"{cls.variant}_{side}_{name}"].mirror(Plane.YZ)
                for name in CASE_PARTS
            }
            for side in ("right", "left")
        }
        cls.electronics = _electronics(cls.variant)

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
            case, plate, mount = half.values()
            for name, first, second in (
                ("case and plate", case, plate),
                ("case and holder", case, mount),
                ("plate and holder", plate, mount),
            ):
                with self.subTest(half=side, parts=name):
                    self.assertLess(_overlap(first, [second]), 0.01)

    def test_switches_and_keycaps_clear_everything(self) -> None:
        for side, half in self.halves.items():
            keys = nano.key_layout(side == "right").values()
            switches = [_switch(key) for key in keys]
            with self.subTest(half=side):
                self.assertLess(_overlap(half["case"], [_keycap(key) for key in keys]), 0.01)
                for part in half.values():
                    self.assertLess(_overlap(part, switches), 0.01)

    def test_electronics_and_plugs_fit(self) -> None:
        parts = {**self.electronics, **_plugs(self.variant)}
        names = list(parts)
        for side, half in self.halves.items():
            switches = [_switch(key) for key in nano.key_layout(side == "right").values()]
            for name, part in parts.items():
                with self.subTest(half=side, part=name):
                    self.assertLess(_overlap(part, [*half.values(), *switches]), 0.01)
        for index, name in enumerate(names):
            with self.subTest(part=name):
                others = [parts[other] for other in names[index + 1 :]]
                self.assertLess(_overlap(parts[name], others), 0.01)

    def test_electronics_are_held_against_plugs_and_button_presses(self) -> None:
        # Each part must hit the holder soon after moving the way a plug or a press pushes it.
        for side, half in self.halves.items():
            for name, (x, y, z) in (
                ("controller", (0, -0.6, 0)),
                ("controller", (0, 0.6, 0)),
                ("controller", (0, 0, -0.3)),
                ("controller", (0.6, 0, 0)),
                ("controller", (-0.6, 0, 0)),
                ("button", (0, -0.6, 0)),
                ("button", (0, 0, -0.3)),
                *self.port_pushes,
            ):
                with self.subTest(half=side, part=name, move=(x, y, z)):
                    moved = Pos(x, y, z) * self.electronics[name]
                    self.assertGreater(_overlap(half["controller_holder"], [moved]), 0.1)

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

    def test_holder_slides_in_from_below(self) -> None:
        for side, half in self.halves.items():
            for drop_mm in (1.0, 3.0, 6.0, 10.0, 15.0):
                with self.subTest(half=side, drop=drop_mm):
                    moved = Pos(0.0, 0.0, -drop_mm) * half["controller_holder"]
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

    def test_screws_reach_the_case_tabs(self) -> None:
        holes = {"right": nano.RIGHT_TAB_HOLES, "left": nano.LEFT_TAB_HOLES}
        for side, half in self.halves.items():
            for x, y, _ in holes[side]:
                shaft = Pos(x, y, -6.0) * Cylinder(2.0, 8.0)
                head_ring = Pos(x, y, -5.0) * (Cylinder(3.5, 1.0) - Cylinder(2.3, 1.0))
                with self.subTest(half=side, hole=(x, y)):
                    self.assertLess(_overlap(half["controller_holder"], [shaft]), 0.01)
                    self.assertGreater(_overlap(half["controller_holder"], [head_ring]), 15.0)

    def test_bottom_plate_screws_line_up_with_inserts(self) -> None:
        floor = enclosure.FLOOR_Z_MM
        for side, screws in (("right", nano.RIGHT_SCREWS), ("left", nano.LEFT_SCREWS)):
            for x, y in screws:
                shaft = Pos(x, y, floor + 1.0) * Cylinder(2.0, 9.0)
                wall = Pos(x, y, floor + 2.0) * (Cylinder(3.5, 1.0) - Cylinder(3.0, 1.0))
                with self.subTest(half=side, screw=(x, y)):
                    self.assertLess(_overlap(shaft, self.halves[side].values()), 0.01)
                    self.assertAlmostEqual(
                        _overlap(self.halves[side]["case"], [wall]), wall.volume, delta=0.01
                    )


class WiredTests(VariantTests, unittest.TestCase):
    variant = "wired"
    port_pushes = (
        ("jack", (0, -0.6, 0)),
        ("jack", (0, 0.6, 0)),
        ("jack", (0, 0, -0.3)),
        ("jack", (0.6, 0, 0)),
        ("jack", (-0.6, 0, 0)),
    )

    def test_jack_and_button_drop_in_from_above(self) -> None:
        for side, half in self.halves.items():
            for name in ("jack", "button"):
                for lift_mm in (1.0, 3.0, 6.0, 10.0, 16.0):
                    with self.subTest(half=side, part=name, lift=lift_mm):
                        moved = Pos(0.0, 0.0, lift_mm) * self.electronics[name]
                        self.assertLess(_overlap(half["controller_holder"], [moved]), 0.01)

    def test_side_beside_the_index_column_is_closed(self) -> None:
        # Look in from the side, where the wireless variant has its display.
        for side, half in self.halves.items():
            for y in (-2.0, 10.0, 25.0, 40.0, 55.0):
                for z in (-10.0, 0.0, 6.0, 12.0, 17.0):
                    probe = Plane(origin=(-98.0, y, z), z_dir=(1, 0, 0)) * Cylinder(0.2, 16.0)
                    with self.subTest(half=side, point=(y, z)):
                        self.assertGreater(_overlap(half["case"], [probe]), 0.05)

    def test_measured_sizes_still_fit(self) -> None:
        for changes in (
            {"usb_center_mm": 2.4},
            {"controller_width_mm": 18.5, "jack_width_mm": 6.3, "fit_clearance_mm": 0.4},
            {"controller_length_mm": 35.0, "jack_length_mm": 14.0},
        ):
            parts = model.build(part="controller", **changes)
            for side, half in self.halves.items():
                part = parts[f"wired_{side}_controller_holder"]
                part = part if side == "right" else part.mirror(Plane.YZ)
                with self.subTest(changes=changes, half=side):
                    self.assertEqual(len(part.solids()), 1)
                    self.assertTrue(part.is_valid)
                    self.assertLess(_overlap(half["case"], [part]), 0.01)


class WirelessTests(VariantTests, unittest.TestCase):
    variant = "wireless"
    port_pushes = (
        ("power switch", (0, 0.6, 0)),
        ("power switch", (0.6, 0, 0)),
        ("power switch", (-0.6, 0, 0)),
        ("power switch", (0, 0, -0.3)),
    )

    def test_display_and_battery_fit(self) -> None:
        retainer = _retainer(self.parts["wireless_display_retainer"])
        display, battery = _display(), _battery()
        for side, half in self.halves.items():
            switches = [_switch(key) for key in nano.key_layout(side == "right").values()]
            inside = [*half.values(), *switches, *self.electronics.values()]
            with self.subTest(half=side):
                self.assertLess(_overlap(display, [*inside, retainer, battery]), 0.01)
                self.assertLess(_overlap(battery, [*inside, retainer]), 0.01)
                self.assertLess(_overlap(retainer, inside), 0.01)

    def test_display_window_shows_the_visible_area(self) -> None:
        # Visible area of the nice!view, measured from the board's pin end.
        visible = Pos((4.6 + 29.9) / 2.0 - 18.0, 0.0, 0.0) * Box(25.2, 10.7, 6.0)
        for side, half in self.halves.items():
            with self.subTest(half=side):
                self.assertLess(_overlap(half["case"], [enclosure.display_plane() * visible]), 0.01)


class CharybdisNanoTests(unittest.TestCase):
    def test_catalog_exposes_one_charybdis_model(self) -> None:
        names = [name for name in load_models() if name.startswith("charybdis")]
        self.assertEqual(names, ["charybdis_nano"])

    def test_groups_cover_every_part_once(self) -> None:
        for variant in model.VARIANTS:
            groups = [part for part in model.PARTS if part != "all"]
            if variant == "wired":
                groups.remove("display")
            names = [name for group in groups for name in model.build(variant=variant, part=group)]
            with self.subTest(variant=variant):
                self.assertEqual(len(names), len(set(names)))
                self.assertEqual(len(names), 10 if variant == "wired" else 11)

    def test_invalid_options_are_rejected(self) -> None:
        for changes in (
            {"variant": "bluetooth"},
            {"part": "lid"},
            {"variant": "wired", "part": "display"},
            {"switch_opening_mm": 12.0},
            {"insert_hole_diameter_mm": 7.0},
            {"bottom_plate_thickness_mm": 1.0},
            {"battery_length_mm": 38.0},
            {"battery_width_mm": 31.0},
            {"fit_clearance_mm": 0.0},
            {"part": "controller", "controller_width_mm": 21.0},
            {"part": "controller", "usb_center_mm": 4.0},
            {"part": "controller", "jack_length_mm": 20.0},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                model.build(**changes)


def _electronics(variant):
    """The controller with its USB-C port, the reset button, and the jack or power switch."""
    x = holder.controller_center_x(WIDTH_MM, GAP_MM)
    bottom = holder.BOARD_BOTTOM_Z_MM + 0.02
    front = FACE_Y_MM - 0.05
    usb_z = bottom + 0.8
    controller = _block((x - 9, x + 9), (front - LENGTH_MM, front), (bottom, bottom + 1.6))
    # Parts on top, and the solder and wire tails below both rows of pins.
    controller += _block((x - 7, x + 7), (front - 31, front - 7), (bottom, bottom + 3.2))
    controller += _block((x - 4.6, x + 4.6), (front - 6, front + 1.3), (usb_z - 1.6, usb_z + 1.6))
    for side in (-1, 1):
        row = x + side * 7.62
        controller += _block(
            (row - 0.9, row + 0.9), (front - 31.5, front - 2.0), (bottom - 1.8, bottom)
        )

    x = holder.BUTTON_X_MM
    z = holder.BUTTON_BOTTOM_Z_MM + 2.02
    back = holder.BUTTON_BACK_Y_MM + 0.05
    button = _block((x - 2, x + 2), (back, back + 1.0), (z - 2, z + 2))
    button += _rod(x, z, 1.0, back + 1.0, back + 1.5)
    button += _block((x - 3.1, x + 3.1), (back, back + 0.3), (z - 2, z + 2))
    parts = {"controller": controller, "button": button}
    if variant == "wireless":
        x, z = holder.SWITCH_X_MM, holder.SWITCH_Z_MM
        face = holder.SWITCH_FACE_Y_MM - 0.05
        switch = _block((x - 4.3, x + 4.3), (face - 3.5, face), (z - 1.85, z + 1.85))
        switch += _block((x - 1.7, x + 1.7), (face, face + 4.0), (z - 0.75, z + 0.75))
        switch += _block((x - 3.0, x + 3.0), (face - 7.5, face - 3.5), (z - 0.3, z + 0.3))
        return parts | {"power switch": switch}

    x = holder.jack_center_x(WIDTH_MM, 6.1, GAP_MM)
    z = holder.JACK_CENTER_Z_MM + 0.02
    jack = _block((x - 3.05, x + 3.05), (front - 12.1, front), (z - 2.5, z + 2.5))
    jack += _rod(x, z, 2.5, front, front + 2.0)
    jack += _block((x - 2.5, x + 2.5), (front - 11, front - 2), (z + 2.5, z + 6.0))
    return parts | {"jack": jack}


def _plugs(variant):
    """Cable plugs pushed in against the skin, and a paperclip through the button hole."""
    start, end = FACE_Y_MM + holder.SKIN_MM + 0.7, OUTSIDE_Y_MM + 15.0
    usb_x = holder.controller_center_x(WIDTH_MM, GAP_MM)
    usb_z = holder.BOARD_BOTTOM_Z_MM + 0.8
    jack_x = holder.jack_center_x(WIDTH_MM, 6.1, GAP_MM)
    button_z = holder.BUTTON_BOTTOM_Z_MM + holder.BUTTON_MM / 2.0
    plugs = {
        "usb plug": _block((usb_x - 6.0, usb_x + 6.0), (start, end), (usb_z - 3.25, usb_z + 3.25)),
        "paperclip": _rod(holder.BUTTON_X_MM, button_z, 0.5, holder.BUTTON_FACE_Y_MM, end),
    }
    if variant == "wired":
        plugs["audio plug"] = _rod(jack_x, holder.JACK_CENTER_Z_MM, 4.25, start, end)
    return plugs


def _display():
    """A nice!view board, its glass, and the parts on its back."""
    top = -enclosure.DISPLAY_SKIN_MM
    board = Pos(0, 0, top - 0.9 - 0.5) * Box(36.2, 14.2, 1.0)
    board += Pos(-0.5, 0, top - 0.45) * Box(31.0, 14.0, 0.9)
    board += Pos(0, 0, top - 2.4) * Box(33.0, 10.5, 1.0)
    return enclosure.display_plane() * board


def _battery():
    """A 502530 cell with its protection board."""
    x, y = enclosure.BATTERY_CORNER
    floor = enclosure.FLOOR_Z_MM
    return _block((x + 0.2, x + 25.8), (y + 0.1, y + 31.9), (floor, floor + 5.5))


def _retainer(part):
    """Place the printed retainer against the back of a display board."""
    back = enclosure.DISPLAY_SKIN_MM + enclosure.DISPLAY_GLASS_MM + enclosure.DISPLAY_PCB_MM
    return enclosure.display_plane() * (Pos(0.0, 0.0, -back - enclosure.RETAINER_MM) * part)


def _rod(x, z, radius, y_min, y_max):
    plane = Plane(origin=(x, (y_min + y_max) / 2.0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return plane * Cylinder(radius, y_max - y_min)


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
