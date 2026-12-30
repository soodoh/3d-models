"""Trackball housing, bearing ring, and PMW3610 sensor parts for a Charybdis Nano."""

from __future__ import annotations

import math

NAME = "charybdis_trackball_mount"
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
):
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


def _build_top_housing(ball_radius_mm: float):
    import cadquery as cq

    flange_bottom_mm, top_mm = HOUSING_FLANGE_Z_MM
    flange = (
        cq.Workplane("XY", origin=(0, 0, flange_bottom_mm))
        .circle(HOUSING_FLANGE_RADIUS_MM)
        .extrude(top_mm - flange_bottom_mm)
    )
    band = (
        cq.Workplane("XY", origin=(0, 0, HOUSING_BAND_BOTTOM_Z_MM))
        .circle(HOUSING_BODY_RADIUS_MM)
        .extrude(flange_bottom_mm - HOUSING_BAND_BOTTOM_Z_MM)
    )
    base = cq.Workplane("XY", origin=(0, 0, HOUSING_BOTTOM_Z_MM))
    height_mm = flange_bottom_mm - HOUSING_BOTTOM_Z_MM
    posts = base.pushPoints(HOUSING_POSTS).circle(HOUSING_POST_RADIUS_MM).extrude(height_mm)
    posts = posts.intersect(base.circle(HOUSING_BODY_RADIUS_MM).extrude(height_mm))
    opening_mm = ball_radius_mm + HOUSING_BALL_CLEARANCE_MM
    ball_space = (
        cq.Workplane("XY")
        .sphere(opening_mm)
        .union(cq.Workplane("XY", origin=(0, 0, -5.0)).circle(opening_mm).extrude(5.0))
    )
    inserts = (
        base.pushPoints(HOUSING_POSTS)
        .circle(BOARD_INSERT_RADIUS_MM)
        .extrude(HOUSING_INSERT_DEPTH_MM)
    )
    return flange.union(band).union(posts).cut(ball_space).cut(inserts)


def _build_sensor_cover(board_back_z_mm: float):
    import cadquery as cq

    base = cq.Workplane("XY", origin=(0, 0, board_back_z_mm - COVER_SPACER_MM - COVER_THICKNESS_MM))
    height_mm = COVER_THICKNESS_MM + COVER_SPACER_MM
    spacers = base.pushPoints(BOARD_SCREWS).circle(COVER_SPACER_RADIUS_MM).extrude(height_mm)
    cover = base.circle(COVER_RADIUS_MM).extrude(COVER_THICKNESS_MM).union(spacers)
    cover = cover.intersect(base.circle(COVER_RADIUS_MM).extrude(height_mm))
    notch_depth_mm, notch_width_mm = COVER_CABLE_NOTCH_MM
    notch = base.center(COVER_RADIUS_MM, 0).rect(notch_depth_mm, notch_width_mm)
    cover = cover.cut(notch.extrude(height_mm))
    screws = base.pushPoints(BOARD_SCREWS).circle(HOUSING_SCREW_RADIUS_MM + 0.1)
    return cover.cut(screws.extrude(height_mm))


def _build_ring(
    ball_radius_mm: float,
    bearing_diameter_mm: float,
    bearing_fit_clearance_mm: float,
    board_z_mm: float,
    outer_radius_mm: float,
):
    import cadquery as cq

    ring_height_mm = RING_TOP_Z_MM - board_z_mm
    contact_z_mm = -ball_radius_mm * math.sin(math.radians(CONTACT_ELEVATION_DEGREES))
    pad_top_z_mm = contact_z_mm + bearing_diameter_mm

    base = cq.Workplane("XY", origin=(0, 0, board_z_mm))
    ring = base.circle(outer_radius_mm).circle(RING_INNER_RADIUS_MM).extrude(ring_height_mm)
    bosses = (
        base.pushPoints(BOARD_SCREWS + HOUSING_SCREWS)
        .circle(SCREW_BOSS_RADIUS_MM)
        .extrude(ring_height_mm)
    )
    insert_bosses = (
        base.pushPoints(BOARD_SCREWS)
        .circle(SCREW_BOSS_RADIUS_MM)
        .extrude(BOARD_BOSS_TOP_Z_MM - board_z_mm)
    )
    pads = cq.Workplane("XY")
    for azimuth in PAD_AZIMUTHS_DEGREES:
        pads = pads.union(
            base.center(outer_radius_mm / 2.0, 0)
            .rect(outer_radius_mm, 2.0 * PAD_HALF_WIDTH_MM)
            .extrude(pad_top_z_mm - board_z_mm)
            .rotate((0, 0, 0), (0, 0, 1), azimuth)
        )
    pads = pads.cut(base.circle(RING_INNER_RADIUS_MM).extrude(pad_top_z_mm - board_z_mm))
    # Keep half a millimeter around the ball so only the bearings touch it.
    body = ring.union(bosses).union(insert_bosses).union(pads)
    body = body.intersect(base.circle(outer_radius_mm).extrude(pad_top_z_mm - board_z_mm))
    body = body.cut(cq.Workplane("XY").sphere(ball_radius_mm + 0.5))

    pocket_radius_mm = (bearing_diameter_mm + bearing_fit_clearance_mm) / 2.0
    bearing_center_mm = ball_radius_mm + bearing_diameter_mm / 2.0
    # A small flat at the bottom keeps the exported mesh closed; a pointed pole leaves open edges.
    pocket_floor_mm = -math.sqrt(pocket_radius_mm**2 - POCKET_FLAT_RADIUS_MM**2)
    pocket_profile = (
        cq.Workplane("XZ")
        .moveTo(0, pocket_floor_mm)
        .lineTo(POCKET_FLAT_RADIUS_MM, pocket_floor_mm)
        .radiusArc((pocket_radius_mm, 0), -pocket_radius_mm)
        .lineTo(pocket_radius_mm, bearing_diameter_mm)
        .lineTo(0, bearing_diameter_mm)
        .close()
    )
    pocket = pocket_profile.revolve(360, (0, 0, 0), (0, 1, 0))
    for azimuth in PAD_AZIMUTHS_DEGREES:
        body = body.cut(
            pocket.translate((0, 0, -bearing_center_mm))
            .rotate((0, 0, 0), (0, 1, 0), -(90.0 - CONTACT_ELEVATION_DEGREES))
            .rotate((0, 0, 0), (0, 0, 1), azimuth)
        )

    through_mm = pad_top_z_mm - board_z_mm
    body = body.cut(
        base.pushPoints(BOARD_SCREWS).circle(BOARD_INSERT_RADIUS_MM).extrude(through_mm)
    )
    head_depth_mm = HOUSING_SCREW_HEAD_RADIUS_MM - HOUSING_SCREW_RADIUS_MM
    for x_mm, y_mm in HOUSING_SCREWS:
        hole = cq.Workplane("XY", origin=(x_mm, y_mm, board_z_mm))
        body = body.cut(hole.circle(HOUSING_SCREW_RADIUS_MM).extrude(ring_height_mm))
        body = body.cut(
            hole.circle(HOUSING_SCREW_HEAD_RADIUS_MM)
            .workplane(offset=head_depth_mm)
            .circle(HOUSING_SCREW_RADIUS_MM)
            .loft(combine=True)
        )
    return body


def _build_lens_adapter(thickness_mm: float, clearance_mm: float):
    import cadquery as cq

    adapter = cq.Workplane("XY").circle(RING_INNER_RADIUS_MM - clearance_mm).extrude(thickness_mm)
    # Cut one screw at a time: neighboring reliefs overlap, which breaks a combined extrusion.
    for x_mm, y_mm in BOARD_SCREWS + HOUSING_SCREWS:
        adapter = adapter.cut(
            cq.Workplane("XY", origin=(x_mm, y_mm, 0))
            .circle(SCREW_BOSS_RADIUS_MM + clearance_mm)
            .extrude(thickness_mm)
        )
    bottom_mm = 0.0
    for length_mm, width_mm, height_mm in LENS_WINDOW_STEPS:
        step_mm = thickness_mm - bottom_mm if height_mm is None else height_mm
        window = (
            cq.Workplane("XY", origin=(0, LENS_WINDOW_OFFSET_MM, bottom_mm))
            .rect(width_mm, length_mm)
            .extrude(step_mm)
            .rotate((0, 0, 0), (0, 0, 1), SCREW_LINE_DEGREES)
        )
        adapter = adapter.cut(window)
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
