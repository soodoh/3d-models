"""Topology regressions for the sliding card-storage boxes."""

from __future__ import annotations

import tempfile
import unittest
from importlib.resources import files
from pathlib import Path

from build123d import Face, Part, Pos

from print_models.dxf import dxf_faces, extrude_dxf
from print_models.models import (
    dutch_blitz_storage_box,
    five_crowns_storage_box,
    monopoly_deal_storage_box,
)

Point = tuple[float, float]
Segment = tuple[Point, Point]


class CardStorageBoxTopologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.results = {
            "dutch_blitz": dutch_blitz_storage_box.build(),
            "five_crowns": five_crowns_storage_box.build(),
            "monopoly_deal": monopoly_deal_storage_box.build(),
        }

    def test_default_parts_are_valid_connected_solids(self) -> None:
        for model_name, result in self.results.items():
            for part_name, part in result.items():
                with self.subTest(model=model_name, part=part_name):
                    self.assertTrue(part.is_valid)
                    self.assertEqual(len(part.solids()), 1)

    def test_default_part_envelopes_remain_stable(self) -> None:
        expected_envelopes = {
            ("dutch_blitz", "container"): (63.2, 66.4, 91.076608),
            ("dutch_blitz", "lid"): (59.0, 62.220216, 3.076608),
            ("five_crowns", "container"): (98.362904, 64.0, 48.0),
            ("five_crowns", "lid"): (95.362904, 61.820216, 5.53),
            ("monopoly_deal", "container"): (98.362904, 64.0, 41.0),
            ("monopoly_deal", "lid"): (95.362904, 61.820216, 5.53),
        }
        for (model_name, part_name), expected in expected_envelopes.items():
            with self.subTest(model=model_name, part=part_name):
                bounding_box = self.results[model_name][part_name].bounding_box()
                actual = tuple(bounding_box.size)
                for actual_extent, expected_extent in zip(actual, expected, strict=True):
                    self.assertAlmostEqual(actual_extent, expected_extent, places=5)

    def test_dutch_blitz_defaults_use_card_holder_insert_measurements(self) -> None:
        self.assertEqual(dutch_blitz_storage_box.PARAMETERS["card_length"], 82.0)
        self.assertEqual(dutch_blitz_storage_box.PARAMETERS["card_width"], 58.4)
        self.assertEqual(dutch_blitz_storage_box.PARAMETERS["deck_thickness"], 12.6)
        self.assertEqual(dutch_blitz_storage_box.PARAMETERS["divider_count"], 4)
        self.assertLess(
            63.2 * 66.4 * 91.076608,
            0.55 * (123.0 * 66.0 * 92.0),
        )

    def test_dutch_blitz_lid_handle_sits_below_the_logo(self) -> None:
        plain_lid = dutch_blitz_storage_box.build(
            part="lid", logo_depth=0, handle_slot=False, click_feature=False
        )["lid"]
        notched_lid = dutch_blitz_storage_box.build(
            part="lid", logo_depth=0, handle_slot=True, click_feature=False
        )["lid"]
        handle_cut = plain_lid - notched_lid
        bounding_box = handle_cut.bounding_box()

        self.assertAlmostEqual(bounding_box.min.X, -12.5)
        self.assertAlmostEqual(bounding_box.max.X, 12.5)
        self.assertLess(bounding_box.max.Y, 0.0)

    def test_dutch_blitz_lid_slides_and_locks_from_the_front(self) -> None:
        container = self.results["dutch_blitz"]["container"]
        lid = self.results["dutch_blitz"]["lid"]
        lid_z = 88.0
        locked_lid = Pos(0.0, -2.089892, lid_z) * lid
        sliding_lid = Pos(0.0, -15.0, lid_z) * lid

        self.assertAlmostEqual(_overlap_volume(container, locked_lid), 0.0, places=6)
        self.assertGreater(_overlap_volume(container, sliding_lid), 0.0)

    def test_logo_optional_lids_remain_valid(self) -> None:
        for module in (five_crowns_storage_box, monopoly_deal_storage_box):
            with self.subTest(model=module.NAME):
                lid = module.build(part="lid", logo_raise=False)["lid"]
                self.assertTrue(lid.is_valid)
                self.assertEqual(len(lid.solids()), 1)

    def test_fixed_logo_regions_preserve_nested_islands_and_counters(self) -> None:
        logos = (
            (five_crowns_storage_box, 3, 1692.4281594000984),
            (monopoly_deal_storage_box, 10, 717.5424851199696),
        )
        for module, expected_region_count, expected_volume in logos:
            with self.subTest(model=module.NAME):
                logo_path = files("print_models.assets.logos").joinpath(module._LOGO_FILE)
                regions = extrude_dxf(logo_path, amount=1.0)
                self.assertEqual(len(regions), expected_region_count)
                self.assertTrue(all(region.is_valid for region in regions))
                self.assertAlmostEqual(
                    sum(region.volume for region in regions), expected_volume, places=5
                )

    def test_dutch_blitz_uses_valid_fraunces_otf_slogans(self) -> None:
        font_path = dutch_blitz_storage_box._slogan_font_path()
        self.assertEqual(font_path.suffix, ".otf")
        self.assertTrue(font_path.is_file())
        license_path = font_path.with_name("OFL.txt")
        self.assertTrue(license_path.is_file())
        self.assertIn("SIL OPEN FONT LICENSE", license_path.read_text())

        for side in (1.0, -1.0):
            with self.subTest(side=side):
                cutter = Part() + dutch_blitz_storage_box._short_side_slogan_cutter(
                    side=side, x=61.5, z_center=46.0, size=10.0, depth=0.8
                )
                solids = cutter.solids()
                size = cutter.bounding_box().size
                self.assertTrue(cutter.is_valid)
                self.assertEqual(len(solids), 20)
                self.assertTrue(all(solid.is_valid for solid in solids))
                self.assertAlmostEqual(
                    sum(solid.volume for solid in solids), 236.4336138556583, places=5
                )
                self.assertAlmostEqual(size.X, 0.8, places=5)
                self.assertAlmostEqual(size.Y, 51.85504577291667, places=5)
                self.assertAlmostEqual(size.Z, 16.159993689583338, places=5)


def _overlap_volume(first: Part, second: Part) -> float:
    return sum(solid.volume for solid in (first & second).solids())


class DxfTests(unittest.TestCase):
    def test_faces_keep_holes_and_islands_apart(self) -> None:
        # The nested squares are listed from the inside out, so order cannot decide nesting.
        faces = self._faces(_square(1.0) + _square(2.0) + _square(3.0) + _square(1.0, x=10.0))

        self.assertEqual(sorted(round(face.area, 6) for face in faces), [4.0, 4.0, 20.0])
        self.assertEqual(sorted(len(face.inner_wires()) for face in faces), [0, 0, 1])

    def test_scales_each_axis(self) -> None:
        (face,) = self._faces(_square(1.0), x_scale=3.0, y_scale=0.5)

        self.assertAlmostEqual(face.bounding_box().size.X, 6.0)
        self.assertAlmostEqual(face.bounding_box().size.Y, 1.0)

    def test_extrudes_up_or_down_from_the_origin(self) -> None:
        for amount, expected in ((0.8, (0.0, 0.8)), (-0.8, (-0.8, 0.0))):
            with self.subTest(amount=amount):
                (region,) = extrude_dxf(self._write(_square(1.0)), amount=amount)
                bounds = region.bounding_box()
                self.assertAlmostEqual(bounds.min.Z, expected[0])
                self.assertAlmostEqual(bounds.max.Z, expected[1])

    def test_rejects_unusable_input(self) -> None:
        with self.assertRaisesRegex(ValueError, "open outline"):
            self._faces(_square(1.0)[:-1])
        with self.assertRaisesRegex(ValueError, "scale factors"):
            self._faces(_square(1.0), x_scale=0.0)
        with self.assertRaisesRegex(ValueError, "must not be zero"):
            extrude_dxf(self._write(_square(1.0)), amount=0.0)

    def _faces(self, segments: list[Segment], **scales: float) -> list[Face]:
        return dxf_faces(self._write(segments), **scales)

    def _write(self, segments: list[Segment]) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "outlines.dxf"
        rows = ["0", "SECTION", "2", "ENTITIES"]
        for (x1, y1), (x2, y2) in segments:
            rows += ["0", "LINE", "8", "0", "10", str(x1), "20", str(y1)]
            rows += ["11", str(x2), "21", str(y2)]
        path.write_text("\n".join([*rows, "0", "ENDSEC", "0", "EOF", ""]))
        return path


def _square(half: float, x: float = 0.0) -> list[Segment]:
    corners = [(x - half, -half), (x + half, -half), (x + half, half), (x - half, half)]
    return list(zip(corners, corners[1:] + corners[:1], strict=True))


if __name__ == "__main__":
    unittest.main()
