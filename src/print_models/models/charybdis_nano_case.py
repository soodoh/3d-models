"""Parametric handwired case for a 3x5 Charybdis Nano split keyboard."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

NAME = "charybdis_nano_case"
DESCRIPTION = "Handwired Charybdis Nano halves, bottom plates, and rear controller holders."
PARAMETERS = {
    "row_spacing_mm": 21.8,
    "row_rise_mm": 2.6,
    "row_tilt_degrees": 14.5,
    "column_spread_mm": 0.0,
    "thumb_offset_x_mm": 0.0,
    "thumb_offset_y_mm": 0.0,
    "thumb_offset_z_mm": 0.0,
    "switch_opening_mm": 13.9,
    "wall_thickness_mm": 3.0,
    "floor_z_mm": -14.0,
    "bottom_plate_thickness_mm": 2.5,
    "fit_clearance_mm": 0.25,
}
PRINT_NOTES = (
    "Print the cases upright with supports under the key wells and ball seat, and the bottom "
    "plates and holders flat. Glue the trackball top housing into its seat. The controller holder "
    "slides into the rear opening from below and the bottom plate keeps it there. Use M4 heat-set "
    "inserts (6 mm wide, 5 mm long) and M4x8 countersunk screws. Key positions and the ball seat "
    "are derived from the Bastard Keyboards Charybdis Nano and Skeletyl by Quentin Lebastard, "
    "CC BY-NC-SA 4.0; keep that attribution and license for redistributed derivatives."
)

Vector = tuple[float, float, float]

# Middle-row key of each column: x, y, z, and roll, from the index column to the pinky column.
# The thumb is toward -X and the back of the keyboard toward +Y; the left half is mirrored.
COLUMNS = (
    (-84.38, 27.42, 17.12, 25.1),
    (-64.96, 26.78, 9.15, 20.1),
    (-46.26, 30.01, -1.67, 15.1),
    (-23.94, 26.38, -1.88, 10.1),
    (-2.06, 14.64, 0.81, 5.1),
)
ROWS = (-1, 0, 1)
# Thumb keys from the outside in: center, direction of local X, and plate normal.
THUMB_KEYS = (
    ((-98.46, -34.22, 8.35), (0.6879, 0.4946, 0.5312), (-0.4102, -0.3388, 0.8467)),
    ((-83.06, -24.95, 18.47), (0.7888, 0.4027, 0.4644), (-0.3421, -0.3402, 0.8759)),
    ((-63.67, -18.30, 27.20), (0.9229, 0.1567, 0.3517), (-0.2902, -0.3174, 0.9028)),
)
PLATE_TOP_MM = 2.2
PLATE_BOTTOM_MM = -1.8
KEY_HALF_MM = 9.5
# The cavity stops short of the plate edge so the webs between stepped columns stay thick.
CAVITY_HALF_MM = 7.8
CLIP_PLATE_MM = 1.5
KEYCAP_SIZE_MM = 18.6
KEYCAP_BOTTOM_MM = PLATE_TOP_MM + 2.5
SWITCH_DEPTH_MM = 8.3

BALL_CENTER = (-49.29, -32.04, 23.79)
BALL_AXIS = (-0.5, 0.0, math.sqrt(3.0) / 2.0)
BALL_SEAT_RADIUS_MM = 23.0
BALL_LIP_RADIUS_MM = 21.5
# Distances from the ball center along the seat axis.
BALL_SEAT_BOTTOM_MM = -5.0
BALL_FLANGE_STOP_MM = -1.0
BALL_LIP_TOP_MM = 1.0
BALL_ASSEMBLY_BOTTOM_MM = -30.0

INSERT_RADIUS_MM = 2.75
INSERT_DEPTH_MM = 7.0
SCREW_POST_RADIUS_MM = 5.2
SCREW_POST_HEIGHT_MM = 8.0
SCREW_RADIUS_MM = 2.2
SCREW_HEAD_RADIUS_MM = 4.2
# Each screw follows the key column (or the thumb cluster) whose wall supports it.
THUMB = "thumb"
SHARED_SCREWS = (
    (3.2, -11.5, 4),
    (3.2, 41.5, 4),
    (-28.0, 53.5, 3),
    (-88.0, 1.0, 0),
    (-101.0, -36.0, THUMB),
)
RIGHT_SCREWS = (*SHARED_SCREWS, (-68.5, -31.0, THUMB))
LEFT_SCREWS = (*SHARED_SCREWS, (-58.0, -22.0, THUMB))

BAY_LEFT_MM = -96.0
BAY_RIGHT_MM = -53.0
BAY_BACK_Y_MM = 64.0
BAY_HEIGHT_MM = 17.0
PORT_CENTER_X_MM = -74.5
PORT_WIDTH_MM = 31.0
PORT_HEIGHT_MM = 12.0


@dataclass(frozen=True)
class Key:
    """Pose of one switch plate."""

    center: Vector
    x_axis: Vector
    normal: Vector

    @property
    def y_axis(self) -> Vector:
        return _cross(self.normal, self.x_axis)

    def point(self, x: float, y: float, z: float) -> Vector:
        return _combine(self.center, (x, self.x_axis), (y, self.y_axis), (z, self.normal))


def build(
    row_spacing_mm: float = 21.8,
    row_rise_mm: float = 2.6,
    row_tilt_degrees: float = 14.5,
    column_spread_mm: float = 0.0,
    thumb_offset_x_mm: float = 0.0,
    thumb_offset_y_mm: float = 0.0,
    thumb_offset_z_mm: float = 0.0,
    switch_opening_mm: float = 13.9,
    wall_thickness_mm: float = 3.0,
    floor_z_mm: float = -14.0,
    bottom_plate_thickness_mm: float = 2.5,
    fit_clearance_mm: float = 0.25,
):
    """Build both halves with their bottom plates and controller holders."""
    grid, thumbs = key_layout(
        row_spacing_mm=row_spacing_mm,
        row_rise_mm=row_rise_mm,
        row_tilt_degrees=row_tilt_degrees,
        column_spread_mm=column_spread_mm,
        thumb_offset=(thumb_offset_x_mm, thumb_offset_y_mm, thumb_offset_z_mm),
    )
    _validate(
        keys=[*grid.values(), *thumbs],
        switch_opening_mm=switch_opening_mm,
        wall_thickness_mm=wall_thickness_mm,
        floor_z_mm=floor_z_mm,
        bottom_plate_thickness_mm=bottom_plate_thickness_mm,
        fit_clearance_mm=fit_clearance_mm,
    )
    right, right_plate = _build_half(
        grid,
        thumbs[:2],
        True,
        switch_opening_mm,
        wall_thickness_mm,
        floor_z_mm,
        bottom_plate_thickness_mm,
    )
    left, left_plate = _build_half(
        grid,
        thumbs,
        False,
        switch_opening_mm,
        wall_thickness_mm,
        floor_z_mm,
        bottom_plate_thickness_mm,
    )
    port_shift_mm = grid[0, 0].center[0] - COLUMNS[0][0]
    holder = _build_holder(floor_z_mm, wall_thickness_mm, fit_clearance_mm, port_shift_mm)
    return {
        "right_case": right,
        "left_case": left.mirror("YZ"),
        "right_bottom_plate": right_plate,
        "left_bottom_plate": left_plate.mirror("YZ"),
        "right_controller_holder": holder,
        "left_controller_holder": holder.mirror("YZ"),
    }


def key_layout(
    *,
    row_spacing_mm: float = 21.8,
    row_rise_mm: float = 2.6,
    row_tilt_degrees: float = 14.5,
    column_spread_mm: float = 0.0,
    thumb_offset: Vector = (0.0, 0.0, 0.0),
) -> tuple[dict[tuple[int, int], Key], list[Key]]:
    """Return the finger keys by (column, row) and the thumb keys, in right-half coordinates."""
    grid = {}
    for column, (x, y, z, roll_degrees) in enumerate(COLUMNS):
        roll = math.radians(roll_degrees)
        x_axis = (math.cos(roll), 0.0, -math.sin(roll))
        up = (math.sin(roll), 0.0, math.cos(roll))
        spread = column_spread_mm * (column - (len(COLUMNS) - 1))
        for row in ROWS:
            tilt = math.radians(row_tilt_degrees) * row
            center = _combine(
                (x + spread, y, z),
                (row * row_spacing_mm, (0.0, 1.0, 0.0)),
                (abs(row) * row_rise_mm, up),
            )
            normal = _combine((0, 0, 0), (-math.sin(tilt), (0, 1, 0)), (math.cos(tilt), up))
            grid[column, row] = Key(center, x_axis, normal)
    offset = _combine(thumb_offset, (-column_spread_mm * (len(COLUMNS) - 1), (1.0, 0.0, 0.0)))
    thumbs = []
    for center, x_axis, normal in THUMB_KEYS:
        normal = _unit(normal)
        x_axis = _unit(_combine(x_axis, (-_dot(x_axis, normal), normal)))
        thumbs.append(Key(_combine(center, (1.0, offset)), x_axis, normal))
    return grid, thumbs


def screw_positions(
    has_ball: bool, grid: dict[tuple[int, int], Key], thumbs: Sequence[Key]
) -> list[tuple[float, float]]:
    """Return the bottom-plate screws of one half, moved along with the keys they sit beside."""
    positions = []
    for x, y, anchor in RIGHT_SCREWS if has_ball else LEFT_SCREWS:
        if anchor == THUMB:
            moved, original = thumbs[0].center, THUMB_KEYS[0][0]
        else:
            moved, original = grid[anchor, 0].center, COLUMNS[anchor]
        positions.append((x + moved[0] - original[0], y + moved[1] - original[1]))
    return positions


def _build_half(
    grid: dict[tuple[int, int], Key],
    thumbs: Sequence[Key],
    has_ball: bool,
    switch_opening_mm: float,
    wall_mm: float,
    floor_z_mm: float,
    plate_mm: float,
):
    import cadquery as cq

    outer = _fuse(_pieces(grid, thumbs, has_ball, wall_mm, floor_z_mm))
    inner = _fuse(_pieces(grid, thumbs, has_ball, 0.0, floor_z_mm - 1.0))
    shift_mm = grid[0, 0].center[0] - COLUMNS[0][0]
    bay = _box(
        BAY_LEFT_MM + shift_mm,
        BAY_RIGHT_MM + shift_mm,
        40.0,
        BAY_BACK_Y_MM,
        floor_z_mm,
        BAY_HEIGHT_MM,
    )
    bay_inner = _box(
        BAY_LEFT_MM + shift_mm + wall_mm,
        BAY_RIGHT_MM + shift_mm - wall_mm,
        40.0,
        BAY_BACK_Y_MM - wall_mm,
        floor_z_mm - 1.0,
        BAY_HEIGHT_MM + 1.0 - wall_mm,
    )
    outer = outer.fuse(bay).clean()
    slab = outer.intersect(_box(-200, 200, -200, 200, floor_z_mm, 0.5))
    footprint = cq.Workplane("XY").newObject([slab]).faces("<Z").val().outerWire()
    # Shrinking the footprint keeps every vertical wall at full thickness where columns step.
    inset = max(_simplify(footprint).offset2D(-wall_mm), key=lambda wire: wire.Length())
    limit = cq.Solid.extrudeLinear(inset, [], cq.Vector(0, 0, 120)).translate(cq.Vector(0, 0, -1))
    cavity = inner.fuse(bay_inner).intersect(limit)
    screws = screw_positions(has_ball, grid, thumbs)
    posts = cq.Workplane("XY", origin=(0, 0, floor_z_mm)).pushPoints(screws)
    posts = posts.circle(SCREW_POST_RADIUS_MM).extrude(SCREW_POST_HEIGHT_MM).vals()
    shell = outer.cut(cavity).fuse(*[post.intersect(outer) for post in posts])

    cuts = []
    for key in [*grid.values(), *thumbs]:
        cuts.extend(_switch_cuts(key, switch_opening_mm))
    holes = cq.Workplane("XY", origin=(0, 0, floor_z_mm)).pushPoints(screws)
    cuts.extend(holes.circle(INSERT_RADIUS_MM).extrude(INSERT_DEPTH_MM).vals())
    cuts.append(
        _box(
            PORT_CENTER_X_MM + shift_mm - PORT_WIDTH_MM / 2.0,
            PORT_CENTER_X_MM + shift_mm + PORT_WIDTH_MM / 2.0,
            BAY_BACK_Y_MM - wall_mm - 1.0,
            BAY_BACK_Y_MM + 1.0,
            floor_z_mm - 1.0,
            PORT_HEIGHT_MM + 1.0,
        )
    )
    if has_ball:
        cuts.append(
            _ball_cylinder(BALL_SEAT_RADIUS_MM, BALL_SEAT_BOTTOM_MM - 1.0, BALL_FLANGE_STOP_MM)
        )
        cuts.append(_ball_cylinder(BALL_LIP_RADIUS_MM, BALL_FLANGE_STOP_MM - 1.0, 40.0))
    case = cq.Workplane("XY").newObject([shell.cut(*cuts).clean()])
    if case.solids().size() != 1:
        raise ValueError("this layout leaves a screw post or wall detached from the case")

    plate = cq.Workplane("XY").newObject(
        [cq.Solid.extrudeLinear(footprint, [], cq.Vector(0, 0, -plate_mm))]
    )
    bottom_z_mm = floor_z_mm - plate_mm
    head_depth_mm = SCREW_HEAD_RADIUS_MM - SCREW_RADIUS_MM
    for x_mm, y_mm in screws:
        hole = cq.Workplane("XY", origin=(x_mm, y_mm, bottom_z_mm))
        plate = plate.cut(hole.circle(SCREW_RADIUS_MM).extrude(plate_mm))
        plate = plate.cut(
            hole.circle(SCREW_HEAD_RADIUS_MM)
            .workplane(offset=head_depth_mm)
            .circle(SCREW_RADIUS_MM)
            .loft(combine=True)
        )
    return case, plate


def _pieces(
    grid: dict[tuple[int, int], Key],
    thumbs: Sequence[Key],
    has_ball: bool,
    wall_mm: float,
    floor_z_mm: float,
) -> list:
    """Return convex columns that fill the case, or its cavity when the wall is zero."""
    levels = (PLATE_TOP_MM, PLATE_BOTTOM_MM) if wall_mm else (PLATE_BOTTOM_MM,)
    last_column = len(COLUMNS) - 1
    pieces = []

    def corner(key: Key, x: int, y: int, x_open: bool, y_open: bool) -> list[Vector]:
        shared_mm = KEY_HALF_MM if wall_mm else CAVITY_HALF_MM
        x_mm = x * (KEY_HALF_MM + wall_mm if x_open else shared_mm)
        y_mm = y * (KEY_HALF_MM + wall_mm if y_open else shared_mm)
        return [key.point(x_mm, y_mm, z) for z in levels]

    def finger(column: int, row: int, x: int, y: int) -> list[Vector]:
        x_open = column == (0 if x < 0 else last_column)
        beside_thumb = not wall_mm and y < 0 and column < 2
        return corner(grid[column, row], x, y, x_open, row == y and not beside_thumb)

    def thumb(index: int, x: int, y: int) -> list[Vector]:
        x_open = index == (0 if x < 0 else len(thumbs) - 1)
        return corner(thumbs[index], x, y, x_open, bool(wall_mm) or y < 0)

    def add(*corners: Iterable[Vector]) -> None:
        # The tilted ball housing would otherwise reach below the floor.
        points = [(x, y, max(z, floor_z_mm)) for group in corners for x, y, z in group]
        pieces.append(_column(points, floor_z_mm))

    sides = (-1, 1)
    for column in range(last_column + 1):
        for row in ROWS:
            add(*(finger(column, row, x, y) for x in sides for y in sides))
            if row < ROWS[-1]:
                add(
                    *(finger(column, row, x, 1) for x in sides),
                    *(finger(column, row + 1, x, -1) for x in sides),
                )
            if column < last_column:
                add(
                    *(finger(column, row, 1, y) for y in sides),
                    *(finger(column + 1, row, -1, y) for y in sides),
                )
            if column < last_column and row < ROWS[-1]:
                add(
                    finger(column, row, 1, 1),
                    finger(column + 1, row, -1, 1),
                    finger(column, row + 1, 1, -1),
                    finger(column + 1, row + 1, -1, -1),
                )

    for index in range(len(thumbs)):
        add(*(thumb(index, x, y) for x in sides for y in sides))
        if index:
            add(*(thumb(index - 1, 1, y) for y in sides), *(thumb(index, -1, y) for y in sides))
    front = ROWS[0]
    add(finger(0, front, -1, -1), thumb(0, -1, 1), thumb(0, 1, 1), thumb(1, -1, 1))
    add(finger(0, front, -1, -1), finger(0, front, 1, -1), thumb(1, -1, 1), thumb(1, 1, 1))
    if not has_ball:
        add(finger(0, front, 1, -1), finger(1, front, -1, -1), thumb(1, 1, 1), thumb(2, -1, 1))
        add(finger(1, front, -1, -1), finger(1, front, 1, -1), thumb(2, -1, 1), thumb(2, 1, 1))
        return pieces

    # Ball housing: the seat plus the tilted space for the sensor assembly below it.
    radius_mm = BALL_SEAT_RADIUS_MM + wall_mm
    top_mm = BALL_LIP_TOP_MM if wall_mm else BALL_SEAT_BOTTOM_MM
    add(_ball_ring(radius_mm, top_mm), _ball_ring(radius_mm, BALL_ASSEMBLY_BOTTOM_MM))
    # Close the gaps between the housing, the front row, and the thumb keys.
    for column in (1, 2, 3):
        edge = [*finger(column, front, -1, -1), *finger(column, front, 1, -1)]
        if column == 3 and not wall_mm:
            # Leave a wall where the cavity ends beside the pinky column.
            edge[-1] = grid[column, front].point(KEY_HALF_MM - 4.0, -KEY_HALF_MM, levels[0])
        add(edge, [(x, y - 14.0, z) for x, y, z in edge])
    for column in (1, 2):
        edge = [*finger(column, front, 1, -1), *finger(column + 1, front, -1, -1)]
        add(edge, [(x, y - 14.0, z) for x, y, z in edge])
    edge = [*finger(0, front, 1, -1), *finger(1, front, -1, -1)]
    front_edge = [(x, y - 14.0, z) for x, y, z in edge[-len(levels) :]]
    add(edge, front_edge, thumb(1, 1, 1))
    low_side = [p for p in _ball_ring(radius_mm, top_mm) if p[0] < BALL_CENTER[0] - 14.0]
    add(thumb(1, 1, 1), thumb(1, 1, -1), low_side)
    back_edge = [*finger(1, front, 1, -1), *finger(2, front, -1, -1)]
    add(front_edge, [(x, y - 14.0, z) for x, y, z in back_edge], low_side)
    if wall_mm:
        corner_edge = finger(3, front, 1, -1)
        add(corner_edge, finger(4, front, -1, -1), [(x, y - 14.0, z) for x, y, z in corner_edge])
    else:
        # Overlap the cavity sections that only meet edge to edge, or thin curtains remain.
        thumb_side = [*finger(0, front, 1, -1), *finger(1, front, -1, -1), *thumb(1, 1, 1)]
        for ends in ([*finger(0, front, -1, -1), *thumb(1, -1, 1)], low_side):
            joint = [*thumb_side, *front_edge, *ends]
            add([(x, y, z - 1.0) for x, y, z in joint])
    return pieces


def _switch_cuts(key: Key, opening_mm: float) -> list:
    clip_top_mm = PLATE_TOP_MM - CLIP_PLATE_MM
    return [
        _key_box(key, opening_mm, opening_mm, PLATE_BOTTOM_MM - 3.0, KEYCAP_BOTTOM_MM + 0.1),
        _key_box(key, 5.0, opening_mm + 1.6, PLATE_BOTTOM_MM - 3.0, clip_top_mm),
        _key_box(key, 15.8, 15.8, PLATE_TOP_MM, KEYCAP_BOTTOM_MM + 0.1),
        _key_box(key, KEYCAP_SIZE_MM, KEYCAP_SIZE_MM, KEYCAP_BOTTOM_MM, KEYCAP_BOTTOM_MM + 20.0),
    ]


def _build_holder(floor_z_mm: float, wall_mm: float, clearance_mm: float, shift_mm: float):
    """Build the rear port plate with a tray for the controller, TRRS jack, and reset button."""
    import cadquery as cq

    lip_mm = 1.5
    half_width_mm = PORT_WIDTH_MM / 2.0 - clearance_mm
    height_mm = PORT_HEIGHT_MM - clearance_mm
    board_width_mm, board_length_mm = 18.3, 33.8
    jack_width_mm, jack_length_mm = 6.4, 12.4
    board_x_mm = -half_width_mm + 1.6 + board_width_mm / 2.0
    jack_x_mm = half_width_mm - 2.0 - jack_width_mm / 2.0
    ledge_mm = 3.0
    usb_z_mm = ledge_mm + 1.2 + 1.6
    jack_z_mm = 1.2 + 2.5

    # Local frame: Y=0 is the inside of the wall, +Y points out of the case.
    inside = -clearance_mm
    outside = wall_mm + clearance_mm
    body = _box(-half_width_mm, half_width_mm, inside - 0.1, outside + 0.1, 0, height_mm)
    inner_lip = _box(
        -half_width_mm - lip_mm, half_width_mm + lip_mm, inside - lip_mm, inside, 0, height_mm
    )
    outer_lip = _box(
        -half_width_mm - lip_mm, half_width_mm + lip_mm, outside, outside + 1.2, 0, height_mm
    )
    front = inside - lip_mm
    tray = _box(-half_width_mm, half_width_mm, front - board_length_mm - 1.6, front, 0, 1.2)
    back_stop = _box(
        board_x_mm - board_width_mm / 2.0 - 1.6,
        board_x_mm + board_width_mm / 2.0 + 1.6,
        front - board_length_mm - 1.6,
        front - board_length_mm,
        0,
        ledge_mm + 1.6,
    )
    parts = [inner_lip, outer_lip, tray, back_stop]
    for side in (-1, 1):
        edge = board_x_mm + side * board_width_mm / 2.0
        parts.append(
            _box(*sorted((edge, edge + side * 1.6)), front - board_length_mm, front, 0, 4.6)
        )
        # The board sits on narrow ledges so the soldered pins hang free.
        for y_mm in (front - board_length_mm, front - 2.0):
            parts.append(_box(*sorted((edge, edge - side * 1.0)), y_mm, y_mm + 2.0, 0, ledge_mm))
        jack_edge = jack_x_mm + side * jack_width_mm / 2.0
        parts.append(
            _box(
                *sorted((jack_edge, jack_edge + side * 1.2)), front - jack_length_mm, front, 0, 4.6
            )
        )
    parts.append(
        _box(
            jack_x_mm - jack_width_mm / 2.0 - 1.2,
            jack_x_mm + jack_width_mm / 2.0 + 1.2,
            front - jack_length_mm - 1.6,
            front - jack_length_mm,
            0,
            3.0,
        )
    )
    solid = body.fuse(*parts)

    face = outside + 1.2
    skin = front + 1.4
    button_z_mm = height_mm - 2.9
    usb = _box(board_x_mm - 4.8, board_x_mm + 4.8, front - 1, face + 1, usb_z_mm - 1.9, 3.8)
    usb_recess = _box(board_x_mm - 6.6, board_x_mm + 6.6, skin, face + 1, usb_z_mm - 3.7, 7.4)

    def bore(x_mm: float, z_mm: float, radius_mm: float, start: float, end: float):
        plane = cq.Workplane("XZ", origin=(x_mm, start, z_mm))
        return plane.circle(radius_mm).extrude(-(end - start)).val()

    cuts = [
        usb,
        usb_recess,
        bore(jack_x_mm, jack_z_mm, 2.7, front - 1, face + 1),
        bore(jack_x_mm, button_z_mm, 1.2, front - 1, face + 1),
        _box(jack_x_mm - 2.2, jack_x_mm + 2.2, front - 1, skin, button_z_mm - 2.2, 4.4),
    ]
    # Leave the plug room below the reset button so its actuator stays supported.
    cuts.append(_box(jack_x_mm - 4.4, jack_x_mm + 4.4, skin, face + 1, 0.0, jack_z_mm + 2.9))
    solid = solid.cut(*cuts).clean()
    return (
        cq.Workplane("XY")
        .newObject([solid])
        .translate((PORT_CENTER_X_MM + shift_mm, BAY_BACK_Y_MM - wall_mm, floor_z_mm))
    )


def _box(x_min: float, x_max: float, y_min: float, y_max: float, z_min: float, height: float):
    import cadquery as cq

    return cq.Solid.makeBox(x_max - x_min, y_max - y_min, height, cq.Vector(x_min, y_min, z_min))


def _key_box(key: Key, x_mm: float, y_mm: float, z_min: float, z_max: float):
    import cadquery as cq

    plane = cq.Plane(origin=key.center, xDir=key.x_axis, normal=key.normal)
    return cq.Workplane(plane).workplane(offset=z_min).rect(x_mm, y_mm).extrude(z_max - z_min).val()


def _ball_cylinder(radius_mm: float, start_mm: float, end_mm: float):
    import cadquery as cq

    start = _combine(BALL_CENTER, (start_mm, BALL_AXIS))
    return cq.Solid.makeCylinder(
        radius_mm, end_mm - start_mm, cq.Vector(*start), cq.Vector(*BALL_AXIS)
    )


def _ball_ring(radius_mm: float, along_mm: float, segments: int = 48) -> list[Vector]:
    side = (BALL_AXIS[2], 0.0, -BALL_AXIS[0])
    center = _combine(BALL_CENTER, (along_mm, BALL_AXIS))
    # Circumscribe the circle so the flat segments never cut into its radius.
    radius_mm /= math.cos(math.pi / segments)
    points = []
    for step in range(segments):
        angle = 2.0 * math.pi * step / segments
        points.append(
            _combine(
                center,
                (radius_mm * math.cos(angle), side),
                (radius_mm * math.sin(angle), (0.0, 1.0, 0.0)),
            )
        )
    return points


def _column(points: Sequence[Vector], floor_z_mm: float):
    """Return the convex hull of the points and their projection onto the floor."""
    import cadquery as cq
    from scipy.spatial import ConvexHull

    points = [*points, *((x, y, floor_z_mm) for x, y, _ in points)]
    hull = ConvexHull(points)
    facets: dict[tuple[float, ...], set[int]] = {}
    for equation, simplex in zip(hull.equations, hull.simplices, strict=True):
        key = next(
            (k for k in facets if max(abs(a - b) for a, b in zip(k, equation, strict=True)) < 1e-6),
            tuple(equation),
        )
        facets.setdefault(key, set()).update(int(index) for index in simplex)
    faces = []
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
        wire = cq.Wire.makePolygon([cq.Vector(*vertex) for vertex in vertices], close=True)
        faces.append(cq.Face.makeFromWires(wire))
    return cq.Solid.makeSolid(cq.Shell.makeShell(faces))


def _simplify(outline):
    """Drop tiny and nearly straight segments, which make the CAD kernel's offset fail."""
    import cadquery as cq

    points = [vertex.toTuple() for vertex in outline.Vertices()]
    changed = True
    while changed:
        changed = False
        for index, point in enumerate(points):
            before, after = points[index - 1], points[(index + 1) % len(points)]
            span = max(math.dist(before, after), 1e-9)
            (ax, ay, _), (bx, by, _), (px, py, _) = before, after, point
            offset = abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / span
            if math.dist(before, point) < 0.2 or offset < 0.02:
                del points[index]
                changed = True
                break
    return cq.Wire.makePolygon([cq.Vector(*point) for point in points], close=True)


def _fuse(solids: Sequence):
    return solids[0].fuse(*solids[1:]).clean()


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


def _validate(
    *,
    keys: Sequence[Key],
    switch_opening_mm: float,
    wall_thickness_mm: float,
    floor_z_mm: float,
    bottom_plate_thickness_mm: float,
    fit_clearance_mm: float,
) -> None:
    if not 13.5 <= switch_opening_mm <= 14.5:
        raise ValueError("switch_opening_mm must be between 13.5 and 14.5 for MX switches")
    if not 2.0 <= wall_thickness_mm <= 5.0:
        raise ValueError("wall_thickness_mm must be between 2 and 5")
    if bottom_plate_thickness_mm < SCREW_HEAD_RADIUS_MM - SCREW_RADIUS_MM + 0.2:
        raise ValueError("bottom_plate_thickness_mm is too thin for the countersunk screws")
    if not 0.0 <= fit_clearance_mm <= 0.6:
        raise ValueError("fit_clearance_mm must be between 0 and 0.6")
    for first, key in enumerate(keys):
        for other in keys[first + 1 :]:
            if math.dist(key.center, other.center) < 18.5:
                raise ValueError("key spacing leaves neighboring keycaps overlapping")
    lowest_mm = min(
        key.point(x, y, PLATE_TOP_MM - SWITCH_DEPTH_MM)[2]
        for key in keys
        for x in (-7.0, 7.0)
        for y in (-7.0, 7.0)
    )
    if floor_z_mm > lowest_mm - 1.0:
        raise ValueError(f"floor_z_mm must be at most {lowest_mm - 1.0:.1f} to clear the switches")
