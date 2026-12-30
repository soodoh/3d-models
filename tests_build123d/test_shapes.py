"""Tests for exporting, drawing, and separating models that use different CAD libraries."""

import argparse
import contextlib
import io
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from build123d import Box, Cylinder

from print_models.catalog import cad_library, group_by_library, load_models
from print_models.cli import export_models
from print_models.shapes import draw_svg, export_shape, measure_shape


class ShapeTests(unittest.TestCase):
    def test_measures_a_part(self) -> None:
        measured = measure_shape(Box(10, 20, 30))
        self.assertTrue(measured.valid)
        self.assertEqual(measured.solids, 1)
        self.assertAlmostEqual(measured.volume, 6000.0)
        self.assertAlmostEqual(measured.area, 2200.0)
        self.assertAlmostEqual(measured.minimum[2], -15.0, places=5)
        self.assertAlmostEqual(measured.maximum[1], 10.0, places=5)

    def test_exports_every_supported_format(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for file_format in ("stl", "step", "3mf", "svg"):
                with self.subTest(file_format):
                    path = Path(directory) / f"part.{file_format}"
                    export_shape(Cylinder(5, 10), path)
                    self.assertGreater(path.stat().st_size, 0)
            with self.assertRaisesRegex(ValueError, "unsupported format"):
                export_shape(Cylinder(5, 10), Path(directory) / "part.obj")

    def test_drawing_fits_the_requested_canvas(self) -> None:
        for direction in ((0, 0, 1), (0, -1, 0), (-1.75, 1.1, 5.0)):
            with self.subTest(direction):
                root = ET.fromstring(
                    draw_svg(Box(10, 20, 30), width=400, height=300, direction=direction)
                )
                self.assertEqual(root.attrib["width"], "400")
                self.assertTrue(list(root.iter("{http://www.w3.org/2000/svg}path")))


class LibrarySeparationTests(unittest.TestCase):
    def test_exports_models_from_both_libraries_in_one_command(self) -> None:
        names = ("gridfinity_shims", "oxo_ice_cream_scoop_trigger_keeper")
        models = {name: module for name, module in load_models().items() if name in names}
        self.assertEqual(len(group_by_library(models)), 2)
        self.assertEqual(cad_library(models["gridfinity_shims"]), "build123d")

        with tempfile.TemporaryDirectory() as directory:
            args = argparse.Namespace(
                all=True, model=None, formats=["stl"], out_dir=Path(directory), param=[]
            )
            with contextlib.redirect_stdout(io.StringIO()):
                export_models(models, args)
            written = [path.name for path in Path(directory).iterdir()]

        for name in names:
            self.assertTrue(any(file_name.startswith(name) for file_name in written), name)


if __name__ == "__main__":
    unittest.main()
