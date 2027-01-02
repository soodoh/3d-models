"""Tests for the handwired controller holder of the Charybdis Nano case."""

from __future__ import annotations

import unittest

from build123d import Box, Cylinder, Plane, Pos

from print_models.catalog import load_models
from print_models.models import charybdis_nano_case as nano
from print_models.models import charybdis_nano_controller_holder as model

WIDTH_MM, LENGTH_MM = 18.0, 33.0
GAP_MM = 0.25
FACE_Y_MM = model.PORT_FACE_Y_MM
OUTSIDE_Y_MM = nano.REAR_PLUG_Y_MM[1]


class CharybdisNanoControllerHolderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = model.build()
        cases = nano.build()
        # Undo the left half's mirroring so both halves share one coordinate frame.
        cls.halves = {
            side: {
                name: part if side == "right" else part.mirror(Plane.YZ)
                for name, part in (
                    ("holder", cls.parts[f"{side}_controller_holder"]),
                    ("case", cases[f"{side}_case"]),
                    ("plate", cases[f"{side}_bottom_plate"]),
                )
            }
            for side in ("right", "left")
        }

    def test_catalog_exposes_model(self) -> None:
        self.assertIn("charybdis_nano_controller_holder", load_models())

    def test_each_part_is_one_valid_solid(self) -> None:
        for name, part in self.parts.items():
            with self.subTest(part=name):
                self.assertEqual(len(part.solids()), 1)
                self.assertTrue(part.is_valid)

    def test_holder_slides_into_the_case_from_below(self) -> None:
        for side, half in self.halves.items():
            self.assertLess(_overlap(half["plate"], [half["holder"]]), 0.01)
            for drop_mm in (0.0, 1.0, 3.0, 6.0, 10.0, 15.0):
                with self.subTest(half=side, drop=drop_mm):
                    moved = Pos(0.0, 0.0, -drop_mm) * half["holder"]
                    self.assertLess(_overlap(half["case"], [moved]), 0.01)

    def test_electronics_and_plugs_fit(self) -> None:
        parts = {**_electronics(), **_plugs()}
        for side, half in self.halves.items():
            switches = [_switch(key) for key in nano.key_layout(side == "right").values()]
            for name, part in parts.items():
                with self.subTest(half=side, part=name):
                    self.assertLess(_overlap(part, [*half.values(), *switches]), 0.01)
        names = list(parts)
        for index, name in enumerate(names):
            with self.subTest(part=name):
                others = [parts[other] for other in names[index + 1 :]]
                self.assertLess(_overlap(parts[name], others), 0.01)

    def test_electronics_are_held_against_plugs_and_button_presses(self) -> None:
        # Each part must hit the holder soon after moving the way a plug or a press pushes it.
        electronics = _electronics()
        for side, half in self.halves.items():
            for name, (x, y, z) in (
                ("controller", (0, -0.6, 0)),
                ("controller", (0, 0.6, 0)),
                ("controller", (0, 0, -0.3)),
                ("controller", (0.6, 0, 0)),
                ("controller", (-0.6, 0, 0)),
                ("jack", (0, -0.6, 0)),
                ("jack", (0, 0.6, 0)),
                ("jack", (0, 0, -0.3)),
                ("jack", (0.6, 0, 0)),
                ("jack", (-0.6, 0, 0)),
                ("button", (0, -0.6, 0)),
                ("button", (0, 0, -0.3)),
            ):
                with self.subTest(half=side, part=name, move=(x, y, z)):
                    moved = Pos(x, y, z) * electronics[name]
                    self.assertGreater(_overlap(half["holder"], [moved]), 0.1)

    def test_jack_and_button_drop_in_from_above(self) -> None:
        electronics = _electronics()
        for side, half in self.halves.items():
            for name in ("jack", "button"):
                for lift_mm in (1.0, 3.0, 6.0, 10.0):
                    with self.subTest(half=side, part=name, lift=lift_mm):
                        moved = Pos(0.0, 0.0, lift_mm) * electronics[name]
                        self.assertLess(_overlap(half["holder"], [moved]), 0.01)

    def test_screws_reach_the_case_tabs(self) -> None:
        holes = {"right": nano.RIGHT_TAB_HOLES, "left": nano.LEFT_TAB_HOLES}
        for side, half in self.halves.items():
            for x, y, _ in holes[side]:
                shaft = Pos(x, y, -5.0) * Cylinder(2.0, 7.0)
                head_ring = Pos(x, y, -5.0) * (Cylinder(3.5, 1.0) - Cylinder(2.3, 1.0))
                with self.subTest(half=side, hole=(x, y)):
                    self.assertLess(_overlap(half["holder"], [shaft]), 0.01)
                    self.assertGreater(_overlap(half["holder"], [head_ring]), 15.0)

    def test_measured_sizes_still_build(self) -> None:
        for changes in (
            {"usb_center_mm": 2.4},
            {"controller_width_mm": 18.5, "jack_width_mm": 6.3, "fit_clearance_mm": 0.4},
            {"controller_length_mm": 35.0, "jack_length_mm": 14.0},
        ):
            parts = model.build(**changes)
            for side, half in self.halves.items():
                part = parts[f"{side}_controller_holder"]
                part = part if side == "right" else part.mirror(Plane.YZ)
                with self.subTest(changes=changes, half=side):
                    self.assertEqual(len(part.solids()), 1)
                    self.assertTrue(part.is_valid)
                    self.assertLess(_overlap(half["case"], [part]), 0.01)

    def test_invalid_dimensions_are_rejected(self) -> None:
        for changes in (
            {"controller_width_mm": 21.0},
            {"usb_center_mm": 4.0},
            {"jack_length_mm": 20.0},
            {"fit_clearance_mm": 0.0},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                model.build(**changes)


def _electronics():
    """The controller with its USB-C port, the upside-down jack, and the reset button."""
    x = model.controller_center_x(WIDTH_MM, GAP_MM)
    bottom = model.BOARD_BOTTOM_Z_MM + 0.02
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

    x = model.jack_center_x(WIDTH_MM, 6.1, GAP_MM)
    z = model.JACK_CENTER_Z_MM + 0.02
    jack = _block((x - 3.05, x + 3.05), (front - 12.1, front), (z - 2.5, z + 2.5))
    jack += _rod(x, z, 2.5, front, front + 2.0)
    jack += _block((x - 2.5, x + 2.5), (front - 11, front - 2), (z + 2.5, z + 6.0))

    x = model.BUTTON_X_MM
    z = model.BUTTON_BOTTOM_Z_MM + 2.02
    back = model.BUTTON_BACK_Y_MM + 0.05
    button = _block((x - 2, x + 2), (back, back + 1.0), (z - 2, z + 2))
    button += _rod(x, z, 1.0, back + 1.0, back + 1.5)
    button += _block((x - 3.1, x + 3.1), (back, back + 0.3), (z - 2, z + 2))
    return {"controller": controller, "jack": jack, "button": button}


def _plugs():
    """Cable plugs pushed in against the skin, and a paperclip through the button hole."""
    start, end = FACE_Y_MM + model.SKIN_MM + 0.7, OUTSIDE_Y_MM + 15.0
    usb_x = model.controller_center_x(WIDTH_MM, GAP_MM)
    usb_z = model.BOARD_BOTTOM_Z_MM + 0.8
    jack_x = model.jack_center_x(WIDTH_MM, 6.1, GAP_MM)
    button_z = model.BUTTON_BOTTOM_Z_MM + model.BUTTON_MM / 2.0
    return {
        "usb plug": _block((usb_x - 6.0, usb_x + 6.0), (start, end), (usb_z - 3.25, usb_z + 3.25)),
        "audio plug": _rod(jack_x, model.JACK_CENTER_Z_MM, 4.25, start, end),
        "paperclip": _rod(model.BUTTON_X_MM, button_z, 0.5, model.BUTTON_FACE_Y_MM, end),
    }


def _rod(x, z, radius, y_min, y_max):
    plane = Plane(origin=(x, (y_min + y_max) / 2.0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return plane * Cylinder(radius, y_max - y_min)


def _block(x, y, z):
    size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    return Pos(sum(x) / 2.0, sum(y) / 2.0, sum(z) / 2.0) * Box(*size)


def _switch(key):
    """MX switch body and pins below the plate."""
    body = Pos(0, 0, -2.5) * Box(13.8, 13.8, 5.0) + Pos(0, 0, -4.3) * Cylinder(6.0, 8.0)
    return Plane(origin=key.center, x_dir=key.x_axis, z_dir=key.normal) * body


def _overlap(shape, others) -> float:
    return sum(solid.volume for other in others for solid in (shape & other).solids())


if __name__ == "__main__":
    unittest.main()
