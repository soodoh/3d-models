"""Shared build123d helpers for lofts, cones, and sets of cylinders."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from build123d import Part


def loft_polygons(
    sections: Sequence[Sequence[tuple[float, float, float]]], *, ruled: bool = False
) -> Part:
    """Loft through closed outlines that all have the same number of points.

    Smooth lofts use cubic curves and treat the sections as evenly spaced. These settings are
    explicit because the kernel's defaults give different surfaces in different versions.
    """
    from build123d import Part, Solid, Wire
    from nanocct.Approx import Approx_ParametrizationType
    from nanocct.BRepOffsetAPI import BRepOffsetAPI_ThruSections

    builder = BRepOffsetAPI_ThruSections(True, ruled)
    builder.SetParType(Approx_ParametrizationType.Approx_IsoParametric)
    builder.SetMaxDegree(3)
    for section in sections:
        builder.AddWire(Wire.make_polygon(section, close=True).wrapped)
    builder.Build()
    return Part() + Solid(builder.Shape())


def cone_between(start: tuple[float, float], end: tuple[float, float]) -> Part:
    """Build a cone or cylinder on the Z axis from its (height, radius) at each end."""
    from build123d import Cone, Pos

    (start_z, start_radius), (end_z, end_radius) = start, end
    if start_radius == end_radius:
        return cylinders_at([(0.0, 0.0)], start_radius, start_z, end_z - start_z)
    return Pos(0.0, 0.0, start_z) * Cone(start_radius, end_radius, end_z - start_z, align=None)


def cylinders_at(
    points: Iterable[tuple[float, float]], radius: float, z: float, height: float
) -> Part:
    """Build one upright cylinder with its bottom at ``z`` on every (x, y) point."""
    from build123d import Cylinder, Part, Pos

    return Part() + [Pos(x, y, z) * Cylinder(radius, height, align=None) for x, y in points]
