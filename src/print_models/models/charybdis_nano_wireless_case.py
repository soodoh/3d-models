"""Enclosed Charybdis Nano case for nice!nano controllers, nice!view displays, and batteries."""

from __future__ import annotations

import math
from collections.abc import Sequence
from itertools import pairwise
from typing import TYPE_CHECKING

from print_models.models import _charybdis_nano_outline as outline
from print_models.models import charybdis_nano_case as nano
from print_models.solids import cone_between, cylinders_at

if TYPE_CHECKING:
    from build123d import Part, Plane, Solid

NAME = "charybdis_nano_wireless_case"
DESCRIPTION = "Enclosed wireless Charybdis Nano halves with nice!nano trays and nice!view windows."
PARAMETERS = {
    "switch_opening_mm": 13.9,
    "insert_hole_diameter_mm": 5.5,
    "bottom_plate_thickness_mm": 2.5,
    "battery_length_mm": 32.0,
    "battery_width_mm": 26.0,
    "fit_clearance_mm": 0.25,
}
PRINT_NOTES = (
    "Print the cases upright with supports, and the bottom plates, trays, and display retainers "
    "flat. Print two retainers. Glue the trackball top housing into its seat. Each nice!view goes "
    "behind its window with the pins toward the thumb, held by the retainer and two M2x4 "
    "self-tapping screws. Each nice!nano plugs into two 12-pin low-profile sockets in the tray. "
    "Two M4x8 screws hold the tray to the tabs inside the case. The tray has pockets for an "
    "SS12D00 slide switch and a 3x6 mm push button. The pocket on the bottom plate takes a 502030 "
    "or 502530 battery with a protection circuit. Use M4 heat-set inserts (6 mm wide, 4 mm long) "
    "and M4x8 countersunk screws for the bottom plates. Dimensions are derived from the Bastard "
    "Keyboards Charybdis Nano and Skeletyl by Quentin Lebastard, CC BY-NC-SA 4.0; keep that "
    "attribution and license for redistributed derivatives."
)

Vector = tuple[float, float, float]

FLOOR_Z_MM = -14.0
PLATE_MM = nano.PLATE_MM
HALF_MM = nano.KEY_HALF_MM
SKIN_MM = 2.5
COVER_LAP_MM = 0.25

# Housing around the ball parts: their radius, its inner and outer radius, and its reach along the
# ball axis, over the distance from the ball ring to just below the sensor cover.
BALL_PART_RADIUS_MM = nano.BALL_SEAT_RADIUS_MM
BALL_CLEARANCE_RADIUS_MM = 23.2
BALL_SHROUD_RADIUS_MM = 26.0
BALL_SHROUD_AXIAL_MM = (nano.BALL_SEAT_BOTTOM_MM, -29.6)
# Spots where several thumb walls meet; only the right half has the second one.
THUMB_JOINTS = ((-94.7, -20.0, 14.9), (-75.76, -38.5, 10.95))
# Corner between the thumb wall and the ball housing, filled up to just below the web above it.
BALL_CORNER = (
    (-72.6, -31.0),
    (-72.0, -36.0),
    (-68.0, -40.0),
    (-65.0, -38.0),
    (-65.0, -25.0),
    (-58.0, -14.0),
    (-50.0, -9.0),
    (-50.0, -5.8),
    (-57.5, -6.0),
    (-62.5, -12.0),
    (-68.0, -21.5),
)
BALL_CORNER_TOP_Z_MM = -3.0
# Passage for the sensor wires under the wall between the ball and the keys, as (x, y) ranges.
SENSOR_PASSAGE = ((-50.0, -36.0), (-16.0, 0.0))

# nice!view, from the maker's drawing: board size, window for the visible area, and distance from
# the pin end to the middle of that area.
DISPLAY_BOARD_MM = (36.0, 14.0)
DISPLAY_WINDOW_MM = (26.0, 11.5)
DISPLAY_WINDOW_CENTER_MM = 17.25
DISPLAY_BOARD_CLEARANCE_MM = 0.3
DISPLAY_GLASS_MM = 0.9
DISPLAY_PCB_MM = 1.0
DISPLAY_FRONT_Y_MM = 21.0
DISPLAY_FACE_MM = 2.0
DISPLAY_SKIN_MM = 1.1
# Center of the display's outer face in (x, z). The face leans back by 45 degrees.
DISPLAY_FACE_CENTER = (-102.4, 14.6)
# Cross section of the display housing in (x, z), then of the space inside it.
POD_SECTION = ((-94.5, 22.5), (-109.1, 7.9), (-109.1, 6.5), (-103.2, 0.6), (-99.5, 0.6))
POD_Y_MM = (14.0, 62.0)
POD_ENDS = (
    (-96.0, 4.0, 20.5),
    (-100.8, 4.0, 13.0),
    (-101.6, 4.0, 5.0),
    (-101.6, 4.0, 0.6),
    (-92.0, 61.5, 22.0),
    (-96.5, 65.0, 5.0),
    (-96.5, 65.0, 0.6),
)
POD_CAVITY = ((-94.5, 19.7), (-106.85, 7.35), (-100.5, 1.0), (-94.5, 1.0))
POD_CAVITY_Y_MM = (16.0, 61.0)
RETAINER_SCREW_Y_MM = (18.3, 59.6)
RETAINER_SCREW_RADIUS_MM = 0.85
RETAINER_MM = 1.6

# Controller tray, with the nice!nano's USB end against the rear plate.
BOARD_CENTER_X_MM = -78.0
BOARD_MM = (33.8, 18.5)
BOARD_REAR_Y_MM = 62.3
BOARD_BOTTOM_Z_MM = -5.9
SOCKET_ROW_MM = 7.62
SOCKET_WIDTH_MM = 2.7
SOCKET_LENGTH_MM = 30.8
SOCKET_HEIGHT_MM = 3.1
TRAY_FLOOR_MM = 1.6
TRAY_POST_RADIUS_MM = 4.5
TRAY_SCREW_RADIUS_MM = 2.2
CONTROL_Z_MM = 1.0
POWER_SWITCH_X_MM = -82.5
RESET_BUTTON_X_MM = -70.0

BATTERY_CORNER = (-87.5, -7.0)
BATTERY_RIB_MM = (1.4, 4.0)


def build(
    switch_opening_mm: float = 13.9,
    insert_hole_diameter_mm: float = 5.5,
    bottom_plate_thickness_mm: float = 2.5,
    battery_length_mm: float = 32.0,
    battery_width_mm: float = 26.0,
    fit_clearance_mm: float = 0.25,
) -> dict[str, Part]:
    """Build both enclosed halves with their plates, controller trays, and display retainer."""
    from build123d import Plane

    nano.validate(switch_opening_mm, insert_hole_diameter_mm, bottom_plate_thickness_mm)
    if not 20.0 <= battery_length_mm <= 32.0 or not 10.0 <= battery_width_mm <= 27.0:
        raise ValueError("the battery pocket must be 20-32 mm long and 10-27 mm wide")
    if not 0.0 <= fit_clearance_mm <= 0.5:
        raise ValueError("fit_clearance_mm must be between 0 and 0.5")
    parts: dict[str, Part] = {}
    for has_ball in (True, False):
        side = "right" if has_ball else "left"
        half = {
            "case": _build_case(has_ball, switch_opening_mm, insert_hole_diameter_mm / 2.0),
            "bottom_plate": _build_plate(
                has_ball, bottom_plate_thickness_mm, battery_length_mm, battery_width_mm
            ),
            "controller_tray": _build_tray(has_ball, fit_clearance_mm),
        }
        for name, part in half.items():
            parts[f"{side}_{name}"] = part if has_ball else part.mirror(Plane.YZ)
    parts["display_retainer"] = _build_retainer()
    return parts


def display_plane() -> Plane:
    """Return the display's outer face: X runs away from the thumb and Z points outward."""
    from build123d import Plane

    x, z = DISPLAY_FACE_CENTER
    middle_y = DISPLAY_FRONT_Y_MM + DISPLAY_BOARD_MM[0] / 2.0
    return Plane(origin=(x, middle_y, z), x_dir=(0, 1, 0), z_dir=(-1, 0, 1))


def _build_case(has_ball: bool, switch_opening_mm: float, insert_radius_mm: float) -> Part:
    keys = nano.key_layout(has_ball)
    bodies: list[Part | Solid] = [
        *_base(has_ball),
        *_finger_webs(keys, has_ball),
        *_thumb_covers(keys, has_ball),
        *_display_housing(keys),
        *_corner_fills(keys, has_ball),
    ]
    screws = nano.RIGHT_SCREWS if has_ball else nano.LEFT_SCREWS
    cuts = [
        cylinders_at(screws, insert_radius_mm, FLOOR_Z_MM - 1.0, 7.5),
        _box((-94.28, -63.58), (60.0, 72.0), (FLOOR_Z_MM - 1.0, nano.BASE_Z_MM + 0.1)),
        *_display_cuts(),
    ]
    if has_ball:
        start, end = BALL_SHROUD_AXIAL_MM
        cuts += [
            _ball_plane() * cylinders_at(((0, 0),), BALL_PART_RADIUS_MM, end, start - end),
            _box(*SENSOR_PASSAGE, (FLOOR_Z_MM - 1.0, nano.BASE_Z_MM)),
        ]
    return nano.build_half(
        has_ball,
        switch_opening_mm,
        insert_radius_mm,
        extra_bodies=bodies,
        extra_cuts=cuts,
        open_side=False,
    )


def _base(has_ball: bool) -> list[Part]:
    """Return the walls below the upstream base, and the housing around the ball."""
    outer = outline.RIGHT_OUTLINE if has_ball else outline.LEFT_OUTLINE
    inner = outline.RIGHT_INNER_OUTLINE if has_ball else outline.LEFT_INNER_OUTLINE
    z_range = (FLOOR_Z_MM, nano.BASE_Z_MM)
    skirt = _prism(outer, *z_range) - _prism(inner, *z_range)
    if not has_ball:
        return [skirt]
    space = _ball_shroud(BALL_CLEARANCE_RADIUS_MM, FLOOR_Z_MM - 1.0)
    shroud = _ball_shroud(BALL_SHROUD_RADIUS_MM, FLOOR_Z_MM)
    posts = cylinders_at(nano.RIGHT_SCREWS[-1:], 5.3, FLOOR_Z_MM, nano.FOOT_TOP_Z_MM - FLOOR_Z_MM)
    corner = _prism(BALL_CORNER, FLOOR_Z_MM, BALL_CORNER_TOP_Z_MM)
    return [skirt - space, shroud - space - _prism(inner, *z_range), corner - space, posts]


def _ball_shroud(radius_mm: float, bottom_mm: float) -> Solid:
    """Return the hull of the ball parts and their shadow on the floor."""
    circles = [
        nano.ball_point(
            radius_mm * math.cos(math.radians(angle)),
            radius_mm * math.sin(math.radians(angle)),
            axial,
        )
        for axial in BALL_SHROUD_AXIAL_MM
        for angle in range(0, 360, 6)
    ]
    points = [p for p in circles if p[2] > bottom_mm]
    return nano.hull([*points, *((x, y, bottom_mm) for x, y, _ in circles)])


def _edge(key: nano.Key, x: float, y: float) -> list[Vector]:
    return [key.point(x, y, z) for z in (0.0, -PLATE_MM)]


def _finger_webs(keys: dict[nano.KeyName, nano.Key], has_ball: bool) -> list[Solid]:
    """Close the gaps between the finger columns and beside the pinky column."""
    webs = []
    rows = [(row, y) for row in nano.ROWS for y in _ends()]
    rows[-1] = (nano.ROWS[-1], nano.REAR_EDGE_MM)
    for column in range(len(nano.COLUMNS) - 1):
        right = [_edge(keys[column, row], HALF_MM, y) for row, y in rows]
        left = [_edge(keys[column + 1, row], -HALF_MM, y) for row, y in rows]
        for index in range(len(right) - 1):
            webs.append(
                nano.hull([*right[index], *right[index + 1], *left[index], *left[index + 1]])
            )
    pinky = [_edge(keys[4, row], HALF_MM, y) for row in nano.ROWS for y in _ends()]
    top_mm = nano.PINKY_EDGE_TOP_Z_MM
    for first, second in pairwise(pinky):
        wall = [
            (x, edge[0][1], z)
            for edge in (first, second)
            for x in (10.0, 12.8)
            for z in (top_mm, top_mm - 3.0)
        ]
        webs.append(nano.hull([*first, *second, *wall]))
    return webs


def _ends() -> tuple[float, float]:
    return (-HALF_MM, HALF_MM)


def _thumb_covers(keys: dict[nano.KeyName, nano.Key], has_ball: bool) -> list[Solid]:
    """Close the opening between the thumb keys and the front of the finger columns."""
    fingers = [
        keys[column, -1].point(x, -12.4, 0.0) for column in (0, 1) for x in (-HALF_MM, HALF_MM)
    ]
    saddle = [station.top for station in outline.THUMB_BRIDGE]
    rear = [keys["t1"].point(x, HALF_MM, 0.0) for x in _ends()]
    covers = [
        _sheet(fingers[0], fingers[1], rear[0], rear[1]),
        _sheet(fingers[1], fingers[2], rear[1]),
    ]
    covers += [
        _sheet(first, second, fingers[0], offset=(2.5, 0.0, -1.5))
        for first, second in pairwise(saddle)
    ]
    covers.append(_sheet(saddle[-1], rear[0], fingers[0], offset=(1.5, 1.5, -2.5)))
    # The walls around the thumb meet here and would otherwise trap tiny pockets.
    for x, y, z in THUMB_JOINTS if has_ball else THUMB_JOINTS[:1]:
        covers.append(
            nano.hull([(x + i, y + j, z + k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
        )
    outer, inner = nano.wall_profile(outline.INDEX_WALL[-1], keys)
    covers.append(nano.hull([p for p in (*outer, *inner, saddle[0]) if p[2] > 8.0]))
    beside = keys["t0"].point(7.5, -HALF_MM, -1.0)
    corner = keys["t1"].point(-HALF_MM, -HALF_MM, -1.0)
    if has_ball:
        ring = [_ring_edge(angle) for angle in (95, 110, 125, 140, 155, 170, 185)]
        front = keys["t1"].point(11.5, -HALF_MM, 0.0)
        back = keys["t1"].point(11.5, HALF_MM, 0.0)
        # These covers are steep, so they are thickened sideways as well.
        step = keys[2, -1].point(-HALF_MM, -11.6, 0.0)
        behind, below = (0.0, 2.0, -2.0), (-2.0, 1.0, -2.0)
        covers += [
            _sheet(rear[1], back, fingers[2], offset=behind),
            _sheet(fingers[2], fingers[3], ring[0], offset=behind),
            _sheet(fingers[2], ring[0], ring[1], offset=behind),
            _sheet(fingers[2], ring[1], ring[2], offset=behind),
            _sheet(fingers[2], back, ring[2], offset=behind),
            _sheet(back, ring[2], ring[3], offset=below),
            _sheet(back, front, ring[3], ring[4], offset=below),
            _sheet(front, ring[4], ring[5], offset=below),
            _sheet(front, ring[5], ring[6], offset=below),
            _sheet(fingers[3], step, ring[0], _ring_edge(80), offset=behind),
            _sheet(
                step, keys[2, -1].point(0.0, -11.6, 0.0), *map(_ring_edge, (80, 65)), offset=behind
            ),
        ]
        # Below the front edge of the last thumb key, down to the wall beside the ball.
        wall_top, web = (-76.0, -38.5, 11.0), (-73.0, -36.0, 11.2)
        inward = (0.0, 2.0, -1.0)
        covers += [
            _sheet(corner, front, wall_top, (-86.0, -39.5, 12.5), offset=inward),
            _sheet(beside, corner, wall_top, (-86.0, -39.5, 12.5), offset=inward),
            _sheet(front, wall_top, web, offset=inward),
            _sheet(front, web, ring[5], ring[6], offset=inward),
        ]
    else:
        last = [keys["t2"].point(x, HALF_MM, 0.0) for x in (-HALF_MM, 8.5)]
        middle = keys[2, -1].point(-HALF_MM, -HALF_MM, 0.0)
        under = (0.0, -1.2, -2.2)
        covers += [
            _sheet(rear[1], last[0], fingers[1], fingers[2], offset=under),
            _sheet(last[0], last[1], fingers[2], fingers[3], offset=under),
            _sheet(last[1], fingers[3], middle, offset=(-1.5, -1.5, -2.0)),
            _sheet(beside, corner, (-83.0, -37.8, 10.2), offset=(-0.6, 2.4, 0.0)),
            *_left_thumb_walls(keys),
        ]
    return covers


def _left_thumb_walls(keys: dict[nano.KeyName, nano.Key]) -> list[Solid]:
    """Close the front and the right side below the left half's raised thumb keys."""
    t1, t2 = keys["t1"], keys["t2"]
    edge = [
        t1.point(-HALF_MM, -HALF_MM, -1.0),
        t1.point(0.0, -HALF_MM, -1.0),
        t1.point(HALF_MM, -HALF_MM, -1.0),
        t2.point(-HALF_MM, -HALF_MM, -1.0),
    ]
    low = [
        station.top
        for station in outline.LEFT_THUMB_WALL
        if isinstance(station, outline.FreeStation)
    ]
    inward = (-0.4, 3.0, 0.0)
    walls = [
        _sheet(edge[0], edge[1], low[0], low[1], offset=inward),
        _sheet(edge[1], edge[2], low[1], low[2], offset=inward),
        _sheet(edge[2], edge[3], low[2], low[3], offset=inward),
        _sheet(edge[3], low[3], low[4], offset=inward),
        _sheet(
            edge[3],
            low[4],
            (-68.5, -31.2, 18.0),
            (-68.9, -29.9, 23.0),
            (-68.5, -31.6, -8.0),
            (-70.3, -31.9, -8.0),
            offset=inward,
        ),
    ]
    front, back = (t2.point(9.5, y, -0.5) for y in _ends())
    curve, _ = nano.wall_profile(outline.LEFT_MIDDLE_WALL[0], keys)
    foot = [(-54.0, -28.9, -2.0), (-51.5, -28.3, -2.0), *curve[1:]]
    inward = (-2.2, 1.0, -1.2)
    turn = 6
    walls += [_sheet(front, a, b, offset=inward) for a, b in pairwise(foot[: turn + 1])]
    walls.append(_sheet(front, back, foot[turn], offset=inward))
    walls += [_sheet(back, a, b, offset=inward) for a, b in pairwise(foot[turn:])]
    # Cover the two corners where all of these sheets meet.
    for y in _ends():
        walls.append(
            nano.hull(
                [
                    t2.point(x, y + dy, z)
                    for x in (8.3, 10.1)
                    for dy in (-0.6, 0.6)
                    for z in (-2.2, -0.1)
                ]
            )
        )
    return walls


def _corner_fills(keys: dict[nano.KeyName, nano.Key], has_ball: bool) -> list[Solid]:
    """Close the corners where the upstream walls stop short of each other."""

    def profile(station: outline.Station, low_mm: float) -> list[Vector]:
        outer, inner = nano.wall_profile(station, keys)
        return [point for point in (*outer, *inner) if point[2] > low_mm]

    def wall(points: Sequence[tuple[float, float]], top_mm: float) -> list[Vector]:
        return [(x, y, z) for x, y in points for z in (top_mm, top_mm - 3.0)]

    pinky_mm = nano.PINKY_EDGE_TOP_Z_MM
    fills = [
        # Behind the display housing.
        nano.hull(
            [
                *profile(outline.REAR_WALL[0], 6.0),
                *((-94.5, 61.5, z) for z in (22.0, 8.0)),
                *((-95.4, y, z) for y in (62.5, 65.3) for z in (5.4, 3.0)),
                *_edge(keys[0, 1], -HALF_MM, 7.0),
            ]
        ),
        # Both ends of the strip beside the pinky column.
        nano.hull(
            [
                *profile(outline.PINKY_WALL[0], pinky_mm - 2.0),
                *wall(((12.8, -15.7), (12.6, -19.5), (11.0, -23.0), (9.2, -23.8)), pinky_mm),
            ]
        ),
        nano.hull(
            [
                *profile(outline.REAR_WALL[-1], pinky_mm - 2.0),
                *wall(((12.8, 45.3), (12.8, 49.0), (11.9, 51.9), (9.8, 54.1)), pinky_mm),
            ]
        ),
    ]
    if not has_ball:
        for first, second in (
            (outline.LEFT_MIDDLE_WALL[-1], outline.LEFT_RING_WALL[0]),
            (outline.LEFT_RING_WALL[-1], outline.PINKY_WALL[-1]),
        ):
            curves = [curve for s in (first, second) for curve in nano.wall_profile(s, keys)]
            fills += [
                nano.hull([point for curve in curves for point in curve[index : index + 2]])
                for index in range(len(curves[0]) - 1)
            ]
        return fills
    # The thumb wall ends just before it reaches the ball housing.
    end = [p for curve in nano.wall_profile(outline.RIGHT_THUMB_WALL[-1], keys) for p in curve]
    beside_ball = ((-62.8, -49.6), (-61.5, -50.8))
    fills.append(
        nano.hull(
            [
                *end,
                *((x, y, FLOOR_Z_MM) for x, y, z in end if z < nano.BASE_Z_MM + 0.1),
                *((x, y, z) for x, y in beside_ball for z in (FLOOR_Z_MM, 9.0)),
            ]
        )
    )
    # The front wall steps between the middle, ring, and pinky columns.
    middle = [p for y in (-11.6, -HALF_MM) for p in _edge(keys[2, -1], HALF_MM, y)]
    ring = [p for y in (-11.5, -HALF_MM) for p in _edge(keys[3, -1], -HALF_MM, y)]
    low = [(-36.0, -6.3), (-36.0, -3.3), (-32.6, -9.9), (-32.6, -6.9)]
    fills.append(nano.hull([*middle, *ring, *((x, y, -2.0) for x, y in low)]))
    beside = [p for y in (-11.5, -HALF_MM) for p in _edge(keys[3, -1], HALF_MM, y)]
    pinky = [p for y in (-HALF_MM, 0.0) for p in _edge(keys[4, -1], -HALF_MM, y)]
    corner = ((-12.6, -12.7), (-10.5, -14.0), (-13.6, -10.2), (-15.6, -10.0), (-13.8, -7.0))
    fills.append(nano.hull([*beside, *pinky, *((x, y, -1.0) for x, y in corner)]))
    side = ((-10.4, -22.3), (-8.0, -20.0), *corner[:2])
    fills.append(
        nano.hull(
            [
                *profile(outline.PINKY_WALL[-1], -1.0),
                *pinky[:2],
                *((x, y, -1.0) for x, y in side),
            ]
        )
    )
    return fills


def _ring_edge(angle_degrees: float) -> Vector:
    angle = math.radians(angle_degrees)
    return nano.ball_point(25.0 * math.cos(angle), 25.0 * math.sin(angle), 0.0)


def _sheet(*points: Vector, offset: Vector = (0.0, 0.0, -SKIN_MM)) -> Solid:
    """Return a thin cover through the points, thickened toward the inside of the case."""
    dx, dy, dz = offset
    middle = tuple(sum(axis) / len(points) for axis in zip(*points, strict=True))
    # Reach slightly past every edge, so the cover overlaps its neighbors instead of touching them.
    grown = []
    for point in points:
        reach = COVER_LAP_MM / math.dist(point, middle)
        grown.append([p + reach * (p - m) for p, m in zip(point, middle, strict=True)])
    return nano.hull(
        [(x + t * dx, y + t * dy, z + t * dz) for x, y, z in grown for t in (-0.08, 1.0)]
    )


def _display_housing(keys: dict[nano.KeyName, nano.Key]) -> list[Solid]:
    """Return the sloped housing beside the index column, and its joint to the key plates."""
    housing = nano.hull([*((x, y, z) for x, z in POD_SECTION for y in POD_Y_MM), *POD_ENDS])
    edges = [_edge(keys[0, row], -HALF_MM, y) for row in (0, 1) for y in _ends()]
    joints = []
    for first, second in pairwise(edges):
        ridge = [(-94.4, edge[0][1], z) for edge in (first, second) for z in (22.0, 18.5)]
        joints.append(nano.hull([*first, *second, *ridge]))
    return [housing, *joints]


def _display_cuts() -> list[Part]:
    from build123d import Box, Pos, Rectangle, loft
    from build123d import Plane as Workplane

    plane = display_plane()
    y_min, y_max = POD_CAVITY_Y_MM
    cavity = nano.rear_cut(POD_CAVITY, y_min, y_max)
    # Leave two bosses for the retainer screws, level with the back of the display board.
    back_mm = DISPLAY_SKIN_MM + DISPLAY_GLASS_MM + DISPLAY_PCB_MM
    middle_y = plane.origin.Y
    holes = []
    for y in RETAINER_SCREW_Y_MM:
        boss_mm = back_mm - DISPLAY_FACE_MM + 0.1
        cavity -= plane * (
            Pos(y - middle_y, 0.0, -back_mm + boss_mm / 2.0) * Box(4.2, 12.0, boss_mm)
        )
        holes.append(
            plane
            * cylinders_at(
                ((y - middle_y, 0.0),), RETAINER_SCREW_RADIUS_MM, -back_mm - 0.1, back_mm - 0.7
            )
        )
    length_mm, width_mm = (size + 2.0 * DISPLAY_BOARD_CLEARANCE_MM for size in DISPLAY_BOARD_MM)
    depth_mm = 3.0
    pocket = plane * (
        Pos(0.0, 0.0, -DISPLAY_SKIN_MM - depth_mm / 2.0) * Box(length_mm, width_mm, depth_mm)
    )
    window_x = DISPLAY_WINDOW_CENTER_MM - DISPLAY_BOARD_MM[0] / 2.0
    window_length, window_width = DISPLAY_WINDOW_MM
    window = plane * loft(
        [
            Workplane.XY.offset(-DISPLAY_SKIN_MM - 0.1)
            * Pos(window_x, 0.0)
            * Rectangle(window_length, window_width),
            Workplane.XY.offset(0.1)
            * Pos(window_x, 0.0)
            * Rectangle(window_length + 2.0, window_width + 2.0),
        ]
    )
    return [cavity, *holes, pocket, window]


def _build_retainer() -> Part:
    """Build the frame that holds a display board, flat on the print bed."""
    from build123d import Box, Pos

    middle_y = DISPLAY_FRONT_Y_MM + DISPLAY_BOARD_MM[0] / 2.0
    first, last = (y - middle_y for y in RETAINER_SCREW_Y_MM)
    x_min, x_max = first - 2.1, last + 1.3
    frame = Pos((x_min + x_max) / 2.0, 0.0, RETAINER_MM / 2.0) * Box(
        x_max - x_min, 13.0, RETAINER_MM
    )
    # Clear the parts on the back of the board and the wires at its pin end.
    frame -= Pos(0.0, 0.0, RETAINER_MM / 2.0) * Box(34.0, 10.8, RETAINER_MM)
    return frame - cylinders_at(((first, 0.0), (last, 0.0)), 1.1, 0.0, RETAINER_MM)


def _build_plate(
    has_ball: bool, thickness_mm: float, battery_length_mm: float, battery_width_mm: float
) -> Part:
    """Build the closed bottom plate with its battery pocket."""
    from build123d import Pos

    bottom_mm = FLOOR_Z_MM - thickness_mm
    plate = _prism(
        outline.RIGHT_OUTLINE if has_ball else outline.LEFT_OUTLINE, bottom_mm, FLOOR_Z_MM
    )
    if has_ball:
        shadow = _ball_shroud(BALL_SHROUD_RADIUS_MM, FLOOR_Z_MM)
        rim = [(v.X, v.Y) for v in shadow.vertices() if abs(v.Z - FLOOR_Z_MM) < 1e-6]
        plate += _prism(BALL_CORNER, bottom_mm, FLOOR_Z_MM)
        plate += nano.hull([(x, y, z) for x, y in rim for z in (bottom_mm, FLOOR_Z_MM)])
    x, y = BATTERY_CORNER
    rib_mm, rib_height_mm = BATTERY_RIB_MM
    z_range = (FLOOR_Z_MM, FLOOR_Z_MM + rib_height_mm)
    ribs = _box(
        (x - rib_mm, x + battery_width_mm + rib_mm),
        (y - rib_mm, y + battery_length_mm + rib_mm),
        z_range,
    )
    # Open the middle of every side for the wires and for lifting the battery out.
    ribs -= _box((x, x + battery_width_mm), (y, y + battery_length_mm), z_range)
    sides = (x - 5.0, x + battery_width_mm + 5.0), (y + 7.0, y + battery_length_mm - 7.0)
    ends = (x + 7.0, x + battery_width_mm - 7.0), (y - 5.0, y + battery_length_mm + 5.0)
    # The front wall passes close to one corner of the battery.
    corner = (x + battery_width_mm - 3.0, x + battery_width_mm + 5.0), (y - 5.0, y + 1.5)
    ribs -= [_box(*area, z_range) for area in (sides, ends, corner)]
    plate += ribs
    screws = nano.RIGHT_SCREWS if has_ball else nano.LEFT_SCREWS
    feet = nano.RIGHT_FEET if has_ball else nano.LEFT_FEET
    plate -= cylinders_at(feet, nano.FOOT_RADIUS_MM, bottom_mm, nano.FOOT_DEPTH_MM)
    plate -= cylinders_at(screws, nano.SCREW_RADIUS_MM, bottom_mm, thickness_mm)
    depth_mm = nano.SCREW_HEAD_RADIUS_MM - nano.SCREW_RADIUS_MM
    head = cone_between(
        (bottom_mm, nano.SCREW_HEAD_RADIUS_MM), (bottom_mm + depth_mm, nano.SCREW_RADIUS_MM)
    )
    return plate - [Pos(sx, sy, 0.0) * head for sx, sy in screws]


def _build_tray(has_ball: bool, clearance_mm: float) -> Part:
    """Build the rear plate and tray for the controller, power switch, and reset button."""
    bottom_mm = FLOOR_Z_MM + 0.1
    floor_mm = bottom_mm + TRAY_FLOOR_MM
    gap = clearance_mm
    left_mm, right_mm = -94.28 + gap, -63.58 - gap
    plug = nano.rear_cut(
        (
            (left_mm, bottom_mm),
            (left_mm, -0.93 - gap),
            (-89.95 + gap, 4.0 - gap),
            (-65.25 - gap, 4.0 - gap),
            (right_mm, 2.1 - gap),
            (right_mm, bottom_mm),
        ),
        61.2,
        66.5,
    )
    # A lip behind the top edge blocks the light and keeps the tray from pulling out.
    plug += nano.rear_cut(
        (
            (left_mm, bottom_mm),
            (left_mm, -0.93 - gap),
            (-88.18 + gap, 6.0 - gap),
            (-65.0 - gap, 6.0 - gap),
            (right_mm, 4.6 - gap),
            (right_mm, bottom_mm),
        ),
        61.2,
        63.67 - gap,
    )
    length_mm, width_mm = BOARD_MM
    center_x = BOARD_CENTER_X_MM
    front_mm = BOARD_REAR_Y_MM - length_mm
    x_range = (center_x - width_mm / 2.0 - 1.2, center_x + width_mm / 2.0 + 1.2)
    tray = plug + _box(x_range, (front_mm - 1.2, 62.0), (bottom_mm, floor_mm))
    tray += _box(x_range, (front_mm - 1.2, front_mm), (bottom_mm, BOARD_BOTTOM_Z_MM + 1.6))

    socket_bottom = BOARD_BOTTOM_Z_MM - SOCKET_HEIGHT_MM
    socket_y = (front_mm + 0.3, front_mm + 0.3 + SOCKET_LENGTH_MM)
    for side in (-1, 1):
        row = center_x + side * SOCKET_ROW_MM
        half = SOCKET_WIDTH_MM / 2.0
        rail = _box(
            (row - half - 1.2, row + half + 1.2),
            (front_mm, 62.0),
            (floor_mm, BOARD_BOTTOM_Z_MM - 0.3),
        )
        rail -= _box((row - half, row + half), socket_y, (socket_bottom, 0.0))
        # Under the sockets only the ends stay, so the soldered wires can leave on both sides.
        rail -= _box(
            (row - half, row + half), (socket_y[0] + 1.5, socket_y[1] - 1.5), (floor_mm, 0.0)
        )
        for index in range(3):
            start = socket_y[0] + 2.0 + index * 9.6
            rail -= _box((row - 5.0, row + 5.0), (start, start + 7.6), (floor_mm, socket_bottom))
        tray += rail

    holes = nano.RIGHT_TAB_HOLES if has_ball else nano.LEFT_TAB_HOLES
    centers = [(x, y) for x, y, _ in holes]
    top_mm = nano.TAB_Z_MM[0] - 0.1
    for (x, y), anchor_x in zip(centers, x_range, strict=True):
        inward = 2.0 if x < anchor_x else -2.0
        rim = [
            (
                x + TRAY_POST_RADIUS_MM * math.cos(math.radians(angle)),
                y + TRAY_POST_RADIUS_MM * math.sin(math.radians(angle)),
            )
            for angle in range(0, 360, 15)
        ]
        base = [(anchor_x + inward, y + offset) for offset in (-3.0, 3.0)]
        tray += nano.hull([(px, py, z) for px, py in (*rim, *base) for z in (bottom_mm, floor_mm)])
        tray += cylinders_at(((x, y),), TRAY_POST_RADIUS_MM, bottom_mm, top_mm - bottom_mm)
    tray -= cylinders_at(centers, TRAY_SCREW_RADIUS_MM, bottom_mm, 12.0)
    # The M4x8 heads sit deep enough to leave 4 mm of thread for the inserts.
    tray -= cylinders_at(centers, 3.7, bottom_mm, top_mm - 4.0 - bottom_mm)

    usb_z = BOARD_BOTTOM_Z_MM + 0.8
    half_width = width_mm / 2.0 + 0.1
    cuts = [
        _box(
            (center_x - half_width, center_x + half_width),
            (61.0, BOARD_REAR_Y_MM),
            (BOARD_BOTTOM_Z_MM - 0.3, BOARD_BOTTOM_Z_MM + 3.4),
        ),
        _box((center_x - 4.9, center_x + 4.9), (61.0, 67.0), (usb_z - 1.9, usb_z + 1.9)),
        _box((center_x - 6.6, center_x + 6.6), (63.8, 67.0), (usb_z - 3.8, usb_z + 3.8)),
    ]
    for x, half_length, slot, slot_z in (
        (POWER_SWITCH_X_MM, 4.4, 2.3, 0.95),
        (RESET_BUTTON_X_MM, 3.15, 1.8, 1.8),
    ):
        z = CONTROL_Z_MM
        cuts += [
            _box((x - half_length, x + half_length), (61.0, 65.3), (z - 1.9, z + 1.9)),
            _box((x - slot, x + slot), (65.0, 67.0), (z - slot_z, z + slot_z)),
        ]
    return tray - cuts


def _ball_plane() -> Plane:
    from build123d import Plane

    return Plane(origin=nano.BALL_CENTER, z_dir=nano.BALL_AXIS)


def _prism(points: Sequence[tuple[float, float]], z_min: float, z_max: float) -> Part:
    from build123d import Face, Wire, extrude

    face = Face(Wire.make_polygon([(x, y, z_min) for x, y in points], close=True))
    return extrude(face, amount=z_max - z_min, dir=(0, 0, 1))


def _box(x: tuple[float, float], y: tuple[float, float], z: tuple[float, float]) -> Part:
    from print_models.gridfinity import box_between

    return box_between(x, y, z)
