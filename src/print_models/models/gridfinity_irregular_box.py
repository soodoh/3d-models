"""Split Gridfinity box with a centered arm and one continuous interior."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

from print_models.models.gridfinity_box import (
    GRID_UNIT_MM,
    GRIDFINITY_BODY_FOOTPRINT_REDUCTION_MM,
)

if TYPE_CHECKING:
    from build123d import Part

NAME = "gridfinity_irregular_box"
CAD_LIBRARY = "build123d"
DESCRIPTION = (
    "Irregular 3x3 Gridfinity box with a centered four-cell arm, one continuous cavity, "
    "and a separately printable open-ended 1x2 section."
)
PARAMETERS = {
    "unit_height": 6,
    "wall_thickness_mm": 1.0,
}
PRINT_NOTES = (
    "The fixed top-view footprint is three cells wide for its first three columns and one "
    "centered cell wide for its final four columns. The last 1x2 section of the arm is "
    "exported separately with an open joining face, leaving a flat Gridfinity-boundary seam "
    "for gluing. Print both parts upright and glue the open seam faces together after checking "
    "alignment."
)

MAIN_WIDTH_U = 3
MAIN_DEPTH_U = 3
ARM_LENGTH_U = 4
ARM_DEPTH_U = 1
TOTAL_WIDTH_U = MAIN_WIDTH_U + ARM_LENGTH_U
SECOND_PART_WIDTH_U = 2
BOOLEAN_PADDING_MM = 2.0
VOID_ENVELOPE_INSET_MM = 0.01
MAIN_CENTER_X_MM = -ARM_LENGTH_U * GRID_UNIT_MM / 2.0
PART_SPLIT_X_MM = (TOTAL_WIDTH_U / 2.0 - SECOND_PART_WIDTH_U) * GRID_UNIT_MM


def build(
    unit_height: int = 6,
    wall_thickness_mm: float = 1.0,
) -> Mapping[str, Part]:
    """Build the irregular box and split its final 1x2 arm section into a second part."""
    _validate_parameters(
        unit_height=unit_height,
        wall_thickness_mm=wall_thickness_mm,
    )

    whole_box = _build_whole_box(
        unit_height=unit_height,
        wall_thickness_mm=wall_thickness_mm,
    )
    primary, second_part = _split_second_part(whole_box)
    base_name = f"3x3_plus_1x4x{unit_height}u"
    return {
        f"{base_name}_primary": primary,
        f"{base_name}_second_1x2_open": second_part,
    }


def _build_whole_box(*, unit_height: int, wall_thickness_mm: float) -> Part:
    """Merge overlapping boxes while retaining each one's exact walls and stacking lip."""
    from build123d import Pos

    from print_models.gridfinity import gridfinity_bin

    main_box = Pos(MAIN_CENTER_X_MM, 0.0, 0.0) * gridfinity_bin(
        MAIN_WIDTH_U, MAIN_DEPTH_U, unit_height, wall=wall_thickness_mm
    )
    center_row = gridfinity_bin(TOTAL_WIDTH_U, ARM_DEPTH_U, unit_height, wall=wall_thickness_mm)
    row_void = _clip_void_to_connection(
        _void_above_floor(center_row),
        connection_x=main_box.bounding_box().max.X,
    )
    return main_box + center_row - (_void_above_floor(main_box) + row_void)


def _void_above_floor(part: Part) -> Part:
    """Return a part's exact open volume without touching its exterior perimeter."""
    from print_models.gridfinity import BIN_FLOOR_Z, box_between

    bounds = part.bounding_box()
    envelope = box_between(
        (bounds.min.X + VOID_ENVELOPE_INSET_MM, bounds.max.X - VOID_ENVELOPE_INSET_MM),
        (bounds.min.Y + VOID_ENVELOPE_INSET_MM, bounds.max.Y - VOID_ENVELOPE_INSET_MM),
        (BIN_FLOOR_Z, bounds.max.Z + BOOLEAN_PADDING_MM),
    )
    return envelope - part


def _clip_void_to_connection(void: Part, *, connection_x: float) -> Part:
    """Limit the row void to the internal join so its rounded end cannot cut the far wall."""
    from print_models.gridfinity import box_between

    bounds = void.bounding_box()
    return void & box_between(
        (connection_x - GRID_UNIT_MM / 2.0, connection_x + GRID_UNIT_MM / 2.0),
        (bounds.min.Y, bounds.max.Y),
        (bounds.min.Z, bounds.max.Z),
    )


def _inner_span(unit_count: int, wall_thickness_mm: float) -> float:
    return (
        unit_count * GRID_UNIT_MM - GRIDFINITY_BODY_FOOTPRINT_REDUCTION_MM - 2.0 * wall_thickness_mm
    )


def _split_second_part(whole_box: Part) -> tuple[Part, Part]:
    """Clip at the exact Gridfinity boundary before the final two arm cells."""
    from print_models.gridfinity import box_between

    bounds = whole_box.bounding_box()
    y_range = (bounds.min.Y - BOOLEAN_PADDING_MM, bounds.max.Y + BOOLEAN_PADDING_MM)
    z_range = (bounds.min.Z - BOOLEAN_PADDING_MM, bounds.max.Z + BOOLEAN_PADDING_MM)
    return (
        whole_box
        & box_between((bounds.min.X - BOOLEAN_PADDING_MM, PART_SPLIT_X_MM), y_range, z_range),
        whole_box
        & box_between((PART_SPLIT_X_MM, bounds.max.X + BOOLEAN_PADDING_MM), y_range, z_range),
    )


def _validate_parameters(*, unit_height: int, wall_thickness_mm: float) -> None:
    if isinstance(unit_height, bool) or not isinstance(unit_height, int) or unit_height < 1:
        raise ValueError("unit_height must be a positive integer.")
    if wall_thickness_mm <= 0:
        raise ValueError("wall_thickness_mm must be greater than zero.")
    if _inner_span(1, wall_thickness_mm) <= 0:
        raise ValueError("wall_thickness_mm leaves no interior space in the one-cell arm.")
