"""Shared build123d primitives for sliding dovetail panels."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from build123d import Part


def trapezoidal_panel(
    *,
    length: float,
    bottom_width: float,
    height: float,
    side_inset: float,
    extrusion_axis: str,
    front_inset: float = 0.0,
) -> Part:
    """Build a panel whose top narrows at the sides and optionally at the front."""
    from build123d import Plane, Polygon, Pos, Rectangle, extrude, loft

    top_width = bottom_width - side_inset * 2.0
    top_length = length - front_inset
    if length <= 0 or bottom_width <= 0 or height <= 0:
        raise ValueError("Dovetail panel dimensions must be positive.")
    if side_inset < 0 or top_width <= 0:
        raise ValueError("Dovetail panel side inset leaves no printable top width.")
    if front_inset < 0 or top_length <= 0:
        raise ValueError("Dovetail panel front inset leaves no printable top length.")
    if extrusion_axis not in {"x", "y"}:
        raise ValueError("extrusion_axis must be 'x' or 'y'.")

    if front_inset == 0:
        profile = Polygon(
            (-bottom_width / 2.0, 0.0),
            (bottom_width / 2.0, 0.0),
            (top_width / 2.0, height),
            (-top_width / 2.0, height),
            align=None,
        )
        plane = Plane.YZ if extrusion_axis == "x" else Plane.XZ
        return extrude(plane * profile, amount=length / 2.0, both=True)

    if extrusion_axis == "x":
        bottom = Rectangle(length, bottom_width)
        top = Pos(front_inset / 2.0, 0.0, height) * Rectangle(top_length, top_width)
    else:
        bottom = Rectangle(bottom_width, length)
        top = Pos(0.0, front_inset / 2.0, height) * Rectangle(top_width, top_length)
    return loft((bottom, top))
