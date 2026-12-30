"""Parametric Gridfinity tray with a solid-backed slope and front cradle wall."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from build123d import Part

NAME = "gridfinity_sloped_tray"
CAD_LIBRARY = "build123d"
DESCRIPTION = (
    "Parametrically wide, 3U-deep Gridfinity tray with a solid-backed sloped surface and a "
    "bottom cradle wall."
)
PARAMETERS = {
    "unit_width": 5,
    "unit_depth": 3,
    "unit_height": 0,
    "surface_depth_mm": 114.0,
    "angle_degrees": 15.0,
    "item_length_mm": 112.0,
    "item_width_mm": 51.0,
    "item_height_mm": 51.0,
    "fit_clearance_mm": 1.0,
    "support_front_z_mm": 8.0,
    "max_drawer_height_mm": 91.0,
    "wall_thickness_mm": 1.0,
}
PRINT_NOTES = (
    "Defaults create a 5x3 Gridfinity module for one row of nominal 51x51x112 mm square "
    "spice jars. The tray rises 15 degrees; its slope is solid down to the base, with no "
    "underside ribs or overhangs. The closed side and back walls terminate exactly on the "
    "slope plane at the Gridfinity perimeter. At the low end, one full-width retaining body "
    "combines a perpendicular jar-contact face with a flat top at the standard 4U exterior "
    "height of 31.8 mm. The conservative item envelope reaches about 88.7 mm from the holder "
    "underside. Print in the modeled orientation without supports."
)

BASE_CONNECT_Z_MM = 4.0
GRIDFINITY_BASE_TOP_Z_MM = 5.0
PANEL_THICKNESS_MM = 2.4
FRONT_WALL_TOP_Z_MM = 31.8
OUTER_CORNER_RADIUS_MM = 4.0
PERIMETER_WALL_THICKNESS_MM = 1.6
BOOLEAN_OVERLAP_MM = 0.3


def _sloped_item_envelopes_mm(
    *,
    item_length_mm: float,
    item_height_mm: float,
    angle_degrees: float,
    fit_clearance_mm: float,
) -> tuple[float, float]:
    """Return vertical and front-to-back bounds for an item lying on the tray."""
    angle_radians = math.radians(angle_degrees)
    clear_length = item_length_mm + 2.0 * fit_clearance_mm
    clear_height = item_height_mm + 2.0 * fit_clearance_mm
    vertical = clear_length * math.sin(angle_radians) + clear_height * math.cos(angle_radians)
    front_to_back = clear_length * math.cos(angle_radians) + clear_height * math.sin(angle_radians)
    return vertical, front_to_back


def _clearance_y_bounds_mm(
    *,
    surface_depth_mm: float,
    item_length_mm: float,
    item_height_mm: float,
    fit_clearance_mm: float,
    angle_degrees: float,
    tray_offset_y_mm: float = 0.0,
) -> tuple[float, float]:
    """Return the front and rear clearance coordinates for an item resting on the tray."""
    angle_radians = math.radians(angle_degrees)
    clear_height_mm = item_height_mm + 2.0 * fit_clearance_mm
    item_front_y_mm = -surface_depth_mm / 2.0 + BOOLEAN_OVERLAP_MM - fit_clearance_mm
    item_rear_y_mm = (
        -surface_depth_mm / 2.0 + BOOLEAN_OVERLAP_MM + item_length_mm + fit_clearance_mm
    )
    front_y_mm = (
        item_front_y_mm * math.cos(angle_radians)
        - clear_height_mm * math.sin(angle_radians)
        + tray_offset_y_mm
    )
    rear_y_mm = item_rear_y_mm * math.cos(angle_radians) + tray_offset_y_mm
    return front_y_mm, rear_y_mm


def _build_solid_slope_support(
    *,
    width_mm: float,
    front_y_mm: float,
    rear_y_mm: float,
    tray_offset_y_mm: float,
    translation_z_mm: float,
    angle_degrees: float,
):
    """Build a full-width solid wedge from the base to the sloped panel underside."""
    angle_radians = math.radians(angle_degrees)
    panel_vertical_thickness = PANEL_THICKNESS_MM / math.cos(angle_radians)

    def underside_z(y_mm: float) -> float:
        return (
            (y_mm - tray_offset_y_mm) * math.tan(angle_radians)
            + translation_z_mm
            - panel_vertical_thickness
        )

    front_top_z = underside_z(front_y_mm) + BOOLEAN_OVERLAP_MM
    rear_top_z = underside_z(rear_y_mm) + BOOLEAN_OVERLAP_MM
    if front_top_z <= BASE_CONNECT_Z_MM or rear_top_z <= BASE_CONNECT_Z_MM:
        raise ValueError("The sloped panel is too low to connect its solid support to the base.")

    return _extrude_across_width(
        (
            (front_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, rear_top_z),
            (front_y_mm, front_top_z),
        ),
        width_mm,
    )


def _build_side_wall(
    *,
    x_mm: float,
    front_y_mm: float,
    rear_y_mm: float,
    tray_offset_y_mm: float,
    translation_z_mm: float,
    angle_degrees: float,
) -> Part:
    """Build one closed side wall whose outer face follows the Gridfinity perimeter."""
    from build123d import Pos

    angle_radians = math.radians(angle_degrees)

    def wall_top_z(y_mm: float) -> float:
        return (y_mm - tray_offset_y_mm) * math.tan(angle_radians) + translation_z_mm

    wall = _extrude_across_width(
        (
            (front_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, wall_top_z(rear_y_mm)),
            (front_y_mm, wall_top_z(front_y_mm)),
        ),
        PERIMETER_WALL_THICKNESS_MM,
    )
    return Pos(x_mm, 0.0, 0.0) * wall


def _build_back_wall(
    *,
    width_mm: float,
    rear_y_mm: float,
    tray_offset_y_mm: float,
    translation_z_mm: float,
    angle_degrees: float,
) -> Part:
    """Build a full-width closed rear wall whose top follows the tray slope."""
    angle_radians = math.radians(angle_degrees)
    front_y_mm = rear_y_mm - PERIMETER_WALL_THICKNESS_MM

    def wall_top_z(y_mm: float) -> float:
        return (y_mm - tray_offset_y_mm) * math.tan(angle_radians) + translation_z_mm

    return _extrude_across_width(
        (
            (front_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, BASE_CONNECT_Z_MM),
            (rear_y_mm, wall_top_z(rear_y_mm)),
            (front_y_mm, wall_top_z(front_y_mm)),
        ),
        width_mm,
    )


def _build_rounded_footprint_mask(
    *,
    width_mm: float,
    depth_mm: float,
    bottom_z_mm: float,
    height_mm: float,
    corner_radius_mm: float = OUTER_CORNER_RADIUS_MM,
) -> Part:
    """Build a Gridfinity-sized clipping prism with typical rounded exterior corners."""
    from build123d import Pos, RectangleRounded, extrude

    footprint = RectangleRounded(width_mm, depth_mm, corner_radius_mm)
    return extrude(Pos(0.0, 0.0, bottom_z_mm) * footprint, amount=height_mm)


def _extrude_across_width(profile_yz: tuple[tuple[float, float], ...], width_mm: float) -> Part:
    """Extrude a front-to-back profile, centered on X=0."""
    from build123d import Plane, Polygon, extrude

    return extrude(Plane.YZ * Polygon(*profile_yz, align=None), amount=width_mm / 2.0, both=True)


def _build_base(*, unit_width: int, unit_depth: int, wall_thickness_mm: float) -> Part:
    """Build bare Gridfinity feet joined by a slab that ends level with their tops."""
    from print_models.gridfinity import (
        BIN_CORNER_RADIUS_MM,
        LIP_ABOVE_UNITS_MM,
        block,
        gridfinity_bin,
    )

    module = gridfinity_bin(
        unit_width, unit_depth, 1, wall=wall_thickness_mm, lip=False, solid=True
    )
    size = module.bounding_box().size
    feet = module & block((size.X, size.Y), 0.0, GRIDFINITY_BASE_TOP_Z_MM)
    slab = {"width_mm": size.X, "depth_mm": size.Y}
    return feet + [
        _build_rounded_footprint_mask(
            **slab,
            bottom_z_mm=LIP_ABOVE_UNITS_MM,
            height_mm=GRIDFINITY_BASE_TOP_Z_MM - LIP_ABOVE_UNITS_MM,
            corner_radius_mm=BIN_CORNER_RADIUS_MM,
        ),
        _build_rounded_footprint_mask(
            **slab,
            bottom_z_mm=BASE_CONNECT_Z_MM - BOOLEAN_OVERLAP_MM,
            height_mm=GRIDFINITY_BASE_TOP_Z_MM - BASE_CONNECT_Z_MM + BOOLEAN_OVERLAP_MM,
        ),
    ]


def _build_front_stop(
    *,
    width_mm: float,
    footprint_depth_mm: float,
    front_y_mm: float,
    contact_bottom_y_mm: float,
    contact_bottom_z_mm: float,
    contact_top_y_mm: float,
    contact_top_z_mm: float,
):
    """Build one solid front stop with an angled contact face and a flat top."""
    stop = _extrude_across_width(
        (
            (front_y_mm, BASE_CONNECT_Z_MM),
            (contact_bottom_y_mm, BASE_CONNECT_Z_MM),
            (contact_bottom_y_mm, contact_bottom_z_mm),
            (contact_top_y_mm, contact_top_z_mm),
            (front_y_mm, contact_top_z_mm),
        ),
        width_mm,
    )
    rounded_footprint = _build_rounded_footprint_mask(
        width_mm=width_mm,
        depth_mm=footprint_depth_mm,
        bottom_z_mm=BASE_CONNECT_Z_MM - BOOLEAN_OVERLAP_MM,
        height_mm=(contact_top_z_mm - BASE_CONNECT_Z_MM + 2.0 * BOOLEAN_OVERLAP_MM),
    )
    return stop & rounded_footprint


def build(
    unit_width: int = 5,
    unit_depth: int = 3,
    unit_height: int = 0,
    surface_depth_mm: float = 114.0,
    angle_degrees: float = 15.0,
    item_length_mm: float = 112.0,
    item_width_mm: float = 51.0,
    item_height_mm: float = 51.0,
    fit_clearance_mm: float = 1.0,
    support_front_z_mm: float = 8.0,
    max_drawer_height_mm: float = 91.0,
    wall_thickness_mm: float = 1.0,
):
    """Build a continuous sloped tray whose slope is solid down to the base."""
    from build123d import Align, Axis, Box, Pos

    _validate_parameters(
        unit_width=unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        surface_depth_mm=surface_depth_mm,
        angle_degrees=angle_degrees,
        item_length_mm=item_length_mm,
        item_width_mm=item_width_mm,
        item_height_mm=item_height_mm,
        fit_clearance_mm=fit_clearance_mm,
        support_front_z_mm=support_front_z_mm,
        max_drawer_height_mm=max_drawer_height_mm,
        wall_thickness_mm=wall_thickness_mm,
    )

    clearance_vertical_mm, clearance_depth_mm = _sloped_item_envelopes_mm(
        item_length_mm=item_length_mm,
        item_height_mm=item_height_mm,
        angle_degrees=angle_degrees,
        fit_clearance_mm=fit_clearance_mm,
    )
    clearance_top_z_mm = support_front_z_mm + clearance_vertical_mm
    if clearance_top_z_mm > max_drawer_height_mm:
        raise ValueError(
            f"The inclined item clearance envelope reaches {clearance_top_z_mm:.2f} mm, "
            f"above max_drawer_height_mm={max_drawer_height_mm:g}."
        )

    base = _build_base(
        unit_width=unit_width, unit_depth=unit_depth, wall_thickness_mm=wall_thickness_mm
    )
    base_bounds = base.bounding_box()
    tray_width_mm = base_bounds.size.X - 2.0 * PERIMETER_WALL_THICKNESS_MM
    if item_width_mm + 2.0 * fit_clearance_mm > tray_width_mm:
        raise ValueError("The item width does not fit the selected Gridfinity tray width.")
    if clearance_depth_mm > base_bounds.size.Y:
        raise ValueError("The inclined item does not fit the fixed 3U tray depth.")
    if item_length_mm + 2.0 * fit_clearance_mm > surface_depth_mm:
        raise ValueError("surface_depth_mm is too short for the item length and fit clearance.")

    angle_radians = math.radians(angle_degrees)
    clearance_y_min, clearance_y_max = _clearance_y_bounds_mm(
        surface_depth_mm=surface_depth_mm,
        item_length_mm=item_length_mm,
        item_height_mm=item_height_mm,
        fit_clearance_mm=fit_clearance_mm,
        angle_degrees=angle_degrees,
    )
    usable_rear_y_mm = base_bounds.max.Y - PERIMETER_WALL_THICKNESS_MM
    target_clearance_center_y_mm = (base_bounds.min.Y + usable_rear_y_mm) / 2.0
    tray_offset_y_mm = target_clearance_center_y_mm - (clearance_y_min + clearance_y_max) / 2.0
    clearance_y_min += tray_offset_y_mm
    clearance_y_max += tray_offset_y_mm
    if clearance_y_min < base_bounds.min.Y or clearance_y_max > usable_rear_y_mm:
        raise ValueError("The inclined item clearance envelope does not fit inside the tray walls.")

    panel = Box(
        tray_width_mm,
        surface_depth_mm,
        PANEL_THICKNESS_MM,
        align=(Align.CENTER, Align.CENTER, Align.MAX),
    )
    translation_z_mm = support_front_z_mm + surface_depth_mm * math.sin(angle_radians) / 2.0
    positioned_panel = Pos(0.0, tray_offset_y_mm, translation_z_mm) * panel.rotate(
        Axis.X, angle_degrees
    )
    tray_bounds = positioned_panel.bounding_box()
    if (
        tray_bounds.min.X < base_bounds.min.X
        or tray_bounds.max.X > base_bounds.max.X
        or tray_bounds.min.Y < base_bounds.min.Y
        or tray_bounds.max.Y > base_bounds.max.Y
    ):
        raise ValueError("The tray surface extends outside the Gridfinity footprint.")

    contact_local_y_mm = -surface_depth_mm / 2.0 + BOOLEAN_OVERLAP_MM
    contact_bottom_y_mm = contact_local_y_mm * math.cos(angle_radians) + tray_offset_y_mm
    contact_bottom_z_mm = contact_local_y_mm * math.sin(angle_radians) + translation_z_mm
    contact_top_z_mm = FRONT_WALL_TOP_Z_MM
    contact_top_y_mm = contact_bottom_y_mm - (contact_top_z_mm - contact_bottom_z_mm) * math.tan(
        angle_radians
    )

    front_support_y_mm = (
        -surface_depth_mm * math.cos(angle_radians) / 2.0
        + PANEL_THICKNESS_MM * math.sin(angle_radians)
        + tray_offset_y_mm
    )
    rear_support_y_mm = (
        surface_depth_mm * math.cos(angle_radians) / 2.0
        + PANEL_THICKNESS_MM * math.sin(angle_radians)
        + tray_offset_y_mm
    )

    result = base + positioned_panel
    result += _build_solid_slope_support(
        width_mm=tray_width_mm,
        front_y_mm=front_support_y_mm,
        rear_y_mm=rear_support_y_mm,
        tray_offset_y_mm=tray_offset_y_mm,
        translation_z_mm=translation_z_mm,
        angle_degrees=angle_degrees,
    )

    for x_mm in (
        base_bounds.min.X + PERIMETER_WALL_THICKNESS_MM / 2.0,
        base_bounds.max.X - PERIMETER_WALL_THICKNESS_MM / 2.0,
    ):
        result += _build_side_wall(
            x_mm=x_mm,
            front_y_mm=base_bounds.min.Y,
            rear_y_mm=base_bounds.max.Y,
            tray_offset_y_mm=tray_offset_y_mm,
            translation_z_mm=translation_z_mm,
            angle_degrees=angle_degrees,
        )
    result += _build_back_wall(
        width_mm=base_bounds.size.X,
        rear_y_mm=base_bounds.max.Y,
        tray_offset_y_mm=tray_offset_y_mm,
        translation_z_mm=translation_z_mm,
        angle_degrees=angle_degrees,
    )
    result += _build_front_stop(
        width_mm=base_bounds.size.X,
        footprint_depth_mm=base_bounds.size.Y,
        front_y_mm=base_bounds.min.Y,
        contact_bottom_y_mm=contact_bottom_y_mm,
        contact_bottom_z_mm=contact_bottom_z_mm,
        contact_top_y_mm=contact_top_y_mm,
        contact_top_z_mm=contact_top_z_mm,
    )
    rounded_envelope = _build_rounded_footprint_mask(
        width_mm=base_bounds.size.X,
        depth_mm=base_bounds.size.Y,
        bottom_z_mm=-BOOLEAN_OVERLAP_MM,
        height_mm=max_drawer_height_mm + 2.0 * BOOLEAN_OVERLAP_MM,
    )
    result = base + (result & rounded_envelope)
    if result.bounding_box().max.Z > max_drawer_height_mm:
        raise ValueError("The tray itself exceeds max_drawer_height_mm.")
    return result


def _validate_parameters(
    *,
    unit_width: int,
    unit_depth: int,
    unit_height: int,
    surface_depth_mm: float,
    angle_degrees: float,
    item_length_mm: float,
    item_width_mm: float,
    item_height_mm: float,
    fit_clearance_mm: float,
    support_front_z_mm: float,
    max_drawer_height_mm: float,
    wall_thickness_mm: float,
) -> None:
    if unit_width <= 0:
        raise ValueError("unit_width must be a positive integer.")
    if (unit_depth, unit_height) != (3, 0):
        raise ValueError("This tray is constrained to a 3U depth and a base-only Gridfinity foot.")
    for name, value in (
        ("surface_depth_mm", surface_depth_mm),
        ("item_length_mm", item_length_mm),
        ("item_width_mm", item_width_mm),
        ("item_height_mm", item_height_mm),
        ("support_front_z_mm", support_front_z_mm),
        ("max_drawer_height_mm", max_drawer_height_mm),
        ("wall_thickness_mm", wall_thickness_mm),
    ):
        if value <= 0.0:
            raise ValueError(f"{name} must be positive.")
    if angle_degrees <= 0.0 or angle_degrees >= 30.0:
        raise ValueError("angle_degrees must be greater than 0 and less than 30.")
    if fit_clearance_mm < 0.0:
        raise ValueError("fit_clearance_mm cannot be negative.")
    if support_front_z_mm <= BASE_CONNECT_Z_MM + PANEL_THICKNESS_MM:
        raise ValueError("support_front_z_mm is too low to connect the tray to the base.")
