"""The CadQuery speedup must return exactly what CadQuery returns."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from print_models.cadquery_speedups import use_indexed_shape_lookup


class IndexedShapeLookupTests(unittest.TestCase):
    def test_returns_the_same_shapes_in_the_same_order(self) -> None:
        import cadquery as cq
        from OCP.TopExp import TopExp
        from OCP.TopTools import TopTools_IndexedMapOfShape

        solid = cq.Workplane("XY").box(10, 8, 6).edges("|Z").fillet(1).faces(">Z").shell(1).val()

        with patch.object(cq.Shape, "_entities", cq.Shape._entities):
            use_indexed_shape_lookup()
            for kind in ("Vertex", "Edge", "Wire", "Face", "Shell", "Solid"):
                with self.subTest(kind=kind):
                    native = TopTools_IndexedMapOfShape()
                    shape_type = cq.occ_impl.shapes.inverse_shape_LUT[kind]
                    TopExp.MapShapes_s(solid.wrapped, shape_type, native)
                    expected = list(native)
                    actual = solid._entities(kind)

                    self.assertGreater(len(expected), 0)
                    self.assertEqual(len(actual), len(expected))
                    for left, right in zip(actual, expected, strict=True):
                        self.assertTrue(left.IsEqual(right))


if __name__ == "__main__":
    unittest.main()
