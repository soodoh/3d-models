"""Shared build123d geometry for deck boxes with a lid that slides out to the right."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING

from print_models.dovetail import trapezoidal_panel
from print_models.dxf import extrude_dxf

if TYPE_CHECKING:
    from build123d import Part

LID_SIDE_INSET_MM = 2.154108
TRACK_REACH_MM = 2.294306
MAXIMUM_OUTER_FILLET_MM = 1.55

_PART_ALIASES = {
    "all": "all",
    "body": "container",
    "box": "container",
    "base": "container",
    "container": "container",
    "lid": "lid",
}


def build_sliding_deck_box(
    *,
    part: str,
    outer_width: float,
    outer_depth: float,
    body_bottom_z: float,
    body_height: float,
    wall_thickness: float,
    bottom_thickness: float,
    corner_radius: float,
    body_center_x: float,
    body_center_y: float,
    lid_width: float,
    lid_depth: float,
    lid_bottom_z: float,
    lid_base_thickness: float,
    lid_relief_height: float,
    lid_right_gap: float,
    lid_edge_chamfer: float,
    side_groove_depth: float,
    side_groove_height: float,
    logo_path: Path | None,
    logo_overlap: float = 0.0,
) -> dict[str, Part]:
    """Build the container, the lid, or both, in their assembled positions.

    The logo rises to the top of the lid border. ``logo_overlap`` sinks it into the lid.
    """
    from build123d import Pos

    normalized_part = _normalize_part(part)
    results: dict[str, Part] = {}

    if normalized_part in {"all", "container"}:
        body = _build_container(
            outer_width=outer_width,
            outer_depth=outer_depth,
            body_bottom_z=body_bottom_z,
            body_top_z=body_bottom_z + body_height,
            wall_thickness=wall_thickness,
            bottom_thickness=bottom_thickness,
            corner_radius=corner_radius,
            side_groove_depth=side_groove_depth,
            side_groove_height=side_groove_height,
            lid_thickness=lid_base_thickness,
        )
        results["container"] = Pos(body_center_x, body_center_y, 0.0) * body

    if normalized_part in {"all", "lid"}:
        lid = _build_lid(
            width=lid_width,
            depth=lid_depth,
            base_thickness=lid_base_thickness,
            relief_height=lid_relief_height,
            edge_chamfer=lid_edge_chamfer,
            logo_path=logo_path,
            logo_overlap=logo_overlap,
        )
        results["lid"] = Pos(body_center_x - lid_right_gap / 2.0, body_center_y, lid_bottom_z) * lid

    return results


def _normalize_part(part: str) -> str:
    normalized = part.strip().lower()

    try:
        return _PART_ALIASES[normalized]
    except KeyError as error:
        choices = ", ".join(sorted(_PART_ALIASES))
        raise ValueError(f"part must be one of: {choices}") from error


def _build_container(
    *,
    outer_width: float,
    outer_depth: float,
    body_bottom_z: float,
    body_top_z: float,
    wall_thickness: float,
    bottom_thickness: float,
    corner_radius: float,
    side_groove_depth: float,
    side_groove_height: float,
    lid_thickness: float,
) -> Part:
    from build123d import Axis, Box, Pos, SlotOverall, extrude, fillet

    inner_depth = outer_depth - wall_thickness * 2.0
    inner_bottom_z = body_bottom_z + bottom_thickness
    track_z = body_top_z - lid_thickness - 0.2
    right_track_x = outer_width / 2.0 - 2.0

    body = _rounded_prism(
        outer_width, outer_depth, body_top_z - body_bottom_z, corner_radius, body_bottom_z
    )
    body -= _rounded_prism(
        outer_width - wall_thickness * 2.0,
        inner_depth,
        body_top_z - inner_bottom_z + 0.6,
        0.35,
        inner_bottom_z,
    )

    bottom_groove_center_z = 7.75
    top_groove_center_z = body_top_z - (bottom_groove_center_z - body_bottom_z)
    for groove_center_z in (bottom_groove_center_z, top_groove_center_z):
        body -= _outer_groove(
            outer_width=outer_width,
            outer_depth=outer_depth,
            corner_radius=corner_radius,
            center_z=groove_center_z,
            depth=side_groove_depth,
            height=side_groove_height,
        )

    body -= _side_dovetail_tracks(
        track_length=outer_width - wall_thickness,
        track_center_x=wall_thickness / 2.0,
        inner_depth=inner_depth,
        track_z=track_z,
        body_top_z=body_top_z,
    )
    opening_height = body_top_z - track_z + 0.5
    body -= Pos(right_track_x, 0.0, track_z + opening_height / 2.0) * Box(
        6.72, inner_depth + 1.0, opening_height
    )

    strip_depth = TRACK_REACH_MM - 0.5
    strip = Box(outer_width, strip_depth, 0.2)
    strip_y = inner_depth / 2.0 + 0.5 + strip_depth / 2.0
    lug = extrude(Pos(right_track_x, 0.0, track_z) * SlotOverall(10.0, 2.0, 90.0), amount=0.6)
    lug = fillet(lug.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    body += [Pos(0.0, side * strip_y, track_z - 0.1) * strip for side in (-1.0, 1.0)]
    body += lug

    try:
        return fillet(body.edges().filter_by(Axis.Z), min(corner_radius, MAXIMUM_OUTER_FILLET_MM))
    except ValueError:
        return body


def _build_lid(
    *,
    width: float,
    depth: float,
    base_thickness: float,
    relief_height: float,
    edge_chamfer: float,
    logo_path: Path | None,
    logo_overlap: float,
) -> Part:
    from build123d import Axis, Pos, SkipClean, SlotOverall, chamfer, extrude

    lid = trapezoidal_panel(
        length=width,
        bottom_width=depth,
        height=base_thickness,
        side_inset=LID_SIDE_INSET_MM,
        extrusion_axis="x",
    )
    if edge_chamfer > 0:
        lid = chamfer(lid.edges().filter_by(Axis.Y), min(edge_chamfer, base_thickness / 3.0))

    lid -= extrude(Pos(width / 2.0 - 2.0, 0.0, 0.0) * SlotOverall(10.2, 2.0, 90.0), amount=0.8)
    lid += Pos(-1.1, 0.0, base_thickness) * _raised_border(width - 6.0, depth - 6.0, relief_height)
    if logo_path is not None:
        # Cleaning up after adding a detailed logo is very slow and changes nothing.
        with SkipClean():
            lid += [
                Pos(0.0, 0.0, base_thickness - logo_overlap) * region
                for region in extrude_dxf(logo_path, amount=relief_height + logo_overlap)
            ]
    return lid


def _rounded_prism(width: float, depth: float, height: float, radius: float, z: float) -> Part:
    """Build a prism, leaving its corners square if the radius does not fit."""
    from build123d import Pos, Rectangle, RectangleRounded, extrude

    fits = 0 < radius < min(width, depth) / 2.0
    outline = RectangleRounded(width, depth, radius) if fits else Rectangle(width, depth)
    return extrude(Pos(0.0, 0.0, z) * outline, amount=height)


def _raised_border(width: float, depth: float, height: float) -> Part:
    border = 1.05
    return _rounded_prism(width, depth, height, 0.75, 0.0) - _rounded_prism(
        width - border * 2.0, depth - border * 2.0, height + 0.2, 0.45, -0.1
    )


def _outer_groove(
    *,
    outer_width: float,
    outer_depth: float,
    corner_radius: float,
    center_z: float,
    depth: float,
    height: float,
) -> Part:
    clearance = 0.25
    bottom_z = center_z - height / 2.0
    outer = _rounded_prism(
        outer_width + clearance * 2.0,
        outer_depth + clearance * 2.0,
        height,
        corner_radius + clearance,
        bottom_z,
    )
    return outer - _rounded_prism(
        outer_width - depth * 2.0,
        outer_depth - depth * 2.0,
        height + 0.2,
        max(corner_radius - depth, 0.1),
        bottom_z - 0.1,
    )


def _side_dovetail_tracks(
    *,
    track_length: float,
    track_center_x: float,
    inner_depth: float,
    track_z: float,
    body_top_z: float,
) -> list[Part]:
    from build123d import Plane, Polygon, Pos, extrude

    inner_y = inner_depth / 2.0
    profile = [
        *track_edge_points(inner_y, track_z),
        (inner_y + TRACK_REACH_MM, track_z),
        (inner_y, body_top_z + 0.4),
    ]
    return [
        Pos(track_center_x, 0.0, 0.0)
        * extrude(
            Plane.YZ * Polygon(*((side * y, z) for y, z in profile), align=None),
            amount=track_length / 2.0,
            both=True,
        )
        for side in (-1.0, 1.0)
    ]


def track_edge_points(inner_edge: float, track_z: float) -> Iterable[tuple[float, float]]:
    """Return the rounded lower edge of a lid track, from the wall outward."""
    steps = (
        (0.0, 0.0),
        (0.007, 0.077),
        (0.030, 0.171),
        (0.067, 0.250),
        (0.117, 0.322),
        (0.179, 0.383),
        (0.250, 0.433),
        (0.329, 0.470),
        (0.414, 0.493),
        (0.500, 0.500),
    )
    return [(inner_edge + outward, track_z - 0.5 + up) for outward, up in steps]
