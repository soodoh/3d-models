"""Handwired Charybdis Nano split keyboard, as a wired or a wireless build."""

from __future__ import annotations

from typing import TYPE_CHECKING

from print_models.models import _charybdis_nano_enclosure as enclosure
from print_models.models import _charybdis_nano_holder as holder
from print_models.models import _charybdis_nano_shell as shell
from print_models.models import _charybdis_nano_trackball as trackball

if TYPE_CHECKING:
    from build123d import Part

NAME = "charybdis_nano"
DESCRIPTION = "Charybdis Nano keyboard for nice!nano controllers, as variant=wired or wireless."
PARAMETERS = {
    "variant": "wired",
    "part": "all",
    "switch_opening_mm": 13.9,
    "insert_hole_diameter_mm": 5.5,
    "bottom_plate_thickness_mm": 2.5,
    "fit_clearance_mm": 0.25,
    "controller_width_mm": 18.0,
    "controller_length_mm": 33.0,
    "usb_center_mm": 1.2,
    # Wired only
    "jack_width_mm": 6.2,
    "jack_length_mm": 12.2,
    # Wireless only
    "battery_length_mm": 32.0,
    "battery_width_mm": 26.0,
    # Trackball
    "ball_diameter_mm": 34.0,
    "bearing_diameter_mm": 2.5,
    "bearing_fit_clearance_mm": 0.1,
    "board_to_ball_gap_mm": 5.8,
    "ring_outer_diameter_mm": 44.66,
    "lens_adapter_thickness_mm": 4.1,
    "lens_adapter_clearance_mm": 0.33,
    "board_thickness_mm": 1.6,
}
PRINT_NOTES = (
    "Both variants use the same closed case shape, controller mounting, and trackball parts. "
    "variant=wired has a TRRS jack beside the USB-C port; variant=wireless has a power switch "
    "there, a battery pocket, and a nice!view window. Use part=case, bottom_plate, controller, "
    "display, or trackball to export one group.\n"
    "  Case: print the cases upright with supports, and the bottom plates flat. Use M4 heat-set "
    "inserts (6 mm wide, 4-5 mm long) and M4x8 countersunk screws.\n"
    "  Controller holders: print flat, without supports. The defaults fit boards up to 33.6 mm "
    "long and 18.5 mm wide, with the USB-C port's center 0.8-1.6 mm above the underside of the "
    "board; set usb_center_mm for other boards. Solder the wires before mounting, and trim the "
    "ends below the board. Put the controller in with its parts facing up, front edge first, on "
    "1 mm double-sided foam tape. The 4x4x1.5 mm reset button slides in from above with its "
    "actuator facing out, and is pressed with a paperclip. Set an M4 insert flush with the "
    "underside of each tab in the case; a 5 mm one pushes through the thin skin above the left "
    "half's blind hole. Attach each holder with two M4x8 countersunk screws before the bottom "
    "plate.\n"
    "  Wired: the PJ-320A jack drops in upside down, with its legs facing up; fix it with a little "
    "hot glue. jack_length_mm leaves out its round nose.\n"
    "  Wireless: push an SS12D00 slide switch into its pocket from the inside and fix it with a "
    "little hot glue. Print two display retainers. Each nice!view goes behind its window with the "
    "pins toward the thumb, held by a retainer and two M2x4 self-tapping screws. The pocket on "
    "the bottom plate takes a 502030 or 502530 battery with a protection circuit.\n"
    "  Trackball: print the bearing ring with its flat board face on the bed at 0.12-0.16 mm "
    "layers, and the top housing with its flange on the bed. Glue the top housing into its seat. "
    "The ball rests on three static ceramic bearings pressed into the pads. board_to_ball_gap_mm "
    "is the distance from the sensor board's ball-facing side to the ball: the PMW3610 datasheet "
    "gives 5.8 mm for a 1.6 mm board. Tune it in 0.1 mm steps if tracking is unreliable. Solder "
    "the sensor wires from the back and trim them to 1 mm on the side that faces the ball. Use M3 "
    "heat-set inserts no longer than 3 mm for the two board screws, and up to 5 mm in the top "
    "housing. All five screws are M3x8; the board screws pass through the sensor cover.\n"
    "  License: dimensions are derived from the Bastard Keyboards Charybdis, Charybdis Nano, and "
    "Skeletyl by Quentin Lebastard, CC BY-NC-SA 4.0; keep that attribution and license for "
    "redistributed derivatives."
)

VARIANTS = ("wired", "wireless")
PARTS = ("all", "case", "bottom_plate", "controller", "display", "trackball")


def build(
    variant: str = "wired",
    part: str = "all",
    switch_opening_mm: float = 13.9,
    insert_hole_diameter_mm: float = 5.5,
    bottom_plate_thickness_mm: float = 2.5,
    fit_clearance_mm: float = 0.25,
    controller_width_mm: float = 18.0,
    controller_length_mm: float = 33.0,
    usb_center_mm: float = 1.2,
    jack_width_mm: float = 6.2,
    jack_length_mm: float = 12.2,
    battery_length_mm: float = 32.0,
    battery_width_mm: float = 26.0,
    ball_diameter_mm: float = 34.0,
    bearing_diameter_mm: float = 2.5,
    bearing_fit_clearance_mm: float = 0.1,
    board_to_ball_gap_mm: float = 5.8,
    ring_outer_diameter_mm: float = 44.66,
    lens_adapter_thickness_mm: float = 4.1,
    lens_adapter_clearance_mm: float = 0.33,
    board_thickness_mm: float = 1.6,
) -> dict[str, Part]:
    """Build every printed part of one variant, or one group of them.

    Names of parts that differ between the variants start with the variant, so both can be exported
    to the same directory.
    """
    from build123d import Plane

    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of: {', '.join(VARIANTS)}")
    if part not in PARTS:
        raise ValueError(f"part must be one of: {', '.join(PARTS)}")
    wireless = variant == "wireless"
    if part == "display" and not wireless:
        raise ValueError("part=display needs variant=wireless")
    shell.validate(switch_opening_mm, insert_hole_diameter_mm, bottom_plate_thickness_mm)
    if not 20.0 <= battery_length_mm <= 32.0 or not 10.0 <= battery_width_mm <= 27.0:
        raise ValueError("the battery pocket must be 20-32 mm long and 10-27 mm wide")
    if not 0.1 <= fit_clearance_mm <= 0.4:
        raise ValueError("fit_clearance_mm must be between 0.1 and 0.4")

    parts: dict[str, Part] = {}

    def add_halves(name: str, right: Part, left: Part) -> None:
        # Both halves are modeled in right-half coordinates.
        parts[f"{variant}_right_{name}"] = right
        parts[f"{variant}_left_{name}"] = left.mirror(Plane.YZ)

    if part in ("all", "case"):
        right, left = (
            enclosure.build_case(
                has_ball, wireless, switch_opening_mm, insert_hole_diameter_mm / 2.0
            )
            for has_ball in (True, False)
        )
        add_halves("case", right, left)
    if part in ("all", "bottom_plate"):
        battery_mm = (battery_length_mm, battery_width_mm) if wireless else None
        right, left = (
            enclosure.build_plate(has_ball, bottom_plate_thickness_mm, battery_mm)
            for has_ball in (True, False)
        )
        add_halves("bottom_plate", right, left)
    if part in ("all", "controller"):
        right, left = holder.build(
            not wireless,
            controller_width_mm,
            controller_length_mm,
            usb_center_mm,
            jack_width_mm,
            jack_length_mm,
            fit_clearance_mm,
        )
        add_halves("controller_holder", right, left)
    if wireless and part in ("all", "display"):
        parts["wireless_display_retainer"] = enclosure.build_retainer()
    if part in ("all", "trackball"):
        trackball_parts = trackball.build(
            ball_diameter_mm=ball_diameter_mm,
            bearing_diameter_mm=bearing_diameter_mm,
            bearing_fit_clearance_mm=bearing_fit_clearance_mm,
            board_to_ball_gap_mm=board_to_ball_gap_mm,
            ring_outer_diameter_mm=ring_outer_diameter_mm,
            lens_adapter_thickness_mm=lens_adapter_thickness_mm,
            lens_adapter_clearance_mm=lens_adapter_clearance_mm,
            board_thickness_mm=board_thickness_mm,
        )
        parts |= {f"trackball_{name}": shape for name, shape in trackball_parts.items()}
    return parts
