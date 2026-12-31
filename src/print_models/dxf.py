"""Shared helpers for turning DXF line art into build123d faces."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from build123d import Face, Part

OUTLINE_TOLERANCE_MM = 1e-6


def dxf_faces(path: Path, *, x_scale: float = 1.0, y_scale: float = 1.0) -> list[Face]:
    """Read the closed outlines in a DXF file as filled faces.

    An outline inside another one is a hole, an outline inside that hole is a separate island, and
    so on.
    """
    from build123d import Edge, Face, GeomType, Wire, import_dxf

    if x_scale <= 0 or y_scale <= 0:
        raise ValueError("DXF scale factors must be positive.")

    segments = []
    for edge in (edge for shape in import_dxf(path) for edge in shape.edges()):
        if edge.geom_type != GeomType.LINE:
            raise ValueError(f"{path.name} contains curves; only straight segments are supported.")
        segments.append(
            Edge.make_line(
                *((point.X * x_scale, point.Y * y_scale) for point in (edge @ 0, edge @ 1))
            )
        )
    outlines = Wire.combine(segments, OUTLINE_TOLERANCE_MM)
    if not outlines:
        raise ValueError(f"{path.name} contains no outlines.")
    if not all(outline.is_closed for outline in outlines):
        raise ValueError(f"{path.name} contains an open outline.")

    filled = [Face(outline) for outline in outlines]
    boxes = [outline.bounding_box() for outline in outlines]
    containers = [
        {
            other
            for other, face in enumerate(filled)
            if other != index
            and boxes[index].within(boxes[other])
            and face.is_inside(outline.vertices()[0])
        }
        for index, outline in enumerate(outlines)
    ]
    return [
        Face(
            outline,
            [
                outlines[hole]
                for hole, around in enumerate(containers)
                if index in around and len(around) == len(containers[index]) + 1
            ],
        )
        for index, outline in enumerate(outlines)
        if len(containers[index]) % 2 == 0
    ]


def extrude_dxf(
    path: Path, *, amount: float, x_scale: float = 1.0, y_scale: float = 1.0
) -> list[Part]:
    """Extrude every filled region in a DXF file from Z=0, downward if the amount is negative.

    Start engraved logos exactly on the surface they cut; the CAD kernel is about ten times slower
    when a detailed cutter sticks out of the part.
    """
    from build123d import extrude

    if amount == 0:
        raise ValueError("DXF extrusion amount must not be zero.")
    # Cleaning detailed logos is very slow and does not change their shape.
    return [
        extrude(face, amount=amount, dir=(0.0, 0.0, 1.0), clean=False)
        for face in dxf_faces(path, x_scale=x_scale, y_scale=y_scale)
    ]
