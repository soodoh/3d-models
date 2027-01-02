"""Holder for a handwired nice!nano, audio jack, and reset button in the Charybdis Nano case."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from print_models.models import charybdis_nano_case as nano
from print_models.solids import cone_between, cylinders_at

if TYPE_CHECKING:
    from build123d import Part

NAME = "charybdis_nano_controller_holder"
DESCRIPTION = "Rear holders for a nice!nano, PJ-320A jack, and reset button in charybdis_nano_case."
PARAMETERS = {
    "controller_width_mm": 18.0,
    "controller_length_mm": 33.0,
    "usb_center_mm": 0.8,
    "jack_width_mm": 6.1,
    "jack_length_mm": 12.1,
    "fit_clearance_mm": 0.25,
}
PRINT_NOTES = (
    "Print flat, as exported, without supports. Measure the controller and the jack first: "
    "usb_center_mm is the height of the USB-C port's center above the underside of the controller "
    "board, and jack_length_mm leaves out the round nose. Solder the wires before mounting. Put "
    "the controller in with its parts facing up, front edge first, on 1 mm double-sided foam "
    "tape. The PJ-320A jack drops in upside down, with its legs facing up; fix it with a little "
    "hot glue. The 4x4x1.5 mm reset button slides in from above with its actuator facing out, and "
    "is pressed with a paperclip. Set an M4 heat-set insert (6 mm wide, 4-5 mm long) flush with "
    "the underside of each tab in the case; a 5 mm one pushes through the thin skin above the left "
    "half's blind hole. Attach each holder with two M4x8 countersunk screws before the bottom "
    "plate. Dimensions are derived from the Bastard Keyboards Charybdis Nano by Quentin Lebastard, "
    "CC BY-NC-SA 4.0; keep that attribution and license for redistributed derivatives."
)

WALL_MM = 1.2
BOTTOM_Z_MM = nano.BASE_Z_MM + 0.1
FLOOR_MM = 1.4
# The ports sit in pockets this far back in the rear plate, behind a skin of the second size.
PORT_FACE_Y_MM = 62.3
SKIN_MM = 1.4

# The right wall stays clear of the case's tab, so a wider controller moves everything else left.
TRAY_RIGHT_X_MM = -64.6
BOARD_BOTTOM_Z_MM = -4.1
BOARD_SLOT_MM = 2.0
BOARD_STOP_MM = 1.2
TAPE_MM = 1.0
# Half the distance between the controller's two rows of pins, less room for the solder.
PAD_HALF_WIDTH_MM = 6.0
USB_OPENING_MM = (9.8, 3.8)
USB_RECESS_MM = (12.4, 7.4)

JACK_CENTER_Z_MM = -3.0
JACK_HEIGHT_MM = 5.0
JACK_NOSE_RADIUS_MM = 2.7
JACK_NOSE_LENGTH_MM = 2.0
JACK_RECESS_RADIUS_MM = 4.5

BUTTON_X_MM = -67.9
BUTTON_MM = 4.2
BUTTON_LEGS_MM = 6.4
BUTTON_BOTTOM_Z_MM = -0.2
BUTTON_FACE_Y_MM = 62.7
BUTTON_BACK_Y_MM = 61.1
BUTTON_HOLE_RADIUS_MM = 0.9

POST_RADIUS_MM = 4.5
ARM_MM = 3.0
SCREW_RADIUS_MM = 2.2


def build(
    controller_width_mm: float = 18.0,
    controller_length_mm: float = 33.0,
    usb_center_mm: float = 0.8,
    jack_width_mm: float = 6.1,
    jack_length_mm: float = 12.1,
    fit_clearance_mm: float = 0.25,
) -> dict[str, Part]:
    """Build the holders for both halves."""
    from build123d import Plane

    for name, value, low, high in (
        ("controller_width_mm", controller_width_mm, 17.5, 18.5),
        ("controller_length_mm", controller_length_mm, 30.0, 36.0),
        ("usb_center_mm", usb_center_mm, 0.0, 2.4),
        ("jack_width_mm", jack_width_mm, 5.5, 6.3),
        ("jack_length_mm", jack_length_mm, 10.0, 15.0),
        ("fit_clearance_mm", fit_clearance_mm, 0.1, 0.4),
    ):
        if not low <= value <= high:
            raise ValueError(f"{name} must be between {low} and {high}")
    holders = [
        _build_holder(
            holes,
            controller_width_mm,
            controller_length_mm,
            usb_center_mm,
            jack_width_mm,
            jack_length_mm,
            fit_clearance_mm,
        )
        for holes in (nano.RIGHT_TAB_HOLES, nano.LEFT_TAB_HOLES)
    ]
    return {
        "right_controller_holder": holders[0],
        "left_controller_holder": holders[1].mirror(Plane.YZ),
    }


def controller_center_x(controller_width_mm: float, clearance_mm: float) -> float:
    return TRAY_RIGHT_X_MM - WALL_MM - clearance_mm - controller_width_mm / 2.0


def jack_center_x(controller_width_mm: float, jack_width_mm: float, clearance_mm: float) -> float:
    """Return the jack's center; the jack and the controller share one wall."""
    board_x = controller_center_x(controller_width_mm, clearance_mm)
    shared_wall_x = board_x - controller_width_mm / 2.0 - clearance_mm - WALL_MM
    return shared_wall_x - clearance_mm - jack_width_mm / 2.0


def _build_holder(
    tab_holes: Sequence[tuple[float, float, float]],
    board_width_mm: float,
    board_length_mm: float,
    usb_center_mm: float,
    jack_width_mm: float,
    jack_length_mm: float,
    gap_mm: float,
) -> Part:
    from print_models.gridfinity import box_between as box

    floor_mm = BOTTOM_Z_MM + FLOOR_MM
    plate_y, outside_y = nano.REAR_PLUG_Y_MM
    skin_y = PORT_FACE_Y_MM + SKIN_MM
    # Shapes that should join reach into the rear plate by this much.
    joint_y = plate_y + 0.5

    board_x = controller_center_x(board_width_mm, gap_mm)
    board_half = board_width_mm / 2.0 + gap_mm
    board_back = PORT_FACE_Y_MM - board_length_mm - gap_mm
    tray_x = (board_x - board_half - WALL_MM, TRAY_RIGHT_X_MM)
    rail_top = BOARD_BOTTOM_Z_MM + BOARD_STOP_MM

    jack_x = jack_center_x(board_width_mm, jack_width_mm, gap_mm)
    jack_half = jack_width_mm / 2.0 + gap_mm
    jack_back = PORT_FACE_Y_MM - jack_length_mm - gap_mm
    jack_bottom = JACK_CENTER_Z_MM - JACK_HEIGHT_MM / 2.0
    jack_left = jack_x - jack_half - WALL_MM

    holder = nano.rear_plug(BOTTOM_Z_MM, gap_mm)
    holder += [
        box(tray_x, (board_back - WALL_MM, joint_y), (BOTTOM_Z_MM, floor_mm)),
        # The stop behind the controller, a ledge for its back edge, and a pad for foam tape.
        box(tray_x, (board_back - WALL_MM, board_back), (BOTTOM_Z_MM, rail_top)),
        box(
            (board_x - PAD_HALF_WIDTH_MM, board_x + PAD_HALF_WIDTH_MM),
            (board_back - WALL_MM, board_back + 2.0),
            (BOTTOM_Z_MM, BOARD_BOTTOM_Z_MM),
        ),
        box(
            (board_x - PAD_HALF_WIDTH_MM, board_x + PAD_HALF_WIDTH_MM),
            (board_back, board_back + 20.0),
            (BOTTOM_Z_MM, BOARD_BOTTOM_Z_MM - TAPE_MM),
        ),
        # Floor, left wall, and stop of the jack.
        box(
            (jack_left, tray_x[0] + WALL_MM),
            (jack_back - WALL_MM, joint_y),
            (BOTTOM_Z_MM, jack_bottom),
        ),
        box(
            (jack_left, jack_left + WALL_MM),
            (jack_back - WALL_MM, joint_y),
            (BOTTOM_Z_MM, JACK_CENTER_Z_MM),
        ),
        box(
            (jack_left, tray_x[0] + WALL_MM),
            (jack_back - WALL_MM, jack_back),
            (BOTTOM_Z_MM, JACK_CENTER_Z_MM),
        ),
    ]
    # Guide the controller at its corners and leave its sides open for the wires.
    for x in (tray_x[0], tray_x[1] - WALL_MM):
        for y_range in (
            (board_back - WALL_MM, board_back + 6.0),
            (jack_back - WALL_MM, joint_y),
        ):
            holder += box((x, x + WALL_MM), y_range, (BOTTOM_Z_MM, rail_top))
    holder += _button_support(plate_y, joint_y)
    holder += _screw_arms(tab_holes, tray_x)

    usb_z = BOARD_BOTTOM_Z_MM + usb_center_mm
    usb_width, usb_height = (size / 2.0 for size in USB_OPENING_MM)
    recess_width, recess_height = (size / 2.0 for size in USB_RECESS_MM)
    above = 10.0
    cuts = [
        # The controller's front edge slides into a slot that keeps it from lifting.
        box(
            (board_x - board_half, board_x + board_half),
            (plate_y - 0.1, PORT_FACE_Y_MM),
            (BOARD_BOTTOM_Z_MM, BOARD_BOTTOM_Z_MM + BOARD_SLOT_MM),
        ),
        # The USB-C port starts behind the board's front edge, so its opening also cuts the slot.
        box(
            (board_x - usb_width, board_x + usb_width),
            (plate_y - 0.1, outside_y + 1.0),
            (usb_z - usb_height, usb_z + usb_height),
        ),
        box(
            (board_x - recess_width, board_x + recess_width),
            (skin_y, outside_y + 1.0),
            (usb_z - recess_height, usb_z + recess_height),
        ),
        # The jack drops in from above, so its body and its round nose both get open slots.
        box(
            (jack_x - jack_half, jack_x + jack_half),
            (plate_y - 0.1, PORT_FACE_Y_MM),
            (jack_bottom, above),
        ),
        box(
            (jack_x - JACK_NOSE_RADIUS_MM, jack_x + JACK_NOSE_RADIUS_MM),
            (plate_y - 0.1, PORT_FACE_Y_MM + JACK_NOSE_LENGTH_MM + 0.2),
            (JACK_CENTER_Z_MM, above),
        ),
        _bore(jack_x, JACK_CENTER_Z_MM, JACK_NOSE_RADIUS_MM, plate_y - 0.1, skin_y + 0.1),
        _bore(jack_x, JACK_CENTER_Z_MM, JACK_RECESS_RADIUS_MM, skin_y, outside_y + 1.0),
        # The button's body, then its legs, then the hole for a paperclip.
        box(
            (BUTTON_X_MM - BUTTON_MM / 2.0, BUTTON_X_MM + BUTTON_MM / 2.0),
            (BUTTON_BACK_Y_MM, BUTTON_FACE_Y_MM),
            (BUTTON_BOTTOM_Z_MM, above),
        ),
        box(
            (BUTTON_X_MM - BUTTON_LEGS_MM / 2.0, BUTTON_X_MM + BUTTON_LEGS_MM / 2.0),
            (BUTTON_BACK_Y_MM, plate_y + 0.7),
            (BUTTON_BOTTOM_Z_MM, above),
        ),
        _bore(
            BUTTON_X_MM,
            BUTTON_BOTTOM_Z_MM + BUTTON_MM / 2.0,
            BUTTON_HOLE_RADIUS_MM,
            plate_y,
            outside_y + 1.0,
        ),
    ]
    centers = [(x, y) for x, y, _ in tab_holes]
    cuts.append(cylinders_at(centers, SCREW_RADIUS_MM, BOTTOM_Z_MM - 0.1, 12.0))
    cuts += _countersinks(centers)
    return holder - cuts


def _button_support(plate_y: float, joint_y: float) -> list[Part]:
    """Return a shelf below the reset button and a rib that holds it against a push."""
    from print_models.gridfinity import box_between

    back_y = plate_y - 1.4
    half = BUTTON_LEGS_MM / 2.0
    top = BUTTON_BOTTOM_Z_MM
    section = ((back_y, top), (back_y, top - 0.8), (plate_y, top - 1.2), (joint_y, top - 1.2))
    shelf = nano.hull(
        [(BUTTON_X_MM + dx, y, z) for dx in (-half, half) for y, z in (*section, (joint_y, top))]
    )
    rib = box_between(
        (BUTTON_X_MM - 1.0, BUTTON_X_MM + 1.0),
        (back_y, BUTTON_BACK_Y_MM),
        (top - 0.5, top + BUTTON_MM),
    )
    return [shelf, rib]


def _screw_arms(
    tab_holes: Sequence[tuple[float, float, float]], tray_x: tuple[float, float]
) -> list[Part]:
    """Return a post below each of the case's tabs, joined to the nearer side of the tray."""
    parts = []
    top_mm = nano.TAB_Z_MM[0] - 0.1
    for (x, y, _), side_x in zip(tab_holes, tray_x, strict=True):
        inward = WALL_MM if x < side_x else -WALL_MM
        rim = [
            (
                x + POST_RADIUS_MM * math.cos(math.radians(angle)),
                y + POST_RADIUS_MM * math.sin(math.radians(angle)),
            )
            for angle in range(0, 360, 10)
        ]
        # The rear plate is beside the second post, so that arm joins the tray further forward.
        ends = [(side_x + inward, y + dy) for dy in (-POST_RADIUS_MM, 2.0)]
        parts.append(
            nano.hull(
                [
                    (px, py, z)
                    for px, py in (*rim, *ends)
                    for z in (BOTTOM_Z_MM, BOTTOM_Z_MM + ARM_MM)
                ]
            )
        )
        parts.append(cylinders_at(((x, y),), POST_RADIUS_MM, BOTTOM_Z_MM, top_mm - BOTTOM_Z_MM))
    return parts


def _countersinks(centers: Sequence[tuple[float, float]]) -> list[Part]:
    from build123d import Pos

    start = BOTTOM_Z_MM - 0.1
    radius = nano.SCREW_HEAD_RADIUS_MM + 0.15
    head = cone_between((start, radius), (start + radius - SCREW_RADIUS_MM, SCREW_RADIUS_MM))
    return [Pos(x, y, 0.0) * head for x, y in centers]


def _bore(x: float, z: float, radius_mm: float, y_min: float, y_max: float) -> Part:
    from build123d import Plane

    plane = Plane(origin=(x, y_min, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return plane * cylinders_at(((0.0, 0.0),), radius_mm, 0.0, y_max - y_min)
