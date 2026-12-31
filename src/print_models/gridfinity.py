"""Gridfinity bins and baseplates built with build123d.

Dimensions follow the Gridfinity profile as implemented by cq-gridfinity 0.5.7 (MIT, Copyright (C)
2023 Michael Gale), so parts made here fit the ones this repository made with that library.

Bins and baseplates are centered on the origin in X and Y and rest on Z=0.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import NamedTuple

from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Edge,
    GeomType,
    GridLocations,
    Part,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    ShapeList,
    chamfer,
    extrude,
    fillet,
)

GRID_MM = 42.0
HEIGHT_UNIT_MM = 7.0

BIN_CLEARANCE_MM = 0.5
BIN_CORNER_RADIUS_MM = 3.75
BIN_FLOOR_Z = 7.0
LIP_ABOVE_UNITS_MM = 3.8

FOOT_CORNER_RADIUS_MM = 4.0
FOOT_HEIGHT_MM = 5.0
# Each step is (height, inset); the inset is how far every side moves inward over that height.
FOOT_STEPS_DOWN = ((2.4, 2.4), (1.8, 0.0), (0.8, 0.8))

# The lip opening, measured down from the top of the bin. Its narrowest part overhangs the wall.
LIP_THROAT_INSET_MM = 2.6
LIP_THROAT_HEIGHT_MM = 1.2
LIP_HEIGHT_MM = 6.6
LIP_STEPS_UP = ((0.7, -0.7), (1.8, 0.0), (1.3, -1.3))

INTERIOR_FILLET_MM = 1.1
SCOOP_RADIUS_MM = 14.0
MINIMUM_WALL_MM = 0.5
MAXIMUM_WALL_MM = 2.5

DECK_OVERLAP_MM = 0.1
FLAT_DECK_CORNER_RADIUS_MM = 4.0
FLAT_DECK_CHAMFER_MM = 0.8

BASEPLATE_HEIGHT_MM = 4.75
BASEPLATE_POCKET_MM = 42.2
BASEPLATE_STEPS_DOWN = ((2.25, 2.25), (1.8, 0.0), (0.7, 0.7))

_ON_FLOOR = (Align.CENTER, Align.CENTER, Align.MIN)
_TOLERANCE_MM = 1e-4


Range = tuple[float, float]


class Divider(NamedTuple):
    """A divider centerline and its span along the other axis, in grid units.

    Units are measured from the inside face of the left or front wall. A span that starts at zero or
    ends at the bin's unit count reaches into that wall.
    """

    position: float
    start: float
    end: float


def gridfinity_bin(
    columns: int,
    rows: int,
    height_units: int,
    *,
    wall: float = 1.0,
    lip: bool = True,
    solid: bool = False,
    scoops: bool = False,
    vertical_dividers: Iterable[Divider] = (),
    horizontal_dividers: Iterable[Divider] = (),
    divider_thickness: float = 1.2,
    round_interior: bool = True,
) -> Part:
    """Build a bin.

    Vertical dividers run front to back and horizontal dividers run left to right. ``scoops`` adds a
    curved ramp along the front wall. ``solid`` fills the bin up to the bottom of the stacking
    recess. ``round_interior`` fillets the floor, the corners, and the dividers.
    """
    _require_grid(columns, rows)
    if height_units < 1:
        raise ValueError("height_units must be at least 1.")
    if not MINIMUM_WALL_MM <= wall <= MAXIMUM_WALL_MM:
        raise ValueError(f"wall must be between {MINIMUM_WALL_MM} and {MAXIMUM_WALL_MM} mm.")
    if divider_thickness <= 0:
        raise ValueError("divider_thickness must be greater than zero.")
    if scoops and not solid and height_units < 2:
        raise ValueError("scoops need a height of at least 2 units.")

    outer = (columns * GRID_MM - BIN_CLEARANCE_MM, rows * GRID_MM - BIN_CLEARANCE_MM)
    fill_z = height_units * HEIGHT_UNIT_MM
    top_z = fill_z + LIP_ABOVE_UNITS_MM

    body = _feet(columns, rows, outer) + _prism(
        outer, BIN_CORNER_RADIUS_MM, FOOT_HEIGHT_MM, top_z - FOOT_HEIGHT_MM
    )
    cavity = _cavity(outer, wall, top_z, lip=lip)
    if solid:
        return body - (cavity & block(outer, fill_z, top_z - fill_z))

    inner = (outer[0] - 2 * wall, outer[1] - 2 * wall)
    walls = [
        *_divider_walls(
            vertical_dividers, (columns, rows), inner, outer, divider_thickness, fill_z
        ),
        *(
            _swap_xy(wall_box)
            for wall_box in _divider_walls(
                horizontal_dividers,
                (rows, columns),
                (inner[1], inner[0]),
                (outer[1], outer[0]),
                divider_thickness,
                fill_z,
            )
        ),
    ]
    obstacles = [_wall_block(wall_box, fill_z) for wall_box in walls]
    if scoops:
        obstacles += _scoop(inner, wall, top_z, fill_z, lip=lip)
    if obstacles:
        cavity = cavity - obstacles
    if round_interior:
        cavity = _round_cavity(cavity, wall, fill_z, lip=lip, scoops=scoops, dividers=bool(walls))
    return body - cavity


def gridfinity_deck(columns: int, rows: int, height_units: int, *, wall: float = 1.0) -> Part:
    """Build a lipped bin filled level with the bottom of its lip, ready to cut pockets into."""
    return gridfinity_bin(columns, rows, height_units, wall=wall) + bin_fill(
        columns, rows, height_units * HEIGHT_UNIT_MM, wall=wall
    )


def bin_fill(columns: int, rows: int, top_z: float, *, wall: float) -> Part:
    """Fill a bin's interior from just below its floor to ``top_z``, following its corners."""
    bottom_z = BIN_FLOOR_Z - DECK_OVERLAP_MM
    return _prism(
        bin_interior_size(columns, rows, wall),
        BIN_CORNER_RADIUS_MM - wall,
        bottom_z,
        top_z - bottom_z,
    )


def gridfinity_flat_deck(columns: int, rows: int, height_units: int, *, wall: float = 1.0) -> Part:
    """Build a solid module with a flat, chamfered top and no stacking lip."""
    outer = (columns * GRID_MM - BIN_CLEARANCE_MM, rows * GRID_MM - BIN_CLEARANCE_MM)
    top_z = height_units * HEIGHT_UNIT_MM
    deck_bottom_z = BIN_FLOOR_Z - DECK_OVERLAP_MM
    deck = _prism(outer, FLAT_DECK_CORNER_RADIUS_MM, deck_bottom_z, top_z - deck_bottom_z)
    deck = chamfer(deck.faces().sort_by(Axis.Z)[-1].edges(), FLAT_DECK_CHAMFER_MM)
    base = gridfinity_bin(columns, rows, height_units, wall=wall, lip=False, solid=True)
    return (base & block(outer, 0.0, BIN_FLOOR_Z + DECK_OVERLAP_MM)) + deck


def bin_interior_size(columns: int, rows: int, wall: float) -> tuple[float, float]:
    """Return the width and depth between the inside faces of a bin's walls."""
    return (
        columns * GRID_MM - BIN_CLEARANCE_MM - 2 * wall,
        rows * GRID_MM - BIN_CLEARANCE_MM - 2 * wall,
    )


def gridfinity_baseplate(columns: int, rows: int) -> Part:
    """Build a plain baseplate with open cells."""
    _require_grid(columns, rows)
    size = (columns * GRID_MM, rows * GRID_MM)
    pocket = _stepped_prism(
        (BASEPLATE_POCKET_MM, BASEPLATE_POCKET_MM),
        FOOT_CORNER_RADIUS_MM,
        BASEPLATE_HEIGHT_MM,
        BASEPLATE_STEPS_DOWN,
        direction=-1,
    )
    plate = _prism(size, FOOT_CORNER_RADIUS_MM, 0.0, BASEPLATE_HEIGHT_MM)
    return plate - [cell * pocket for cell in GridLocations(GRID_MM, GRID_MM, columns, rows)]


def _require_grid(columns: int, rows: int) -> None:
    if columns < 1 or rows < 1:
        raise ValueError("columns and rows must be at least 1.")


def _prism(size: tuple[float, float], radius: float, z: float, height: float) -> Part:
    return extrude(Pos(0, 0, z) * RectangleRounded(*size, radius), amount=height)


def block(size: tuple[float, float], z: float, height: float) -> Part:
    """Build a box centered in X and Y with its bottom at ``z``."""
    return Pos(0, 0, z) * Box(*size, height, align=_ON_FLOOR)


def box_between(x: Range, y: Range, z: Range) -> Part:
    """Build a box from its minimum and maximum on each axis."""
    corner = (Align.MIN, Align.MIN, Align.MIN)
    size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    return Pos(x[0], y[0], z[0]) * Box(*size, align=corner)


def _stepped_prism(
    size: tuple[float, float],
    radius: float,
    z: float,
    steps: Iterable[tuple[float, float]],
    *,
    direction: int = 1,
) -> Part:
    """Stack rounded prisms up or down from ``z``, moving the sides in by each step's inset."""
    width, depth = size
    sections = []
    for height, inset in steps:
        # Always extrude from the larger end, because a taper can only shrink the corner radius.
        end_z = z + direction * height
        if inset >= 0:
            start, sign, grow = z, direction, 0.0
        else:
            start, sign, grow = end_z, -direction, -inset
        outline = Pos(0, 0, start) * RectangleRounded(
            width + 2 * grow, depth + 2 * grow, radius + grow
        )
        sections.append(extrude(outline, amount=sign * height, taper=45 if inset else 0))
        width, depth, radius, z = width - 2 * inset, depth - 2 * inset, radius - inset, end_z
    return sections[0] + sections[1:]


def _feet(columns: int, rows: int, outer: tuple[float, float]) -> Part:
    foot = _stepped_prism(
        (GRID_MM, GRID_MM),
        FOOT_CORNER_RADIUS_MM,
        FOOT_HEIGHT_MM,
        FOOT_STEPS_DOWN,
        direction=-1,
    )
    feet = Part() + [cell * foot for cell in GridLocations(GRID_MM, GRID_MM, columns, rows)]
    return feet & _prism(outer, BIN_CORNER_RADIUS_MM, 0.0, FOOT_HEIGHT_MM)


def _cavity(outer: tuple[float, float], wall: float, top_z: float, *, lip: bool) -> Part:
    """The open space inside an undivided bin, including the stacking recess."""
    inner = (outer[0] - 2 * wall, outer[1] - 2 * wall)
    radius = BIN_CORNER_RADIUS_MM - wall
    overhang = LIP_THROAT_INSET_MM - wall
    straight = top_z - LIP_HEIGHT_MM - BIN_FLOOR_Z + (wall - 1.0)
    # One-unit bins are too short for a lip.
    if not lip or top_z - LIP_HEIGHT_MM < BIN_FLOOR_Z:
        return _prism(inner, radius, BIN_FLOOR_Z, top_z - BIN_FLOOR_Z)
    steps = (
        (straight, 0.0),
        (overhang, overhang),
        (LIP_THROAT_HEIGHT_MM, 0.0),
        *LIP_STEPS_UP,
    )
    return _stepped_prism(inner, radius, BIN_FLOOR_Z, steps)


class _WallBox(NamedTuple):
    x: float
    y: float
    width: float
    depth: float


def _divider_walls(
    dividers: Iterable[Divider],
    units: tuple[int, int],
    inner: tuple[float, float],
    outer: tuple[float, float],
    thickness: float,
    fill_z: float,
) -> list[_WallBox]:
    """Plan views of front-to-back dividers; callers swap the axes for the other direction."""
    walls = []
    for divider in dividers:
        start = -outer[1] / 2 if divider.start == 0 else divider.start * GRID_MM - inner[1] / 2
        end = outer[1] / 2 if divider.end == units[1] else divider.end * GRID_MM - inner[1] / 2
        x = divider.position * GRID_MM - inner[0] / 2
        walls.append(_WallBox(x, (start + end) / 2, thickness, end - start))
    return walls


def _swap_xy(wall: _WallBox) -> _WallBox:
    return _WallBox(wall.y, wall.x, wall.depth, wall.width)


def _wall_block(wall: _WallBox, fill_z: float) -> Part:
    return Pos(wall.x, wall.y, 0) * block(
        (wall.width, wall.depth), BIN_FLOOR_Z, fill_z - BIN_FLOOR_Z
    )


def _scoop(
    inner: tuple[float, float], wall: float, top_z: float, fill_z: float, *, lip: bool
) -> list[Part]:
    """A ramp along the front wall, plus a strip that brings that wall flush with the lip."""
    overhang = LIP_THROAT_INSET_MM - wall if lip else 0.0
    front_y = -inner[1] / 2 + overhang
    radius = min(SCOOP_RADIUS_MM, top_z - LIP_HEIGHT_MM - BIN_FLOOR_Z - 0.1)
    corner = (Align.MIN, Align.MIN)
    profile = Rectangle(radius, radius, align=corner) - Pos(radius, radius) * Circle(radius)
    ramp = extrude(
        Plane.YZ.offset(-inner[0] / 2) * Pos(front_y, BIN_FLOOR_Z) * profile, amount=inner[0]
    )
    if not lip:
        return [ramp]
    strip = Pos(0, -inner[1] / 2, 0) * block(
        (inner[0], 2 * overhang), BIN_FLOOR_Z, fill_z - BIN_FLOOR_Z
    )
    return [ramp, strip]


def _round_cavity(
    cavity: Part, wall: float, fill_z: float, *, lip: bool, scoops: bool, dividers: bool
) -> Part:
    # Upright corners run into the underside of the lip, so their radius has to fit beneath it.
    overhang = LIP_THROAT_INSET_MM - wall
    under_lip_radius = min(INTERIOR_FILLET_MM, overhang - 0.05)
    edges = ShapeList(
        edge
        for edge in cavity.edges()
        if _touches(edge, BIN_FLOOR_Z, 0.5) or (_is_vertical(edge) and edge.length > 5)
    )
    if lip and dividers and not scoops and overhang < INTERIOR_FILLET_MM + 0.01:
        # Round the floor first, so it keeps the full radius under thick walls.
        floor_edges = ShapeList(edge for edge in edges if not _is_vertical(edge))
        cavity = fillet(floor_edges, INTERIOR_FILLET_MM)
        corners_z = BIN_FLOOR_Z + INTERIOR_FILLET_MM
        upright_edges = ShapeList(
            edge
            for edge in cavity.edges()
            if _is_vertical(edge) and _touches(edge, corners_z, _TOLERANCE_MM)
        )
        cavity = fillet(upright_edges, under_lip_radius)
    else:
        cavity = fillet(edges, under_lip_radius if scoops else INTERIOR_FILLET_MM)
    if not dividers:
        return cavity
    # Soften where each divider's top corner meets the narrow part of the lip.
    corners = ShapeList(
        edge
        for edge in cavity.edges()
        if _is_vertical(edge)
        and abs(edge.length - LIP_THROAT_HEIGHT_MM) < 0.05
        and _touches(edge, fill_z, _TOLERANCE_MM)
    )
    return fillet(corners, LIP_THROAT_HEIGHT_MM - 1e-5) if corners else cavity


def _is_vertical(edge: Edge) -> bool:
    if edge.geom_type != GeomType.LINE:
        return False
    start, end = edge.vertices()
    return abs(start.X - end.X) < _TOLERANCE_MM and abs(start.Y - end.Y) < _TOLERANCE_MM


def _touches(edge: Edge, z: float, tolerance: float) -> bool:
    return any(abs(vertex.Z - z) <= tolerance for vertex in edge.vertices())
