"""Trackball housing, bearing ring, and PMW3610 sensor parts for a Charybdis Nano."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from print_models.solids import cone_between, cylinders_at

if TYPE_CHECKING:
    from build123d import Part

NAME = "charybdis_trackball_mount"
CAD_LIBRARY = "build123d"
DESCRIPTION = "Charybdis Nano ball housing and PMW3610 mount with a direct lens-gap setting."
PARAMETERS = {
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
    "Print the ring with its flat board face on the bed at 0.12-0.16 mm layers. The ball rests on "
    "three static ceramic bearings pressed into the pads. board_to_ball_gap_mm is the distance "
    "from the sensor board's ball-facing side to the ball: the PMW3610 datasheet gives 5.8 mm "
    "for a 1.6 mm board. Tune it in 0.1 mm steps if tracking is unreliable. Use M3 heat-set "
    "inserts no longer than 3 mm for the two board screws, and 5 mm inserts in the top housing. "
    "Print the top housing with its flange on the bed. All five screws are M3x8; the board screws "
    "pass through the sensor cover. Dimensions are derived from the "
    "Bastard Keyboards Charybdis by Quentin Lebastard, CC BY-NC-SA 4.0; keep that attribution "
    "and license for redistributed derivatives."
)

# Hole positions measured from the upstream parts, with +Z pointing at the ball.
BOARD_SCREWS = ((7.37, -16.97), (-7.37, 16.97))
HOUSING_SCREWS = ((-16.68, -1.51), (16.49, -2.37), (-0.27, 16.68), (-10.35, -13.16))
BOARD_INSERT_RADIUS_MM = 2.3
# Holds a 3 mm long M3 heat-set insert and stops below the posts of the upstream top housing.
BOARD_BOSS_TOP_Z_MM = -19.1
HOUSING_SCREW_RADIUS_MM = 1.5
HOUSING_SCREW_HEAD_RADIUS_MM = 3.06
SCREW_BOSS_RADIUS_MM = 3.5
RING_INNER_RADIUS_MM = 15.2
# Mating face shared with the upstream trackball top housing.
RING_TOP_Z_MM = -19.74
MINIMUM_RING_HEIGHT_MM = 2.4
PAD_AZIMUTHS_DEGREES = (30.0, 150.0, 270.0)
PAD_HALF_WIDTH_MM = 6.0
CONTACT_ELEVATION_DEGREES = 29.0
POCKET_FLAT_RADIUS_MM = 0.2
# (length, width, height) of the stepped lens window, starting at the board side.
LENS_WINDOW_STEPS = ((18.13, 12.6, 1.8), (16.9, 8.62, 1.72), (15.33, 6.99, None))
LENS_WINDOW_OFFSET_MM = 2.33
# Top housing: flange, ball opening, and the three posts that hold the bearing ring.
HOUSING_POSTS = HOUSING_SCREWS[1:]
HOUSING_BOTTOM_Z_MM = -19.0
HOUSING_FLANGE_RADIUS_MM = 22.8
HOUSING_BODY_RADIUS_MM = 21.0
HOUSING_FLANGE_Z_MM = (-3.0, -1.0)
HOUSING_BAND_BOTTOM_Z_MM = -4.5
HOUSING_POST_RADIUS_MM = 3.7
HOUSING_INSERT_DEPTH_MM = 6.0
HOUSING_BALL_CLEARANCE_MM = 0.9
# Sensor cover: a thin disc on two spacers that clear the parts soldered to the board.
COVER_RADIUS_MM = 22.2
COVER_THICKNESS_MM = 1.0
COVER_SPACER_MM = 3.5
COVER_SPACER_RADIUS_MM = 5.0
COVER_CABLE_NOTCH_MM = (14.0, 12.0)
CENTER = ((0.0, 0.0),)
SCREW_LINE_DEGREES = math.degrees(math.atan2(7.37, 16.97))


def build(
    ball_diameter_mm: float = 34.0,
    bearing_diameter_mm: float = 2.5,
    bearing_fit_clearance_mm: float = 0.1,
    board_to_ball_gap_mm: float = 5.8,
    ring_outer_diameter_mm: float = 44.66,
    lens_adapter_thickness_mm: float = 4.1,
    lens_adapter_clearance_mm: float = 0.33,
    board_thickness_mm: float = 1.6,
) -> dict[str, Part]:
    """Build the housing and sensor parts around a ball centered on the origin."""
    ball_radius_mm = ball_diameter_mm / 2.0
    board_z_mm = -(ball_radius_mm + board_to_ball_gap_mm)
    _validate(
        ball_radius_mm=ball_radius_mm,
        bearing_diameter_mm=bearing_diameter_mm,
        bearing_fit_clearance_mm=bearing_fit_clearance_mm,
        board_to_ball_gap_mm=board_to_ball_gap_mm,
        ring_height_mm=RING_TOP_Z_MM - board_z_mm,
        ring_outer_diameter_mm=ring_outer_diameter_mm,
        lens_adapter_thickness_mm=lens_adapter_thickness_mm,
        lens_adapter_clearance_mm=lens_adapter_clearance_mm,
        board_thickness_mm=board_thickness_mm,
    )
    return {
        "top_housing": _build_top_housing(ball_radius_mm),
        "bearing_ring": _build_ring(
            ball_radius_mm,
            bearing_diameter_mm,
            bearing_fit_clearance_mm,
            board_z_mm,
            ring_outer_diameter_mm / 2.0,
        ),
        "lens_adapter": _build_lens_adapter(lens_adapter_thickness_mm, lens_adapter_clearance_mm),
        "sensor_cover": _build_sensor_cover(board_z_mm - board_thickness_mm),
    }


def contact_directions() -> tuple[tuple[float, float, float], ...]:
    """Return unit vectors from the ball center to its three bearing contacts."""
    elevation = math.radians(CONTACT_ELEVATION_DEGREES)
    return tuple(
        (
            math.cos(elevation) * math.cos(math.radians(azimuth)),
            math.cos(elevation) * math.sin(math.radians(azimuth)),
            -math.sin(elevation),
        )
        for azimuth in PAD_AZIMUTHS_DEGREES
    )


def _build_top_housing(ball_radius_mm: float) -> Part:
    from build123d import Sphere

    flange_bottom_mm, top_mm = HOUSING_FLANGE_Z_MM
    housing = cylinders_at(
        CENTER, HOUSING_FLANGE_RADIUS_MM, flange_bottom_mm, top_mm - flange_bottom_mm
    )
    housing += cylinders_at(
        CENTER,
        HOUSING_BODY_RADIUS_MM,
        HOUSING_BAND_BOTTOM_Z_MM,
        flange_bottom_mm - HOUSING_BAND_BOTTOM_Z_MM,
    )
    height_mm = flange_bottom_mm - HOUSING_BOTTOM_Z_MM
    posts = cylinders_at(HOUSING_POSTS, HOUSING_POST_RADIUS_MM, HOUSING_BOTTOM_Z_MM, height_mm)
    housing += posts & cylinders_at(CENTER, HOUSING_BODY_RADIUS_MM, HOUSING_BOTTOM_Z_MM, height_mm)
    opening_mm = ball_radius_mm + HOUSING_BALL_CLEARANCE_MM
    housing -= Sphere(opening_mm) + cylinders_at(CENTER, opening_mm, -5.0, 5.0)
    return housing - cylinders_at(
        HOUSING_POSTS, BOARD_INSERT_RADIUS_MM, HOUSING_BOTTOM_Z_MM, HOUSING_INSERT_DEPTH_MM
    )


def _build_sensor_cover(board_back_z_mm: float) -> Part:
    from build123d import Pos

    from print_models.gridfinity import block

    height_mm = COVER_THICKNESS_MM + COVER_SPACER_MM
    bottom_mm = board_back_z_mm - height_mm
    cover = cylinders_at(CENTER, COVER_RADIUS_MM, bottom_mm, COVER_THICKNESS_MM)
    cover += cylinders_at(BOARD_SCREWS, COVER_SPACER_RADIUS_MM, bottom_mm, height_mm)
    cover &= cylinders_at(CENTER, COVER_RADIUS_MM, bottom_mm, height_mm)
    cover -= Pos(COVER_RADIUS_MM, 0.0, 0.0) * block(COVER_CABLE_NOTCH_MM, bottom_mm, height_mm)
    return cover - cylinders_at(BOARD_SCREWS, HOUSING_SCREW_RADIUS_MM + 0.1, bottom_mm, height_mm)


def _build_ring(
    ball_radius_mm: float,
    bearing_diameter_mm: float,
    bearing_fit_clearance_mm: float,
    board_z_mm: float,
    outer_radius_mm: float,
) -> Part:
    from build123d import Axis, Part, Pos, Sphere

    from print_models.gridfinity import box_between

    ring_height_mm = RING_TOP_Z_MM - board_z_mm
    contact_z_mm = -ball_radius_mm * math.sin(math.radians(CONTACT_ELEVATION_DEGREES))
    pad_top_z_mm = contact_z_mm + bearing_diameter_mm
    pad_height_mm = pad_top_z_mm - board_z_mm

    body = cylinders_at(CENTER, outer_radius_mm, board_z_mm, ring_height_mm)
    body -= cylinders_at(CENTER, RING_INNER_RADIUS_MM, board_z_mm, ring_height_mm)
    body += cylinders_at(
        BOARD_SCREWS + HOUSING_SCREWS, SCREW_BOSS_RADIUS_MM, board_z_mm, ring_height_mm
    )
    body += cylinders_at(
        BOARD_SCREWS, SCREW_BOSS_RADIUS_MM, board_z_mm, BOARD_BOSS_TOP_Z_MM - board_z_mm
    )
    pad = box_between(
        (0.0, outer_radius_mm),
        (-PAD_HALF_WIDTH_MM, PAD_HALF_WIDTH_MM),
        (board_z_mm, pad_top_z_mm),
    )
    pads = Part() + [pad.rotate(Axis.Z, azimuth) for azimuth in PAD_AZIMUTHS_DEGREES]
    body += pads - cylinders_at(CENTER, RING_INNER_RADIUS_MM, board_z_mm, pad_height_mm)
    body &= cylinders_at(CENTER, outer_radius_mm, board_z_mm, pad_height_mm)
    # Keep half a millimeter around the ball so only the bearings touch it.
    body -= Sphere(ball_radius_mm + 0.5)

    bearing_center_mm = ball_radius_mm + bearing_diameter_mm / 2.0
    pocket = Pos(0.0, 0.0, -bearing_center_mm) * _bearing_pocket(
        (bearing_diameter_mm + bearing_fit_clearance_mm) / 2.0, bearing_diameter_mm
    )
    pocket = pocket.rotate(Axis.Y, CONTACT_ELEVATION_DEGREES - 90.0)
    for azimuth in PAD_AZIMUTHS_DEGREES:
        body -= pocket.rotate(Axis.Z, azimuth)

    body -= cylinders_at(BOARD_SCREWS, BOARD_INSERT_RADIUS_MM, board_z_mm, pad_height_mm)
    body -= cylinders_at(HOUSING_SCREWS, HOUSING_SCREW_RADIUS_MM, board_z_mm, ring_height_mm)
    head_depth_mm = HOUSING_SCREW_HEAD_RADIUS_MM - HOUSING_SCREW_RADIUS_MM
    screw_head = cone_between(
        (board_z_mm, HOUSING_SCREW_HEAD_RADIUS_MM),
        (board_z_mm + head_depth_mm, HOUSING_SCREW_RADIUS_MM),
    )
    return body - [Pos(x_mm, y_mm, 0.0) * screw_head for x_mm, y_mm in HOUSING_SCREWS]


def _bearing_pocket(radius_mm: float, depth_mm: float) -> Part:
    """Build a round-bottomed pocket around a bearing centered on the origin, open toward +Z."""
    from build123d import Axis, Edge, Face, Plane, Wire, revolve

    # A small flat at the bottom keeps the exported mesh closed; a pointed pole leaves open edges.
    floor_mm = -math.sqrt(radius_mm**2 - POCKET_FLAT_RADIUS_MM**2)
    middle = math.atan2(floor_mm, POCKET_FLAT_RADIUS_MM) / 2.0
    flat_end = (POCKET_FLAT_RADIUS_MM, floor_mm)
    corners = ((radius_mm, 0.0), (radius_mm, depth_mm), (0.0, depth_mm), (0.0, floor_mm), flat_end)
    arc = Edge.make_three_point_arc(
        flat_end, (radius_mm * math.cos(middle), radius_mm * math.sin(middle)), corners[0]
    )
    lines = [Edge.make_line(*ends) for ends in zip(corners, corners[1:], strict=False)]
    return revolve(Plane.XZ * Face(Wire([arc, *lines])), Axis.Z)


def _build_lens_adapter(thickness_mm: float, clearance_mm: float) -> Part:
    from build123d import Axis, Pos

    from print_models.gridfinity import block

    adapter = cylinders_at(CENTER, RING_INNER_RADIUS_MM - clearance_mm, 0.0, thickness_mm)
    adapter -= cylinders_at(
        BOARD_SCREWS + HOUSING_SCREWS, SCREW_BOSS_RADIUS_MM + clearance_mm, 0.0, thickness_mm
    )
    bottom_mm = 0.0
    for length_mm, width_mm, height_mm in LENS_WINDOW_STEPS:
        step_mm = thickness_mm - bottom_mm if height_mm is None else height_mm
        window = Pos(0.0, LENS_WINDOW_OFFSET_MM, 0.0) * block(
            (width_mm, length_mm), bottom_mm, step_mm
        )
        adapter -= window.rotate(Axis.Z, SCREW_LINE_DEGREES)
        bottom_mm += step_mm
    return adapter


def _validate(
    *,
    ball_radius_mm: float,
    bearing_diameter_mm: float,
    bearing_fit_clearance_mm: float,
    board_to_ball_gap_mm: float,
    ring_height_mm: float,
    ring_outer_diameter_mm: float,
    lens_adapter_thickness_mm: float,
    lens_adapter_clearance_mm: float,
    board_thickness_mm: float,
) -> None:
    if min(ball_radius_mm, bearing_diameter_mm, board_to_ball_gap_mm, board_thickness_mm) <= 0:
        raise ValueError("ball, bearing, board, and board gap dimensions must be positive")
    if ball_radius_mm + HOUSING_BALL_CLEARANCE_MM > HOUSING_BODY_RADIUS_MM - 2.0:
        raise ValueError("ball_diameter_mm leaves the top housing too thin")
    if bearing_diameter_mm <= 4.0 * POCKET_FLAT_RADIUS_MM:
        raise ValueError("bearing_diameter_mm is too small for a printable pocket")
    if min(bearing_fit_clearance_mm, lens_adapter_clearance_mm) < 0:
        raise ValueError("fit clearances cannot be negative")
    if ring_height_mm < MINIMUM_RING_HEIGHT_MM:
        raise ValueError("board_to_ball_gap_mm leaves the ring too thin for its screw heads")
    if ring_outer_diameter_mm / 2.0 < RING_INNER_RADIUS_MM + 5.0:
        raise ValueError("ring_outer_diameter_mm leaves too little material around the screws")
    fixed_steps_mm = sum(step[2] for step in LENS_WINDOW_STEPS if step[2] is not None)
    if not fixed_steps_mm < lens_adapter_thickness_mm < board_to_ball_gap_mm:
        raise ValueError("lens_adapter_thickness_mm must fit between the lens ledges and the ball")
