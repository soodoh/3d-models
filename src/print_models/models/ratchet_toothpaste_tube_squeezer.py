"""Parametric recreation of ScrapyCoco's upgraded ratchet tube squeezer."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import TYPE_CHECKING

from print_models.helical_thread import twisted_thread
from print_models.solids import cone_between, cylinders_at, loft_polygons

if TYPE_CHECKING:
    from build123d import Face, Part

NAME = "ratchet_toothpaste_tube_squeezer"
CAD_LIBRARY = "build123d"
DESCRIPTION = (
    "Five-part upgraded ratcheting toothpaste tube squeezer with adjustable tube width "
    "and slot gap."
)
PARAMETERS = {
    "tube_width_mm": 55.0,
    "gap_mm": 1.0,
}
PRINT_NOTES = (
    "Parametric recreation modified from ScrapyCoco's 'Upgraded Ratchet Toothpaste Tube "
    "Squeezer' (https://www.printables.com/model/365365), a remix of Luke's 3D model "
    "265248 (https://www.printables.com/model/265248). Licensed CC BY-NC 4.0: "
    "https://creativecommons.org/licenses/by-nc/4.0/. Print the shaft, ratchet, and nut in "
    "PETG. The shaft is oriented broad-side-down for printing. gap_mm controls both the shaft "
    "slot and body throat."
)

DEFAULT_TUBE_WIDTH_MM = 55.0
MINIMUM_TUBE_WIDTH_MM = 13.0
MINIMUM_GAP_MM = 0.05
SHAFT_DEPTH_MM = 6.0
SHAFT_RADIUS_MM = 3.933
BODY_OUTER_RADIUS_MM = 13.0
BODY_INNER_RADIUS_MM = 11.0
BODY_BORE_RADIUS_MM = 4.5
THREAD_PITCH_MM = 1.25
THREAD_LENGTH_MM = 10.0
THREAD_ROOT_RADIUS_MM = 3.0
THREAD_MAJOR_RADIUS_MM = 3.791
THREAD_CREST_HALF_DEGREES = 30.0
NUT_THREAD_ROOT_RADIUS_MM = 3.324
NUT_THREAD_MAJOR_RADIUS_MM = 4.275
NUT_THREAD_CREST_HALF_DEGREES = 35.0
NUT_HEIGHT_MM = 12.0
THREAD_PROFILE_SAMPLES = 16
THREAD_SECTION_DEGREES = 30.0


def build(
    tube_width_mm: float = DEFAULT_TUBE_WIDTH_MM,
    gap_mm: float = 1.0,
) -> Mapping[str, Part]:
    """Build the body, shaft, handle, ratchet, and nut as separate printable parts."""
    _validate_parameters(tube_width_mm=tube_width_mm, gap_mm=gap_mm)

    return {
        "body": _build_body(tube_width_mm=tube_width_mm, gap_mm=gap_mm),
        "shaft": _build_shaft(tube_width_mm=tube_width_mm, gap_mm=gap_mm),
        "handle": _build_handle(),
        "ratchet": _build_ratchet(),
        "nut": _build_nut(),
    }


def _build_shaft(*, tube_width_mm: float, gap_mm: float) -> Part:
    from build123d import Axis, Polygon, Pos, extrude

    from print_models.gridfinity import block

    flange_height = 1.5
    shank_length = tube_width_mm + 22.5
    thread_start = flange_height + shank_length

    flange = Polygon(
        (-7.5, -1.5),
        (-6.0, -3.0),
        (6.0, -3.0),
        (7.5, -1.5),
        (7.5, 1.5),
        (6.0, 3.0),
        (-6.0, 3.0),
        (-7.5, 1.5),
        align=None,
    )
    shank = cylinders_at([(0.0, 0.0)], SHAFT_RADIUS_MM, flange_height, shank_length)
    shank &= block((SHAFT_RADIUS_MM * 2.0 + 2.0, SHAFT_DEPTH_MM), flange_height, shank_length)
    shaft = extrude(flange, amount=flange_height, dir=(0, 0, 1)) + shank

    slot = block((gap_mm, SHAFT_DEPTH_MM + 2.0), 10.75, tube_width_mm + 9.0)
    shaft -= Pos(0.03125, 0.0, 0.0) * slot

    thread = Pos(0.0, 0.0, thread_start) * _thread(
        root_radius=THREAD_ROOT_RADIUS_MM,
        major_radius=THREAD_MAJOR_RADIUS_MM,
        crest_half_degrees=THREAD_CREST_HALF_DEGREES,
        height=THREAD_LENGTH_MM,
    )
    shaft += thread & block(
        (THREAD_MAJOR_RADIUS_MM * 2.0 + 1.0, SHAFT_DEPTH_MM), thread_start, THREAD_LENGTH_MM
    )

    # Put the broad clipped face on the print bed instead of exporting the shaft upright.
    return Pos(0.0, 0.0, SHAFT_DEPTH_MM / 2.0) * shaft.rotate(Axis.X, -90.0)


def _build_body(*, tube_width_mm: float, gap_mm: float) -> Part:
    from build123d import Axis, Polygon, Pos, extrude

    from print_models.gridfinity import block

    center = [(0.0, 0.0)]
    main_height = tube_width_mm + 7.55
    upper_transition_height = 3.0
    upper_transition_start = main_height - upper_transition_height

    body = cylinders_at(center, BODY_OUTER_RADIUS_MM, 0.0, main_height)
    body -= cylinders_at(center, BODY_INNER_RADIUS_MM, 3.0, main_height - 3.0)
    body -= cylinders_at(center, BODY_BORE_RADIUS_MM, 0.0, main_height)

    opening_radius = BODY_OUTER_RADIUS_MM + 1.0
    wide_opening = Pos(0.0, 0.0, 3.0) * extrude(
        Polygon(*_sector_points(opening_radius, -180.0, -60.0), align=None),
        amount=upper_transition_start - 3.0,
        dir=(0, 0, 1),
    )
    upper_opening = Pos(0.0, 0.0, upper_transition_start) * _sector_span_loft(
        radius=opening_radius,
        center_degrees=-120.0,
        sections=((0.0, 120.0), (upper_transition_height, 94.0)),
    )
    body -= wide_opening + upper_opening

    narrow_slot = Pos(12.5, 0.0, 0.0) * block((4.0, gap_mm), 3.0, main_height - 3.0)
    body -= narrow_slot.rotate(Axis.Z, 60.0)

    shoulder_height = 6.5
    neck_start = main_height + shoulder_height
    neck_end = neck_start + 2.0
    body += cone_between((main_height, BODY_OUTER_RADIUS_MM), (neck_start, 6.5)) - cone_between(
        (main_height, BODY_INNER_RADIUS_MM), (neck_start, BODY_BORE_RADIUS_MM)
    )
    body += cone_between((neck_start, 6.5), (neck_end, 5.9)) - cone_between(
        (neck_start, BODY_BORE_RADIUS_MM), (neck_end, BODY_BORE_RADIUS_MM)
    )

    body -= Pos(0.0, 0.0, main_height) * _sector_span_loft(
        radius=opening_radius,
        center_degrees=-120.0,
        sections=(
            (0.0, 94.0),
            (1.25, 85.0),
            (2.5, 74.0),
            (3.75, 61.5),
            (4.75, 49.0),
            (5.55, 38.0),
            (shoulder_height - 0.05, 0.5),
        ),
    )
    return body - (_internal_ratchet_teeth() - cylinders_at(center, 6.5, 0.0, 2.0))


def _build_handle() -> Part:
    from build123d import Polygon, extrude

    from print_models.gridfinity import block

    handle = _lobed_loft(
        lobes=35,
        shape_exponent=0.85,
        sections=(
            (0.0, 12.0, 12.0, 0.0),
            (1.0, 13.0, 13.0, 0.0),
            (2.0, 13.0, 13.65, 0.0),
            (4.0, 13.0, 13.34, 6.0),
            (5.0, 13.0, 13.36, 10.0),
            (7.0, 13.0, 13.68, 18.0),
            (7.8, 13.0, 13.0, 20.0),
        ),
    )
    handle -= cylinders_at([(0.0, 0.0)], 12.0, 2.8, 5.0)
    handle += cylinders_at([(0.0, 0.0)], 6.75, 2.8, 2.7)

    lower_socket = Polygon(
        (-6.15, -3.175),
        (6.15, -3.175),
        (7.75, -1.575),
        (7.75, 1.575),
        (6.15, 3.175),
        (-6.15, 3.175),
        (-7.75, 1.575),
        (-7.75, -1.575),
        align=None,
    )
    upper_socket = block((8.5, 6.35), 1.8, 3.7)
    return handle - (extrude(lower_socket, amount=1.8, dir=(0, 0, 1)) + upper_socket)


def _build_nut() -> Part:
    from build123d import Axis, Pos

    nut = _lobed_loft(
        lobes=23,
        shape_exponent=0.5,
        sections=(
            (0.0, 6.5, 6.7, 0.0),
            (0.5, 6.5, 7.2, 0.0),
            (NUT_HEIGHT_MM - 0.5, 6.5, 7.2, 0.0),
            (NUT_HEIGHT_MM, 6.5, 6.7, 0.0),
        ),
    )
    threaded_bore = _thread(
        root_radius=NUT_THREAD_ROOT_RADIUS_MM,
        major_radius=NUT_THREAD_MAJOR_RADIUS_MM,
        crest_half_degrees=NUT_THREAD_CREST_HALF_DEGREES,
        height=10.1,
    )
    nut -= threaded_bore + cone_between((0.0, 4.45), (0.6, 4.1))
    return Pos(0.0, 0.0, NUT_HEIGHT_MM) * nut.rotate(Axis.X, 180.0)


def _build_ratchet() -> Part:
    from build123d import extrude

    from print_models.gridfinity import block

    ratchet = extrude(_ratchet_outer_profile(), amount=4.0, dir=(0, 0, 1))
    ratchet -= cone_between((2.0, 6.75), (4.0, 8.25))
    return ratchet - (cylinders_at([(0.0, 0.0)], 4.175, 0.0, 4.0) & block((10.0, 6.35), 0.0, 4.0))


def _ratchet_outer_profile() -> Face:
    from build123d import Edge, Face, Wire

    root_end = (-4.973801338, -4.563310229)
    transition_center = (-13.715633994, -12.583673662)
    transition_end = (-7.946461825, -2.217260577)
    segment_points = (
        ("line", (-6.0, -9.25)),
        ("line", (-6.0, -8.25)),
        ("line", (0.0, -8.25)),
        ("arc", (0.75, -7.5), (0.0, -6.75)),
        (
            "arc",
            _arc_midpoint((0.0, 0.0), 6.75, -90.0, _point_angle(root_end)),
            root_end,
        ),
        (
            "arc",
            _arc_midpoint(
                transition_center,
                11.863636364,
                _point_angle(root_end, transition_center),
                _point_angle(transition_end, transition_center),
            ),
            transition_end,
        ),
        (
            "arc",
            _arc_midpoint(
                (-6.7125, 0.0),
                2.5375,
                _point_angle(transition_end, (-6.7125, 0.0)),
                -180.0,
            ),
            (-9.25, 0.0),
        ),
    )

    edges = []
    start = (0.0, -9.25)
    for rotation in (0.0, -90.0, -180.0, -270.0):
        for operation in segment_points:
            points = [_rotate_point(point, rotation) for point in operation[1:]]
            if operation[0] == "line":
                edges.append(Edge.make_line(start, *points))
            else:
                edges.append(Edge.make_three_point_arc(start, *points))
            start = points[-1]
    return Face(Wire(edges))


def _internal_ratchet_teeth() -> Part:
    from build123d import Polygon, extrude

    points = []
    for index in range(20):
        base_degrees = index * 18.0
        for radius, offset_degrees in (
            (10.0, 1.456743),
            (11.145117, 5.833821),
            (10.0, 18.0),
        ):
            angle = math.radians(base_degrees + offset_degrees)
            points.append((radius * math.cos(angle), radius * math.sin(angle)))
    return extrude(Polygon(*points, align=None), amount=2.0, dir=(0, 0, 1))


def _thread(
    *, root_radius: float, major_radius: float, crest_half_degrees: float, height: float
) -> Part:
    return twisted_thread(
        pitch_mm=THREAD_PITCH_MM,
        root_radius_mm=root_radius,
        major_radius_mm=major_radius,
        crest_half_degrees=crest_half_degrees,
        height_mm=height,
        profile_samples=THREAD_PROFILE_SAMPLES,
        section_degrees=THREAD_SECTION_DEGREES,
    )


def _lobed_loft(
    *,
    lobes: int,
    shape_exponent: float,
    sections: tuple[tuple[float, float, float, float], ...],
) -> Part:
    outlines = (
        (height, _lobed_points(base_radius, peak_radius, lobes, phase_degrees, shape_exponent))
        for height, base_radius, peak_radius, phase_degrees in sections
    )
    return loft_polygons(
        [[(x, y, height) for x, y in outline] for height, outline in outlines], ruled=True
    )


def _lobed_points(
    base_radius: float,
    peak_radius: float,
    lobes: int,
    phase_degrees: float,
    shape_exponent: float,
) -> tuple[tuple[float, float], ...]:
    points = []
    sample_count = lobes * 4
    phase = math.radians(phase_degrees)
    for index in range(sample_count):
        angle = index * 2.0 * math.pi / sample_count
        amplitude = ((1.0 + math.cos(lobes * (angle - phase))) / 2.0) ** shape_exponent
        radius = base_radius + (peak_radius - base_radius) * amplitude
        points.append((radius * math.cos(angle), radius * math.sin(angle)))
    return tuple(points)


def _sector_span_loft(
    *,
    radius: float,
    center_degrees: float,
    sections: tuple[tuple[float, float], ...],
) -> Part:
    return loft_polygons(
        [
            [(x, y, height) for x, y in _fixed_sector_points(radius, center_degrees, span)]
            for height, span in sections
        ]
    )


def _fixed_sector_points(
    radius: float, center_degrees: float, span_degrees: float
) -> tuple[tuple[float, float], ...]:
    points = [(0.0, 0.0)]
    for index in range(21):
        angle = math.radians(center_degrees - span_degrees / 2.0 + span_degrees * index / 20.0)
        points.append((radius * math.cos(angle), radius * math.sin(angle)))
    return tuple(points)


def _point_angle(point: tuple[float, float], center: tuple[float, float] = (0.0, 0.0)) -> float:
    return math.degrees(math.atan2(point[1] - center[1], point[0] - center[0]))


def _arc_midpoint(
    center: tuple[float, float], radius: float, start_degrees: float, end_degrees: float
) -> tuple[float, float]:
    middle_degrees = (start_degrees + end_degrees) / 2.0
    angle = math.radians(middle_degrees)
    return (center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle))


def _rotate_point(point: tuple[float, float], degrees: float) -> tuple[float, float]:
    angle = math.radians(degrees)
    return (
        point[0] * math.cos(angle) - point[1] * math.sin(angle),
        point[0] * math.sin(angle) + point[1] * math.cos(angle),
    )


def _sector_points(radius: float, start_degrees: float, end_degrees: float):
    steps = max(2, math.ceil(abs(end_degrees - start_degrees) / 5.0))
    points = [(0.0, 0.0)]
    for index in range(steps + 1):
        angle = math.radians(start_degrees + (end_degrees - start_degrees) * index / steps)
        points.append((radius * math.cos(angle), radius * math.sin(angle)))
    return tuple(points)


def _validate_parameters(*, tube_width_mm: float, gap_mm: float) -> None:
    if not math.isfinite(tube_width_mm):
        raise ValueError("tube_width_mm must be finite.")
    if not math.isfinite(gap_mm):
        raise ValueError("gap_mm must be finite.")
    if tube_width_mm < MINIMUM_TUBE_WIDTH_MM:
        raise ValueError(f"tube_width_mm must be at least {MINIMUM_TUBE_WIDTH_MM:g} mm.")
    if gap_mm < MINIMUM_GAP_MM:
        raise ValueError(f"gap_mm must be at least {MINIMUM_GAP_MM:g} mm.")
    if gap_mm >= 7.0:
        raise ValueError("gap_mm must be less than 7 mm to leave printable shaft arms.")
