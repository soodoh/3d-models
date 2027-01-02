"""Charybdis Nano split keyboard case that matches the Bastard Keyboards v3 parts."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from print_models.models import _charybdis_nano_outline as outline
from print_models.models._charybdis_nano_outline import FreeStation, KeyName, Point, Station
from print_models.solids import cone_between, cylinders_at

if TYPE_CHECKING:
    from build123d import Part, Solid

NAME = "charybdis_nano_case"
DESCRIPTION = "Charybdis Nano halves and bottom plates that match the upstream v3 and V4 parts."
PARAMETERS = {
    "switch_opening_mm": 13.9,
    "insert_hole_diameter_mm": 5.5,
    "bottom_plate_thickness_mm": 2.0,
}
PRINT_NOTES = (
    "Print the cases upright with supports under the key wells and ball seat, and the bottom "
    "plates flat with the countersinks on the bed. Glue the trackball top housing into its seat. "
    "The rear opening and its two inner tabs take the upstream Splinktegrated USB-C and audio jack "
    "adapters, or the charybdis_nano_controller_holder parts for a handwired nice!nano. Use M4 "
    "heat-set inserts (6 mm wide, 4-5 mm long) and M4x8 countersunk screws. The dimensions are "
    "derived from the Bastard Keyboards Charybdis Nano and Skeletyl by Quentin Lebastard, "
    "CC BY-NC-SA 4.0; keep that attribution and license for redistributed derivatives."
)

Vector = tuple[float, float, float]

# Top center of each column's middle key, its local X axis, and its normal, from the index column
# to the pinky column. The left half uses the same columns and is mirrored after it is built.
COLUMNS = (
    ((-83.461, 27.527, 19.076), (0.9056, -0.0027, -0.4241), (0.4240, -0.0092, 0.9056)),
    ((-64.209, 26.917, 11.182), (0.9391, -0.0087, -0.3434), (0.3435, 0.0072, 0.9391)),
    ((-45.690, 30.118, 0.416), (0.9655, -0.0041, -0.2604), (0.2603, -0.0097, 0.9655)),
    ((-23.552, 26.486, 0.254), (0.9845, -0.0041, -0.1752), (0.1752, -0.0097, 0.9845)),
    ((-1.863, 14.777, 2.959), (0.9960, -0.0057, -0.0887), (0.0887, 0.0077, 0.9960)),
)
ROWS = (-1, 0, 1)
ROW_SPACING_MM = 21.28
ROW_RISE_MM = 2.71
ROW_TILT_DEGREES = 14.5
# Thumb keys from the outside in. Upstream places them slightly differently on each half.
RIGHT_THUMB_KEYS = (
    ((-99.267, -35.046, 10.182), (0.6891, 0.4956, 0.5287), (-0.4078, -0.3379, 0.8483)),
    ((-83.728, -25.785, 20.348), (0.7888, 0.4027, 0.4644), (-0.3421, -0.3402, 0.8759)),
)
LEFT_THUMB_KEYS = (
    ((-99.518, -34.837, 10.073), (0.6886, 0.4952, 0.5297), (-0.4087, -0.3384, 0.8476)),
    ((-83.977, -25.575, 20.239), (0.7888, 0.4027, 0.4644), (-0.3421, -0.3402, 0.8759)),
    ((-64.325, -18.870, 29.187), (0.9229, 0.1567, 0.3517), (-0.2901, -0.3174, 0.9028)),
)

PLATE_MM = 4.0
KEY_HALF_MM = 9.5
REAR_EDGE_MM = 10.5
CLIP_PLATE_MM = 1.3
CLIP_NOTCH_MM = (5.0, 0.5)
KEYCAP_BOTTOM_MM = 2.5

BASE_Z_MM = -8.0
FOOT_TOP_Z_MM = -4.0
# The low foot around each screw boss blends into the walls within this distance.
FOOT_REACH_MM = 13.5
LEFT_EDGE_TOP_Z_MM = 5.5
PINKY_EDGE_TOP_Z_MM = -1.0
FRONT_WALL_TOP_Z_MM = 0.0

BALL_CENTER = (-49.29, -32.04, 23.79)
BALL_AXIS = (-0.5, 0.0, math.sqrt(3.0) / 2.0)
BALL_SEAT_RADIUS_MM = 23.0
BALL_LIP_RADIUS_MM = 21.0
BALL_RING_RADIUS_MM = 26.0
# Distances from the ball center along the seat axis.
BALL_SEAT_BOTTOM_MM = -5.0
BALL_FLANGE_STOP_MM = -1.0
BALL_LIP_TOP_MM = 1.0
# Pads where the two rear legs and the thumb wall meet the ring, as (x, y) in the ring's plane at
# each distance along its axis. The ball seat is cut out of them afterward.
RING_PADS = (
    (
        (-5.0, ((-2.5, 25.0), (-2.3, 28.6), (7.5, 27.9), (9.0, 25.0))),
        (-0.5, ((-1.0, 25.0), (-0.3, 28.1), (7.8, 27.5), (9.5, 25.0))),
        (0.8, ((-0.5, 25.0), (-0.3, 27.0), (8.0, 26.3), (9.0, 25.0))),
    ),
    (
        (-5.0, ((14.0, 24.5), (15.5, 25.8), (28.2, 18.6), (28.5, 16.5), (26.0, 11.0), (25.5, 8.0))),
        (-0.5, ((14.5, 24.0), (16.5, 25.5), (28.3, 18.3), (28.8, 16.5), (26.0, 11.0), (25.5, 8.0))),
        (0.8, ((14.0, 24.0), (15.5, 25.0), (27.6, 17.5), (28.0, 16.0), (25.7, 11.0), (25.0, 8.0))),
    ),
    (
        (-5.0, ((-26.5, -22.0), (-26.0, -24.2), (-22.0, -24.5), (-2.0, -25.9), (-24.0, -10.0))),
        (-0.5, ((-23.0, -21.0), (-21.0, -24.2), (-12.0, -24.8), (-2.0, -25.8), (-24.0, -11.0))),
        (0.8, ((-19.5, -22.0), (-18.0, -23.7), (-2.0, -25.1), (-23.0, -10.0))),
    ),
)

SHARED_SCREWS = ((-94.0, 8.0), (-9.0, 53.0), (6.0, -15.98))
RIGHT_SCREWS = (*SHARED_SCREWS, (-66.0, -46.0))
LEFT_SCREWS = (*SHARED_SCREWS, (-51.6, -14.0))
SCREW_RADIUS_MM = 2.1
SCREW_HEAD_RADIUS_MM = 4.0
RIGHT_FEET = ((-103.0, -37.0), (-92.32, 57.62), (-67.0, -4.0), (5.06, 47.04), (5.65, -4.76))
LEFT_FEET = ((-105.0, -35.0), (-90.61, 57.41), (-59.62, -22.06), (3.76, 45.58), (5.0, -5.0))
FOOT_RADIUS_MM = 5.25
FOOT_DEPTH_MM = 1.0

# Tabs behind the rear opening hold the upstream port adapters.
ADAPTER_TABS = (
    ((-93.73, 30.6), ((-99.5, 22.0), (-99.5, 39.0))),
    ((-59.07, 58.87), ((-62.73, 64.5), (-50.0, 65.0))),
)
# (x, y, top z) of the insert holes. Upstream's left half has one slightly moved, blind hole.
RIGHT_TAB_HOLES = ((-93.73, 30.6, 0.65), (-59.07, 58.87, 0.65))
LEFT_TAB_HOLES = ((-94.14, 30.6, 0.0), (-59.07, 58.87, 0.65))
TAB_RADIUS_MM = 5.0
TAB_Z_MM = (-3.75, 0.25)
# Left end of the wall around the rear opening, as (x, y), before the opening is cut.
PORT_JAMB = (
    (-94.3, 62.0),
    (-92.63, 62.47),
    (-91.13, 62.62),
    (-88.0, 62.65),
    (-88.0, 66.59),
    (-90.2, 66.6),
    (-92.5, 66.5),
    (-94.3, 66.2),
)
PORT_JAMB_Z_MM = (-1.0, 5.5)
# Cuts for the rear opening as (first y, last y, outline seen from the back as (x, z)).
PORT_CUTS = (
    # The opening itself.
    (
        60.0,
        72.0,
        (
            (-94.28, -9.0),
            (-94.28, -0.93),
            (-89.95, 4.0),
            (-65.25, 4.0),
            (-63.58, 2.1),
            (-63.58, -9.0),
        ),
    ),
    # Rabbet behind the top edge.
    (
        60.0,
        63.67,
        (
            (-94.28, -9.0),
            (-94.28, -0.93),
            (-88.18, 6.0),
            (-64.88, 6.0),
            (-64.38, 5.9),
            (-63.96, 5.62),
            (-63.68, 5.19),
            (-63.58, 4.7),
            (-63.58, -9.0),
        ),
    ),
    # Clearance for the adapter at its two sides, then beside the tab.
    (60.0, 64.67, ((-65.0, -5.5), (-65.0, 3.0), (-62.73, 3.0), (-62.73, -5.5))),
    (60.0, 64.67, ((-92.63, 0.95), (-92.63, 2.4), (-91.36, 2.4))),
    (53.0, 62.2, ((-66.0, -5.5), (-66.0, 2.0), (-62.81, 2.0), (-62.81, -5.5))),
    # Shallow relief for the adapter's flange on the outside.
    (66.07, 72.0, ((-93.98, -0.58), (-93.98, 1.99), (-92.48, 3.7), (-90.21, 3.7))),
)
# First and last y of a holder's plate in the rear opening.
REAR_PLUG_Y_MM = (61.2, 66.5)
# Arched openings between the index column and the thumb, seen from the side as (y, z).
RIGHT_SIDE_OPENING = (
    (-3.7, 10.3),
    (-2.8, 12.2),
    (-2.6, 14.0),
    (-2.9, 16.0),
    (-3.5, 18.0),
    (-4.3, 20.0),
    (-5.2, 22.0),
    (-7.2, 24.5),
    (-17.8, 24.5),
    (-17.8, 20.0),
    (-16.8, 17.8),
    (-16.0, 15.3),
    (-15.0, 14.1),
    (-13.0, 12.2),
    (-11.0, 10.8),
    (-9.0, 9.6),
    (-7.0, 8.9),
    (-5.8, 9.0),
)
LEFT_SIDE_OPENING = (
    (1.3, 9.0),
    (1.5, 10.0),
    (1.2, 12.0),
    (0.4, 14.0),
    (-0.5, 16.0),
    (-1.7, 18.0),
    (-3.0, 20.0),
    (-4.3, 22.0),
    (-6.6, 24.5),
    (-17.8, 24.5),
    (-17.8, 20.0),
    (-16.8, 17.5),
    (-16.0, 14.6),
    (-15.0, 13.4),
    (-13.0, 11.5),
    (-11.0, 10.0),
    (-9.0, 8.6),
    (-7.0, 7.3),
    (-5.0, 5.9),
    (-3.0, 5.5),
    (-1.0, 6.2),
    (0.8, 8.0),
)

CURVE_STEPS = 8


@dataclass(frozen=True)
class Key:
    """Pose of one switch plate, measured from the center of its top face."""

    center: Vector
    x_axis: Vector
    normal: Vector

    @property
    def y_axis(self) -> Vector:
        return _cross(self.normal, self.x_axis)

    def point(self, x: float, y: float, z: float) -> Vector:
        return _combine(self.center, (x, self.x_axis), (y, self.y_axis), (z, self.normal))


def build(
    switch_opening_mm: float = 13.9,
    insert_hole_diameter_mm: float = 5.5,
    bottom_plate_thickness_mm: float = 2.0,
) -> dict[str, Part]:
    """Build both halves with their bottom plates."""
    from build123d import Plane

    validate(switch_opening_mm, insert_hole_diameter_mm, bottom_plate_thickness_mm)
    insert_radius_mm = insert_hole_diameter_mm / 2.0
    right = build_half(True, switch_opening_mm, insert_radius_mm)
    left = build_half(False, switch_opening_mm, insert_radius_mm)
    return {
        "right_case": right,
        "left_case": left.mirror(Plane.YZ),
        "right_bottom_plate": _build_bottom_plate(True, bottom_plate_thickness_mm),
        "left_bottom_plate": _build_bottom_plate(False, bottom_plate_thickness_mm).mirror(Plane.YZ),
    }


def key_layout(has_ball: bool) -> dict[KeyName, Key]:
    """Return one half's keys by (column, row) or thumb name, in right-half coordinates."""
    keys: dict[KeyName, Key] = {}
    tilt = math.radians(ROW_TILT_DEGREES)
    for column, (center, x_axis, normal) in enumerate(COLUMNS):
        middle = Key(center, _unit(x_axis), _unit(normal))
        for row in ROWS:
            keys[column, row] = Key(
                middle.point(0.0, row * ROW_SPACING_MM, abs(row) * ROW_RISE_MM),
                middle.x_axis,
                _combine(
                    (0.0, 0.0, 0.0),
                    (-math.sin(tilt * row), middle.y_axis),
                    (math.cos(tilt * row), middle.normal),
                ),
            )
    for index, (center, x_axis, normal) in enumerate(
        RIGHT_THUMB_KEYS if has_ball else LEFT_THUMB_KEYS
    ):
        keys[f"t{index}"] = Key(center, _unit(x_axis), _unit(normal))
    return keys


def build_half(
    has_ball: bool,
    switch_opening_mm: float,
    insert_radius_mm: float,
    *,
    extra_bodies: Sequence[Part | Solid] = (),
    extra_cuts: Sequence[Part] = (),
    open_side: bool = True,
) -> Part:
    """Build one half in right-half coordinates, with optional additions for other cases."""
    from build123d import Part

    keys = key_layout(has_ball)
    bodies = [*_key_plates(keys, has_ball), *_base_walls(has_ball)]
    thumb_wall = outline.RIGHT_THUMB_WALL if has_ball else outline.LEFT_THUMB_WALL
    walls = [
        thumb_wall,
        outline.REAR_WALL,
        outline.PINKY_WALL,
    ]
    if not has_ball:
        walls += [
            outline.LEFT_THUMB_END_WALL,
            outline.LEFT_MIDDLE_WALL,
            outline.LEFT_RING_WALL,
        ]
    for wall in walls:
        bodies += _curved_wall(wall, keys)
    side = [
        *_curved_wall(outline.INDEX_WALL, keys),
        *_curved_wall((*outline.THUMB_BRIDGE, thumb_wall[0]), keys),
    ]
    if open_side:
        bodies.append(Part() + side - _side_cut(has_ball))
    else:
        bodies += side
    bodies.append(_rear_corner(keys))
    if has_ball:
        bodies += _ball_supports(keys)
    case = Part() + [*bodies, *extra_bodies]

    screws = RIGHT_SCREWS if has_ball else LEFT_SCREWS
    tab_holes = RIGHT_TAB_HOLES if has_ball else LEFT_TAB_HOLES
    # Upstream leaves out the front clip notch on the right half's thumb keys.
    cuts = [
        _switch_cut(key, switch_opening_mm, not (has_ball and isinstance(name, str)))
        for name, key in keys.items()
    ]
    cuts += [
        cylinders_at(screws, insert_radius_mm, BASE_Z_MM - 1.0, 5.5),
        *(rear_cut(profile, y_min, y_max) for y_min, y_max, profile in PORT_CUTS),
    ]
    hole_bottom_mm = TAB_Z_MM[0] - 0.1
    cuts += [
        cylinders_at(((x, y),), insert_radius_mm, hole_bottom_mm, top - hole_bottom_mm)
        for x, y, top in tab_holes
    ]
    if has_ball:
        cuts += _ball_cuts()
    return case - [*cuts, *extra_cuts]


def _key_plates(keys: dict[KeyName, Key], has_ball: bool) -> list[Solid]:
    """Return the switch plates, the joints between rows, and the webs between columns."""
    front_mm = (12.4, 12.4, 11.6, 11.5, 9.5) if has_ball else (12.4, 12.4, 9.5, 9.5, 9.5)
    pieces = []

    def edge(key: KeyName, x: float, y: float) -> list[Vector]:
        return [keys[key].point(x, y, z) for z in (0.0, -PLATE_MM)]

    def side(key: tuple[int, int], x: float) -> list[Vector]:
        column, row = key
        front = -front_mm[column] if row < 0 else -KEY_HALF_MM
        back = REAR_EDGE_MM if row > 0 else KEY_HALF_MM
        return [*edge(key, x, front), *edge(key, x, back)]

    for column in range(len(COLUMNS)):
        for row in ROWS:
            pieces.append(
                hull([*side((column, row), -KEY_HALF_MM), *side((column, row), KEY_HALF_MM)])
            )
        for row in ROWS[:-1]:
            corners = [edge((column, row), x, KEY_HALF_MM) for x in (-KEY_HALF_MM, KEY_HALF_MM)]
            corners += [
                edge((column, row + 1), x, -KEY_HALF_MM) for x in (-KEY_HALF_MM, KEY_HALF_MM)
            ]
            pieces.append(hull([point for corner in corners for point in corner]))

    # Neighboring columns are joined at the back row, and at the front row where nothing is open.
    webs = [(1, 1), (2, 1), (3, 1), (0, -1), (1, -1)]
    if has_ball:
        webs.append((3, -1))
    for column, row in webs:
        pieces.append(
            hull([*side((column, row), KEY_HALF_MM), *side((column + 1, row), -KEY_HALF_MM)])
        )

    thumbs = [name for name in keys if isinstance(name, str)]
    half = KEY_HALF_MM
    last_edge_mm = 11.5 if has_ball else 8.5
    for name in thumbs:
        xs = (-half, last_edge_mm if name == thumbs[-1] else half)
        pieces.append(hull([p for x in xs for y in (-half, half) for p in edge(name, x, y)]))
    for first, second in pairwise(thumbs):
        pieces.append(
            hull(
                [p for y in (-half, half) for p in (*edge(first, half, y), *edge(second, -half, y))]
            )
        )
    return pieces


def _base_walls(has_ball: bool) -> list[Part]:
    """Return the straight walls around the base, the screw feet, and the adapter tabs."""
    from build123d import Face, Pos, Wire, extrude

    outer = outline.RIGHT_OUTLINE if has_ball else outline.LEFT_OUTLINE
    inner = outline.RIGHT_INNER_OUTLINE if has_ball else outline.LEFT_INNER_OUTLINE

    def prism(points: Sequence[Point], z_min: float, z_max: float) -> Part:
        face = Face(Wire.make_polygon([(x, y, 0.0) for x, y in points], close=True))
        return Pos(0.0, 0.0, z_min) * extrude(face, amount=z_max - z_min, dir=(0, 0, 1))

    foot = prism(outer, BASE_Z_MM, FOOT_TOP_Z_MM) - prism(inner, BASE_Z_MM, FOOT_TOP_Z_MM)
    screws = RIGHT_SCREWS if has_ball else LEFT_SCREWS
    foot &= cylinders_at(screws, FOOT_REACH_MM, BASE_Z_MM, FOOT_TOP_Z_MM - BASE_Z_MM)
    walls = [
        foot,
        prism(outline.LEFT_EDGE, BASE_Z_MM, LEFT_EDGE_TOP_Z_MM),
        prism(PORT_JAMB, *PORT_JAMB_Z_MM),
        prism(outline.PINKY_EDGE, BASE_Z_MM, PINKY_EDGE_TOP_Z_MM),
    ]
    fronts = outline.RIGHT_FRONT_WALLS if has_ball else outline.LEFT_FRONT_WALLS
    walls += [prism(points, BASE_Z_MM, FRONT_WALL_TOP_Z_MM) for points in fronts]
    for center, wall_points in ADAPTER_TABS:
        boss = [
            (
                center[0] + TAB_RADIUS_MM * math.cos(math.radians(angle)),
                center[1] + TAB_RADIUS_MM * math.sin(math.radians(angle)),
            )
            for angle in range(0, 360, 10)
        ]
        walls.append(hull([(x, y, z) for x, y in [*boss, *wall_points] for z in TAB_Z_MM]))
    return walls


def _curved_wall(
    stations: Iterable[Station | FreeStation], keys: dict[KeyName, Key]
) -> list[Solid]:
    """Sweep a wall that rises from the base and curves into the edges of the key plates."""
    profiles = [wall_profile(station, keys) for station in stations]
    # One solid per step keeps the union reliable where the wall folds tightly around a corner.
    return [strip(pair) for pair in pairwise(profiles)]


def wall_profile(
    station: Station | FreeStation, keys: dict[KeyName, Key]
) -> tuple[list[Vector], list[Vector]]:
    """Return the outer and inner curve of one wall profile, from the base upward."""
    azimuth = math.radians(station.azimuth_degrees)
    away = (math.cos(azimuth), math.sin(azimuth), 0.0)
    if isinstance(station, FreeStation):
        top = station.top
        slope = math.radians(station.slope_degrees)
        tangent = _combine((0.0, 0.0, 0.0), (math.cos(slope), away), (-math.sin(slope), (0, 0, 1)))
        inner_top = _combine(top, (-station.wall, away))
    else:
        if station.key == "ring":
            top, normal = _ring_point(station.x, station.y), BALL_AXIS
            thickness_mm = BALL_LIP_TOP_MM - BALL_SEAT_BOTTOM_MM
        else:
            key = keys[station.key]
            top, normal = key.point(station.x, station.y, 0.0), key.normal
            thickness_mm = PLATE_MM
        # The wall leaves the plate in the plate's own plane.
        tangent = _unit(_cross(normal, _cross(away, (0.0, 0.0, 1.0))))
        if _dot(tangent, away) < 0:
            tangent = _combine((0.0, 0.0, 0.0), (-1.0, tangent))
        inner_top = _combine(top, (-thickness_mm, normal))

    base_z = station.straight_top_z
    base = _combine((top[0], top[1], base_z), (station.reach, away))
    inner_base = _combine(base, (-station.wall, away))
    inner_base = (inner_base[0], inner_base[1], min(base_z, inner_top[2] - 0.3))
    curves = []
    for start, end, rise, run in (
        (base, top, station.rise, station.run),
        (inner_base, inner_top, station.inner_rise, station.inner_run),
    ):
        above = _combine(start, (rise, (0.0, 0.0, 1.0)))
        before = _combine(end, (run, tangent))
        curve = [
            _bezier((start, above, before, end), step / CURVE_STEPS)
            for step in range(CURVE_STEPS + 1)
        ]
        curves.append([(start[0], start[1], BASE_Z_MM), *curve])
    return curves[0], curves[1]


def _rear_corner(keys: dict[KeyName, Key]) -> Solid:
    """Join the back wall to the low wall beside the index column."""
    outer, inner = wall_profile(outline.REAR_WALL[0], keys)
    high = [point for point in (*outer, *inner) if 2.0 < point[2] < 16.0]
    low = [(x, y, z) for x, y in ((-95.0, 62.2), (-95.0, 65.9)) for z in (2.0, 5.5)]
    return hull([*high, *low])


def _ball_supports(keys: dict[KeyName, Key]) -> list[Part | Solid]:
    """Return the ball ring and the two legs that carry it from the front of the key plates."""
    from build123d import Axis, Face, Plane, Wire, revolve

    profile = (
        (BALL_LIP_RADIUS_MM - 1.0, BALL_SEAT_BOTTOM_MM),
        (BALL_RING_RADIUS_MM, BALL_SEAT_BOTTOM_MM),
        (BALL_RING_RADIUS_MM, -0.8),
        (25.7, 0.1),
        (25.2, 0.6),
        (24.4, BALL_LIP_TOP_MM),
        (BALL_LIP_RADIUS_MM - 1.0, BALL_LIP_TOP_MM),
    )
    face = Face(Wire.make_polygon([(r, 0.0, z) for r, z in profile], close=True))
    ring = Plane(origin=BALL_CENTER, z_dir=BALL_AXIS) * revolve(face, Axis.Z)

    legs: list[Part | Solid] = [ring]
    for profiles in (*outline.BALL_LEGS, outline.RING_WEB):
        legs += [strip(pair) for pair in pairwise(profiles)]
    legs += [
        hull([ball_point(x, y, axial) for axial, points in pad for x, y in points])
        for pad in RING_PADS
    ]
    # The front wall rises to the bottom edge of the middle and ring finger plates.
    for column, front_mm, wall in ((2, 11.6, (-6.3, -3.3)), (3, 11.5, (-9.9, -6.9))):
        key = keys[column, -1]
        plate = [
            key.point(x, y, z)
            for x in (-KEY_HALF_MM, KEY_HALF_MM)
            for y in (-front_mm, 1.0 - front_mm)
            for z in (0.0, -PLATE_MM)
        ]
        xs = (min(p[0] for p in plate), max(p[0] for p in plate))
        legs.append(hull([*plate, *((x, y, -2.0) for x in xs for y in wall)]))
    return legs


def _ball_cuts() -> list[Part]:
    from build123d import Plane

    plane = Plane(origin=BALL_CENTER, z_dir=BALL_AXIS)
    center = ((0.0, 0.0),)
    seat_mm = BALL_FLANGE_STOP_MM - BALL_SEAT_BOTTOM_MM
    return [
        plane * cylinders_at(center, BALL_SEAT_RADIUS_MM, BALL_SEAT_BOTTOM_MM - 0.5, seat_mm + 0.5),
        plane * cylinders_at(center, BALL_LIP_RADIUS_MM, BALL_FLANGE_STOP_MM - 0.5, 2.0),
        plane
        * cone_between(
            (0.0, BALL_LIP_RADIUS_MM), (BALL_LIP_TOP_MM + 0.5, BALL_LIP_RADIUS_MM + 3.0)
        ),
    ]


def _switch_cut(key: Key, opening_mm: float, front_notch: bool) -> Part:
    from build123d import Plane, Pos

    from print_models.gridfinity import block

    notch_width_mm, notch_depth_mm = CLIP_NOTCH_MM
    below_mm = PLATE_MM + 1.0
    plane = Plane(origin=key.center, x_dir=key.x_axis, z_dir=key.normal)
    opening = block((opening_mm, opening_mm), -below_mm, below_mm + KEYCAP_BOTTOM_MM)
    notch_sides = 2 if front_notch else 1
    notch = Pos(0.0, (2 - notch_sides) * notch_depth_mm / 2.0, 0.0) * block(
        (notch_width_mm, opening_mm + notch_sides * notch_depth_mm),
        -below_mm,
        below_mm - CLIP_PLATE_MM,
    )
    return plane * (opening + notch)


def rear_cut(profile: Sequence[Point], y_min: float, y_max: float) -> Part:
    from build123d import Face, Wire, extrude

    face = Face(Wire.make_polygon([(x, y_min, z) for x, z in profile], close=True))
    return extrude(face, amount=y_max - y_min, dir=(0, 1, 0))


def rear_plug(bottom_mm: float, gap_mm: float) -> Part:
    """Return a plate that fills the rear opening from below, for controller holders."""
    left_mm, right_mm = -94.28 + gap_mm, -63.58 - gap_mm
    y_min, y_max = REAR_PLUG_Y_MM
    plug = rear_cut(
        (
            (left_mm, bottom_mm),
            (left_mm, -0.93 - gap_mm),
            (-89.95 + gap_mm, 4.0 - gap_mm),
            (-65.25 - gap_mm, 4.0 - gap_mm),
            (right_mm, 2.1 - gap_mm),
            (right_mm, bottom_mm),
        ),
        y_min,
        y_max,
    )
    # A lip behind the top edge blocks the light and keeps the holder from pulling out.
    return plug + rear_cut(
        (
            (left_mm, bottom_mm),
            (left_mm, -0.93 - gap_mm),
            (-88.18 + gap_mm, 6.0 - gap_mm),
            (-65.0 - gap_mm, 6.0 - gap_mm),
            (right_mm, 4.6 - gap_mm),
            (right_mm, bottom_mm),
        ),
        y_min,
        63.67 - gap_mm,
    )


def _side_cut(has_ball: bool) -> Part:
    from build123d import Face, Wire, extrude

    opening = RIGHT_SIDE_OPENING if has_ball else LEFT_SIDE_OPENING
    points = [(-106.0, y, z) for y, z in opening]
    return extrude(Face(Wire.make_polygon(points, close=True)), amount=30.0, dir=(1, 0, 0))


def _build_bottom_plate(has_ball: bool, thickness_mm: float) -> Part:
    """Build an openwork plate with countersunk screws and recesses for round rubber feet."""
    from build123d import Face, Pos, Wire, extrude

    screws = RIGHT_SCREWS if has_ball else LEFT_SCREWS
    feet = RIGHT_FEET if has_ball else LEFT_FEET
    openings = outline.RIGHT_PLATE_OPENINGS if has_ball else outline.LEFT_PLATE_OPENINGS
    edge = outline.RIGHT_PLATE_EDGE if has_ball else outline.LEFT_PLATE_EDGE
    bottom_z = BASE_Z_MM - thickness_mm

    def wire(points: Sequence[Point]) -> Wire:
        return Wire.make_polygon([(x, y, bottom_z) for x, y in points], close=True)

    face = Face(wire(edge), [wire(points) for points in openings])
    plate = extrude(face, amount=thickness_mm, dir=(0, 0, 1))
    plate -= cylinders_at(feet, FOOT_RADIUS_MM, bottom_z, FOOT_DEPTH_MM)
    plate -= cylinders_at(screws, SCREW_RADIUS_MM, bottom_z, thickness_mm)
    head_depth_mm = SCREW_HEAD_RADIUS_MM - SCREW_RADIUS_MM
    head = cone_between(
        (bottom_z, SCREW_HEAD_RADIUS_MM), (bottom_z + head_depth_mm, SCREW_RADIUS_MM)
    )
    return plate - [Pos(x, y, 0.0) * head for x, y in screws]


def _ring_point(angle_degrees: float, radius_mm: float) -> Vector:
    """Return a point on the top of the ball ring; zero degrees is its highest side."""
    angle = math.radians(angle_degrees)
    return ball_point(radius_mm * math.cos(angle), radius_mm * math.sin(angle), BALL_LIP_TOP_MM)


def ball_point(x: float, y: float, axial: float) -> Vector:
    """Convert a point measured from the ball center and along its seat axis."""
    return _combine(
        BALL_CENTER,
        (axial, BALL_AXIS),
        (x, (BALL_AXIS[2], 0.0, -BALL_AXIS[0])),
        (y, (0.0, 1.0, 0.0)),
    )


def strip(profiles: Sequence[tuple[Sequence[Vector], Sequence[Vector]]]) -> Solid:
    """Join matching outer and inner curves into one closed solid of triangles."""
    sections = [[*outer, *reversed(inner)] for outer, inner in profiles]
    count = len(sections[0])
    triangles: list[tuple[Vector, Vector, Vector]] = []
    for first, second in pairwise(sections):
        for index in range(count):
            after = (index + 1) % count
            triangles.append((first[index], first[after], second[after]))
            triangles.append((first[index], second[after], second[index]))
    for section in (sections[0], sections[-1]):
        for index in range(count // 2 - 1):
            other = count - 1 - index
            triangles.append((section[index], section[index + 1], section[other - 1]))
            triangles.append((section[index], section[other - 1], section[other]))
    return _solid(triangles)


def hull(points: Sequence[Vector]) -> Solid:
    """Return the convex hull of the points."""
    from scipy.spatial import ConvexHull

    hull = ConvexHull(points)
    # Merge coplanar triangles so the boolean operations see one face per side.
    facets: dict[tuple[float, ...], set[int]] = {}
    for equation, simplex in zip(hull.equations, hull.simplices, strict=True):
        key = next(
            (k for k in facets if max(abs(a - b) for a, b in zip(k, equation, strict=True)) < 1e-6),
            tuple(equation),
        )
        facets.setdefault(key, set()).update(int(index) for index in simplex)
    polygons = []
    for (nx, ny, nz, _), indices in facets.items():
        normal = (nx, ny, nz)
        vertices = [points[index] for index in indices]
        middle = tuple(sum(axis) / len(vertices) for axis in zip(*vertices, strict=True))
        x_axis = _unit(_combine(vertices[0], (-1.0, middle)))
        y_axis = _cross(normal, x_axis)
        vertices.sort(
            key=lambda p, m=middle, x=x_axis, y=y_axis: math.atan2(
                _dot(_combine(p, (-1.0, m)), y), _dot(_combine(p, (-1.0, m)), x)
            )
        )
        polygons.append(vertices)
    return _solid(polygons)


def _solid(polygons: Iterable[Sequence[Vector]]) -> Solid:
    """Return a solid bounded by flat polygons, skipping any without area."""
    from build123d import Face, Shell, Solid, Wire

    faces = []
    for polygon in polygons:
        first, second, third = polygon[:3]
        area = _cross(_combine(second, (-1.0, first)), _combine(third, (-1.0, first)))
        if len(polygon) > 3 or math.sqrt(_dot(area, area)) > 1e-6:
            faces.append(Face(Wire.make_polygon(polygon, close=True)))
    solid = Solid(Shell(faces))
    return solid if solid.volume > 0 else Solid(solid.wrapped.Reversed())


def _bezier(points: Sequence[Vector], step: float) -> Vector:
    rest = 1.0 - step
    weights = (rest**3, 3.0 * step * rest**2, 3.0 * step**2 * rest, step**3)
    return _combine((0.0, 0.0, 0.0), *zip(weights, points, strict=True))


def _combine(origin: Sequence[float], *terms: tuple[float, Sequence[float]]) -> Vector:
    x, y, z = origin
    for scale, vector in terms:
        x += scale * vector[0]
        y += scale * vector[1]
        z += scale * vector[2]
    return (x, y, z)


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Sequence[float], b: Sequence[float]) -> Vector:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(a: Sequence[float]) -> Vector:
    length = math.sqrt(_dot(a, a))
    return (a[0] / length, a[1] / length, a[2] / length)


def validate(
    switch_opening_mm: float, insert_hole_diameter_mm: float, bottom_plate_thickness_mm: float
) -> None:
    if not 13.5 <= switch_opening_mm <= 14.5:
        raise ValueError("switch_opening_mm must be between 13.5 and 14.5 for MX switches")
    if not 4.0 <= insert_hole_diameter_mm <= 6.5:
        raise ValueError("insert_hole_diameter_mm must be between 4 and 6.5 for M4 inserts")
    if bottom_plate_thickness_mm < SCREW_HEAD_RADIUS_MM - SCREW_RADIUS_MM + 0.1:
        raise ValueError("bottom_plate_thickness_mm is too thin for the countersunk screws")
