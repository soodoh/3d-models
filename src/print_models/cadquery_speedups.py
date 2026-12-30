"""Workarounds for slow CadQuery internals that leave geometry unchanged."""

from __future__ import annotations


def use_indexed_shape_lookup() -> None:
    """Make CadQuery list sub-shapes by index instead of iterating the OCP map.

    With CadQuery 2.8 and OCP 7.9, iterating a ``TopTools_IndexedMapOfShape`` costs about 4 ms per
    call however small the shape is. ``cqkit`` selectors do that for every edge of a Gridfinity box,
    which took over 90% of its build time. Indexing the same map returns the same shapes in the same
    order. Remove this once CadQuery's ``Shape._entities`` no longer iterates the map.
    """
    from cadquery.occ_impl import shapes

    def indexed_entities(self, topo_type):
        shape_map = shapes.TopTools_IndexedMapOfShape()
        shapes.TopExp.MapShapes_s(self.wrapped, shapes.inverse_shape_LUT[topo_type], shape_map)
        return [shape_map.FindKey(index) for index in range(1, shape_map.Extent() + 1)]

    shapes.Shape._entities = indexed_entities
