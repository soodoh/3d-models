"""CadQuery Gridfinity box used only by models that are not on build123d yet.

Delete this module once ``gridfinity_irregular_box``, ``gridfinity_sloped_tray``, and
``gridfinity_silverware_set`` are ported.
"""

from __future__ import annotations

from print_models.cadquery_speedups import use_indexed_shape_lookup
from print_models.models.gridfinity_box import (
    GRID_UNIT_MM,
    DividerSpec,
    _axis_segments,
    _has_partial_dividers,
    _split_part_name,
)


class FractionalDividerGridfinityBox:
    """GridfinityBox wrapper that renders dividers at explicit centerline positions."""

    def __init__(
        self,
        *,
        unit_width: int,
        unit_depth: int,
        unit_height: int,
        horizontal_specs: tuple[DividerSpec, ...],
        vertical_specs: tuple[DividerSpec, ...],
        wall_thickness_mm: float,
        divider_thickness_mm: float,
        scoops: bool,
        lip_enabled: bool,
        solid: bool = False,
    ) -> None:
        from cqgridfinity import GridfinityBox

        use_indexed_shape_lookup()

        class CustomGridfinityBox(GridfinityBox):
            def __init__(self, *args, **kwargs):
                self.custom_horizontal_specs = horizontal_specs
                self.custom_vertical_specs = vertical_specs
                self.custom_divider_thickness_mm = divider_thickness_mm
                super().__init__(*args, **kwargs)

            @property
            def has_dividers(self):
                return bool(self.custom_horizontal_specs or self.custom_vertical_specs)

            def render_dividers(self):
                import cadquery as cq

                result = None

                for divider_spec in self.custom_vertical_specs:
                    y_center, y_length = self.divider_span_center_and_length(
                        span_start_u=divider_spec.span_start_u,
                        span_end_u=divider_spec.span_end_u,
                        axis_unit_count=self.width_u,
                        outer_axis_size=self.outer_w,
                        half_axis=self.half_w,
                    )
                    wall = (
                        cq.Workplane("XY")
                        .rect(self.custom_divider_thickness_mm, y_length)
                        .extrude(self.max_height)
                        .translate(
                            (
                                divider_spec.position_u * GRID_UNIT_MM - self.half_in,
                                y_center,
                                self.floor_h,
                            )
                        )
                    )
                    result = wall if result is None else result.union(wall)

                for divider_spec in self.custom_horizontal_specs:
                    x_center, x_length = self.divider_span_center_and_length(
                        span_start_u=divider_spec.span_start_u,
                        span_end_u=divider_spec.span_end_u,
                        axis_unit_count=self.length_u,
                        outer_axis_size=self.outer_l,
                        half_axis=self.half_l,
                    )
                    wall = (
                        cq.Workplane("XY")
                        .rect(x_length, self.custom_divider_thickness_mm)
                        .extrude(self.max_height)
                        .translate(
                            (
                                x_center,
                                divider_spec.position_u * GRID_UNIT_MM - self.half_in,
                                self.floor_h,
                            )
                        )
                    )
                    result = wall if result is None else result.union(wall)

                return result

            def divider_span_center_and_length(
                self,
                *,
                span_start_u,
                span_end_u,
                axis_unit_count,
                outer_axis_size,
                half_axis,
            ):
                if span_start_u == 0:
                    span_start = half_axis - outer_axis_size / 2.0
                else:
                    span_start = span_start_u * GRID_UNIT_MM - self.half_in

                if span_end_u == axis_unit_count:
                    span_end = half_axis + outer_axis_size / 2.0
                else:
                    span_end = span_end_u * GRID_UNIT_MM - self.half_in

                return span_start + (span_end - span_start) / 2.0, span_end - span_start

        self.box = CustomGridfinityBox(
            unit_width,
            unit_depth,
            unit_height,
            holes=False,
            solid=solid,
            scoops=scoops,
            labels=False,
            no_lip=not lip_enabled,
            fillet_interior=not _has_partial_dividers(
                horizontal_specs=horizontal_specs,
                vertical_specs=vertical_specs,
                unit_width=unit_width,
                unit_depth=unit_depth,
            ),
            wall_th=wall_thickness_mm,
        )

    def render(self):
        return self.box.render()


def split_filled_gridfinity_cradle(
    rendered_box,
    *,
    unit_width: int,
    unit_depth: int,
    unit_height: int,
    split_width_positions_u: tuple[float, ...],
    split_depth_positions_u: tuple[float, ...] = (),
    wall_thickness_mm: float,
) -> dict[str, object]:
    """Split a filled cradle into exact clipped parts."""
    return _split_rendered_box(
        rendered_box,
        split_width_positions_u=split_width_positions_u,
        split_depth_positions_u=split_depth_positions_u,
        unit_width=unit_width,
        unit_depth=unit_depth,
    )


def _split_rendered_box(
    rendered_box,
    *,
    split_width_positions_u: tuple[float, ...],
    split_depth_positions_u: tuple[float, ...],
    unit_width: int,
    unit_depth: int,
):
    if not split_width_positions_u and not split_depth_positions_u:
        return {"whole": rendered_box}

    import cadquery as cq

    bounding_box = rendered_box.val().BoundingBox()
    width_segments = _axis_segments(
        minimum=bounding_box.xmin,
        maximum=bounding_box.xmax,
        unit_count=unit_width,
        split_positions_u=split_width_positions_u,
    )
    depth_segments = _axis_segments(
        minimum=bounding_box.ymin,
        maximum=bounding_box.ymax,
        unit_count=unit_depth,
        split_positions_u=split_depth_positions_u,
    )

    padding_mm = 2.0
    z_size = bounding_box.zlen + 2 * padding_mm
    z_center = bounding_box.zmin + bounding_box.zlen / 2.0
    parts = {}

    for width_index, (width_minimum, width_maximum) in enumerate(width_segments, start=1):
        for depth_index, (depth_minimum, depth_maximum) in enumerate(
            depth_segments,
            start=1,
        ):
            cutter = (
                cq.Workplane("XY")
                .box(
                    width_maximum - width_minimum,
                    depth_maximum - depth_minimum,
                    z_size,
                )
                .translate(
                    (
                        width_minimum + (width_maximum - width_minimum) / 2.0,
                        depth_minimum + (depth_maximum - depth_minimum) / 2.0,
                        z_center,
                    )
                )
            )
            part_name = _split_part_name(
                width_index=width_index,
                width_count=len(width_segments),
                depth_index=depth_index,
                depth_count=len(depth_segments),
            )
            parts[part_name] = rendered_box.intersect(cutter)

    return parts
