"""Measure, export, and draw model results from either CAD library.

CadQuery and build123d crash Python when both run in one process, so nothing here imports a library
that the given shape does not already use.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

STL_TOLERANCE_MM = 0.1
STL_ANGULAR_TOLERANCE = 0.1
SVG_FILL_RATIO = 0.75
SVG_CURVE_SEGMENTS = 24
VISIBLE_COLOR = "rgb(0,0,0)"
HIDDEN_COLOR = "rgb(160,160,160)"

Vector3 = tuple[float, float, float]


@dataclass(frozen=True)
class ShapeMeasurements:
    valid: bool
    solids: int
    volume: float
    area: float
    minimum: Vector3
    maximum: Vector3
    center: Vector3


def is_build123d(shape: Any) -> bool:
    library = sys.modules.get("build123d")
    return library is not None and isinstance(shape, library.Shape)


def measure_shape(shape: Any) -> ShapeMeasurements:
    if is_build123d(shape):
        from build123d import CenterOf

        box = shape.bounding_box()
        return ShapeMeasurements(
            valid=shape.is_valid,
            solids=len(shape.solids()),
            volume=shape.volume,
            area=shape.area,
            minimum=tuple(box.min),
            maximum=tuple(box.max),
            center=tuple(shape.center(CenterOf.MASS)),
        )

    import cadquery as cq

    if isinstance(shape, cq.Workplane):
        shape = cq.Compound.makeCompound(shape.vals())
    box = shape.BoundingBox()
    return ShapeMeasurements(
        valid=shape.isValid(),
        solids=len(shape.Solids()),
        volume=shape.Volume(),
        area=shape.Area(),
        minimum=(box.xmin, box.ymin, box.zmin),
        maximum=(box.xmax, box.ymax, box.zmax),
        center=shape.Center().toTuple(),
    )


def export_shape(shape: Any, path: Path) -> None:
    """Write a shape in the format named by the path's extension."""
    if not is_build123d(shape):
        if hasattr(shape, "export"):
            shape.export(str(path))
            return
        from cadquery import exporters

        exporters.export(shape, str(path))
        return

    from build123d import Mesher, export_step, export_stl

    file_format = path.suffix.lower()
    if file_format == ".stl":
        export_stl(shape, path, STL_TOLERANCE_MM, STL_ANGULAR_TOLERANCE)
    elif file_format == ".step":
        export_step(shape, path)
    elif file_format == ".3mf":
        mesher = Mesher()
        mesher.add_shape(shape, STL_TOLERANCE_MM, STL_ANGULAR_TOLERANCE)
        mesher.write(path)
    elif file_format == ".svg":
        path.write_text(draw_svg(shape))
    else:
        raise ValueError(f"Cannot export {path.name}: unsupported format {file_format!r}.")


def draw_svg(
    shape: Any,
    *,
    width: int = 800,
    height: int = 600,
    margin: int = 30,
    direction: Vector3 = (-1.75, 1.1, 5.0),
    show_axes: bool = False,
    show_hidden: bool = True,
) -> str:
    """Draw a shape as line art, looking at it from ``direction``."""
    if is_build123d(shape):
        return _draw_build123d_svg(shape, width, height, margin, direction, show_hidden)

    from cadquery import exporters

    return exporters.getSVG(
        shape.val() if hasattr(shape, "val") else shape,
        {
            "width": width,
            "height": height,
            "marginLeft": margin,
            "marginTop": margin,
            "projectionDir": direction,
            "showAxes": show_axes,
            "showHidden": show_hidden,
        },
    )


def _draw_build123d_svg(
    shape: Any, width: int, height: int, margin: int, direction: Vector3, show_hidden: bool
) -> str:
    box = shape.bounding_box()
    center = box.center()
    distance = 10.0 * box.diagonal
    viewpoint = [origin + step * distance for origin, step in zip(center, direction, strict=True)]
    looks_down = abs(direction[2]) >= max(abs(direction[0]), abs(direction[1]))
    visible, hidden = shape.drawing_view(viewpoint, (0, 1, 0) if looks_down else (0, 0, 1), center)

    visible_lines = [_edge_points(edge) for edge in visible]
    hidden_lines = [_edge_points(edge) for edge in hidden] if show_hidden else []
    points = [point for line in visible_lines + hidden_lines for point in line]
    left, right = min(x for x, _ in points), max(x for x, _ in points)
    bottom, top = min(y for _, y in points), max(y for _, y in points)
    scale = SVG_FILL_RATIO * min(width / (right - left), height / (top - bottom))
    shift = f"{margin / scale - left},{-top - margin / scale}"
    stroke = 1.0 / scale
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
<g transform="scale({scale}, -{scale}) translate({shift})" stroke-width="{stroke}" fill="none">
<g stroke="{HIDDEN_COLOR}" stroke-dasharray="{stroke},{stroke}">
{_svg_paths(hidden_lines)}
</g>
<g stroke="{VISIBLE_COLOR}">
{_svg_paths(visible_lines)}
</g>
</g>
</svg>
"""


def _edge_points(edge: Any) -> list[tuple[float, float]]:
    from build123d import GeomType

    segments = 1 if edge.geom_type == GeomType.LINE else SVG_CURVE_SEGMENTS
    positions = edge.positions([index / segments for index in range(segments + 1)])
    return [(point.X, point.Y) for point in positions]


def _svg_paths(lines: Iterable[list[tuple[float, float]]]) -> str:
    return "\n".join(
        f'<path d="M{" L".join(f"{x:.6f},{y:.6f}" for x, y in line)}"/>' for line in lines
    )
