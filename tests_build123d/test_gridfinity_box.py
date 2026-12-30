"""Focused policy and geometry tests for Gridfinity box models."""

from __future__ import annotations

import unittest

from build123d import Axis, Box, Part, Pos, Vector

import print_models.models.gridfinity_box as gridfinity_box


def overlap_volume(first: Part, second: Part) -> float:
    overlap = first & second
    return sum(solid.volume for solid in overlap.solids()) if overlap else 0.0


class SplitBoxSupportPolicyTests(unittest.TestCase):
    def test_lattice_support_parameter_is_not_exposed(self) -> None:
        self.assertNotIn("split_supports", gridfinity_box.PARAMETERS)

    def test_split_parts_have_exactly_the_unsplit_box_volume(self) -> None:
        build_parameters = {
            "unit_width": 7,
            "unit_depth": 2,
            "unit_height": 8,
            "auto_split": False,
        }
        whole_parts = gridfinity_box.build(**build_parameters)
        split_parts = gridfinity_box.build(**build_parameters, split_width_u="4")

        whole_part = next(iter(whole_parts.values()))
        split_volume = sum(part.volume for part in split_parts.values())

        self.assertEqual(len(split_parts), 2)
        self.assertAlmostEqual(split_volume, whole_part.volume, places=3)
        self.assertTrue(all(part.is_valid for part in split_parts.values()))

    def test_raised_floor_remains_local_to_its_split_segment(self) -> None:
        parts = gridfinity_box.build(
            unit_width=7,
            unit_depth=2,
            unit_height=8,
            split_width_u="4",
            auto_split=False,
            raised_floors="0-1@0-1:100",
        )
        unaffected_part = next(
            part for name, part in parts.items() if name.endswith("width_2_of_2")
        )

        self.assertEqual(len(unaffected_part.solids()), 1)
        self.assertTrue(unaffected_part.is_valid)
        self.assertAlmostEqual(unaffected_part.bounding_box().max.Z, 59.8, places=3)


class DovetailLidPolicyTests(unittest.TestCase):
    def test_validates_and_normalizes_lid_style(self) -> None:
        self.assertEqual(gridfinity_box._resolve_lid_style(" ZIPLOCK "), "ziplock")
        self.assertEqual(gridfinity_box._resolve_lid_style("wrap"), "wrap")
        with self.assertRaisesRegex(ValueError, "lid_style must be one of"):
            gridfinity_box._resolve_lid_style("hinged")
        with self.assertRaisesRegex(ValueError, "lid_style must be one of"):
            gridfinity_box._resolve_lid_style(1)

    def test_validates_and_normalizes_lid_text(self) -> None:
        self.assertEqual(
            gridfinity_box._resolve_lid_text("  Snack  ", lid_style="ziplock"),
            "Snack",
        )
        self.assertEqual(gridfinity_box._resolve_lid_text("   ", lid_style="none"), "")
        with self.assertRaisesRegex(ValueError, "lid_text must be a string"):
            gridfinity_box._resolve_lid_text(1, lid_style="ziplock")
        with self.assertRaisesRegex(ValueError, "lid_text requires"):
            gridfinity_box.build(
                unit_width=1,
                unit_depth=1,
                unit_height=2,
                auto_split=False,
                lid_text="Snack",
            )

    def test_default_mode_preserves_legacy_geometry_and_name(self) -> None:
        result = gridfinity_box.build(
            unit_width=1,
            unit_depth=1,
            unit_height=3,
            auto_split=False,
        )
        explicit_result = gridfinity_box.build(
            unit_width=1,
            unit_depth=1,
            unit_height=3,
            auto_split=False,
            lid_style="none",
        )

        self.assertEqual(tuple(result), ("1x1x3u",))
        self.assertEqual(tuple(explicit_result), tuple(result))
        for part in (result["1x1x3u"], explicit_result["1x1x3u"]):
            bounding_box = part.bounding_box()
            self.assertEqual(len(part.solids()), 1)
            self.assertAlmostEqual(bounding_box.size.X, 41.5)
            self.assertAlmostEqual(bounding_box.size.Y, 41.5)
            self.assertAlmostEqual(bounding_box.size.Z, 24.8)
            self.assertAlmostEqual(part.volume, 14436.019618066, places=4)

    def test_stackable_lip_defaults_true_and_can_be_disabled(self) -> None:
        self.assertIs(gridfinity_box.PARAMETERS["stackable_lip"], True)
        default_result = gridfinity_box.build(
            unit_width=1,
            unit_depth=1,
            unit_height=3,
            auto_split=False,
        )
        lipless_result = gridfinity_box.build(
            unit_width=1,
            unit_depth=1,
            unit_height=3,
            auto_split=False,
            stackable_lip=False,
        )

        self.assertEqual(tuple(default_result), ("1x1x3u",))
        self.assertEqual(tuple(lipless_result), ("1x1x3u_no_stackable_lip",))
        default_part = default_result["1x1x3u"]
        lipless_part = lipless_result["1x1x3u_no_stackable_lip"]
        self.assertTrue(lipless_part.is_valid)
        self.assertEqual(len(lipless_part.solids()), 1)
        self.assertLess(lipless_part.volume, default_part.volume)

    def test_selects_longest_slide_axis_and_depth_on_ties(self) -> None:
        box = Pos(0.0, 0.0, 10.0) * Box(83.5, 209.5, 20.0)
        depth_layout = gridfinity_box._resolve_dovetail_layout(
            box,
            unit_width=2,
            unit_depth=5,
        )
        width_layout = gridfinity_box._resolve_dovetail_layout(
            box,
            unit_width=5,
            unit_depth=2,
        )
        tied_layout = gridfinity_box._resolve_dovetail_layout(
            box,
            unit_width=2,
            unit_depth=2,
        )

        self.assertEqual(depth_layout.slide_axis, "depth")
        self.assertEqual(width_layout.slide_axis, "width")
        self.assertEqual(tied_layout.slide_axis, "depth")


class DovetailLidGeometryTests(unittest.TestCase):
    def assert_modeled_lid_clearances(self, box, lid, layout) -> None:
        box_bounds = box.bounding_box()
        lid_bounds = lid.bounding_box()
        if layout.slide_axis == "depth":
            lateral_clearances = (
                lid_bounds.min.X - (box_bounds.min.X + gridfinity_box.DOVETAIL_THROAT_MM),
                box_bounds.max.X - gridfinity_box.DOVETAIL_THROAT_MM - lid_bounds.max.X,
            )
            end_clearances = (
                lid_bounds.min.Y - (box_bounds.min.Y + gridfinity_box.DOVETAIL_THROAT_MM),
                box_bounds.max.Y - lid_bounds.max.Y,
            )
        else:
            lateral_clearances = (
                lid_bounds.min.Y - (box_bounds.min.Y + gridfinity_box.DOVETAIL_THROAT_MM),
                box_bounds.max.Y - gridfinity_box.DOVETAIL_THROAT_MM - lid_bounds.max.Y,
            )
            end_clearances = (
                lid_bounds.min.X - (box_bounds.min.X + gridfinity_box.DOVETAIL_THROAT_MM),
                box_bounds.max.X - lid_bounds.max.X,
            )

        for clearance in (*lateral_clearances, *end_clearances):
            self.assertAlmostEqual(
                clearance,
                gridfinity_box.DOVETAIL_MODELED_CLEARANCE_MM,
                places=5,
            )

    @classmethod
    def setUpClass(cls) -> None:
        cls.ziplock = gridfinity_box.build(
            unit_width=2,
            unit_depth=5,
            unit_height=3,
            auto_split=False,
            lid_style="ziplock",
        )
        cls.wrap = gridfinity_box.build(
            unit_width=2,
            unit_depth=5,
            unit_height=3,
            auto_split=False,
            lid_style="wrap",
        )

    def test_exports_valid_matching_box_and_lid_parts(self) -> None:
        self.assertEqual(
            tuple(self.ziplock),
            (
                "2x5x3u_dovetail_ziplock_box",
                "2x5x3u_dovetail_ziplock_lid",
            ),
        )
        for part in self.ziplock.values():
            self.assertTrue(part.is_valid)
            self.assertEqual(len(part.solids()), 1)
        lid = self.ziplock["2x5x3u_dovetail_ziplock_lid"]
        lid_box = lid.bounding_box()
        bottom_box = lid.faces().sort_by(Axis.Z)[0].bounding_box()
        top_box = lid.faces().sort_by(Axis.Z)[-1].bounding_box()
        self.assertAlmostEqual(lid_box.min.Z, 0.0, places=6)
        self.assertAlmostEqual(
            lid_box.size.Z,
            gridfinity_box.DOVETAIL_LID_THICKNESS_MM,
            places=6,
        )
        self.assertAlmostEqual(
            top_box.min.Y - bottom_box.min.Y,
            gridfinity_box.DOVETAIL_SIDE_INSET_MM,
        )
        self.assertAlmostEqual(top_box.max.Y, bottom_box.max.Y)

    def test_adds_raised_lid_text_on_the_fixed_width_rail(self) -> None:
        labeled = gridfinity_box.build(
            unit_width=2,
            unit_depth=5,
            unit_height=3,
            auto_split=False,
            lid_style="ziplock",
            lid_text="Sandwich",
        )
        self.assertEqual(
            tuple(labeled),
            (
                "2x5x3u_dovetail_ziplock_lid_text_sandwich_box",
                "2x5x3u_dovetail_ziplock_lid_text_sandwich_lid",
            ),
        )
        labeled_box = labeled["2x5x3u_dovetail_ziplock_lid_text_sandwich_box"]
        labeled_lid = labeled["2x5x3u_dovetail_ziplock_lid_text_sandwich_lid"]
        plain_box = self.ziplock["2x5x3u_dovetail_ziplock_box"]
        plain_lid = self.ziplock["2x5x3u_dovetail_ziplock_lid"]

        self.assertAlmostEqual(labeled_box.volume, plain_box.volume, places=6)
        self.assertTrue(labeled_lid.is_valid)
        self.assertEqual(len(labeled_lid.solids()), 1)
        self.assertAlmostEqual(
            labeled_lid.bounding_box().size.Z,
            gridfinity_box.DOVETAIL_LID_THICKNESS_MM + gridfinity_box.DOVETAIL_LID_TEXT_RAISE_MM,
            places=6,
        )
        raised_text = labeled_lid - plain_lid
        raised_text_bounds = raised_text.bounding_box()
        self.assertLess(raised_text_bounds.max.X, 0.0)
        self.assertAlmostEqual(
            raised_text_bounds.min.Z,
            gridfinity_box.DOVETAIL_LID_THICKNESS_MM,
            places=6,
        )

    def test_ziplock_and_wrap_openings_are_distinct(self) -> None:
        ziplock_lid = self.ziplock["2x5x3u_dovetail_ziplock_lid"]
        wrap_lid = self.wrap["2x5x3u_dovetail_wrap_lid"]

        self.assertLess(ziplock_lid.volume, wrap_lid.volume)
        self.assertAlmostEqual(
            ziplock_lid.bounding_box().size.Z,
            wrap_lid.bounding_box().size.Z,
        )

    def test_lid_seats_with_low_stop_and_positive_open_end(self) -> None:
        box = self.ziplock["2x5x3u_dovetail_ziplock_box"]
        lid = self.ziplock["2x5x3u_dovetail_ziplock_lid"]
        layout = gridfinity_box._resolve_dovetail_layout(
            box,
            unit_width=2,
            unit_depth=5,
        )
        self.assert_modeled_lid_clearances(box, lid, layout)
        assembled_lid = (
            Pos(0.0, 0.0, layout.box_top_z - gridfinity_box.DOVETAIL_LID_THICKNESS_MM) * lid
        )

        self.assertEqual(overlap_volume(box, assembled_lid), 0.0)
        withdrawn_lid = Pos(0.0, layout.lid_length * 0.5, 0.0) * assembled_lid
        self.assertEqual(overlap_volume(box, withdrawn_lid), 0.0)
        blocked_lid = Pos(0.0, -0.3, 0.0) * assembled_lid
        self.assertGreater(overlap_volume(box, blocked_lid), 1.0)

    def test_lid_closed_corners_are_chamfered_behind_the_exterior_guard(self) -> None:
        lid = self.wrap["2x5x3u_dovetail_wrap_lid"]
        bounds = lid.bounding_box()
        probe_z = bounds.min.Z + 0.1

        self.assertFalse(
            lid.is_inside(
                Vector(bounds.min.X + 1.0, bounds.min.Y + 1.0, probe_z),
                1e-5,
            )
        )
        self.assertFalse(
            lid.is_inside(
                Vector(bounds.max.X - 1.0, bounds.min.Y + 1.0, probe_z),
                1e-5,
            )
        )
        self.assertTrue(
            lid.is_inside(
                Vector(bounds.min.X + 3.0, bounds.min.Y + 3.0, probe_z),
                1e-5,
            )
        )
        self.assertTrue(
            lid.is_inside(
                Vector(bounds.max.X - 3.0, bounds.min.Y + 3.0, probe_z),
                1e-5,
            )
        )
        self.assertTrue(
            lid.is_inside(
                Vector(bounds.min.X + 1.0, bounds.max.Y - 1.0, probe_z),
                1e-5,
            )
        )

    def test_one_unit_footprint_scales_to_valid_distinct_styles(self) -> None:
        results = {
            lid_style: gridfinity_box.build(
                unit_width=1,
                unit_depth=1,
                unit_height=2,
                auto_split=False,
                lid_style=lid_style,
            )
            for lid_style in ("ziplock", "wrap")
        }

        for result in results.values():
            self.assertEqual(len(result), 2)
            for part in result.values():
                self.assertTrue(part.is_valid)
                self.assertEqual(len(part.solids()), 1)
        ziplock_lid = next(
            part for name, part in results["ziplock"].items() if name.endswith("_lid")
        )
        wrap_lid = next(part for name, part in results["wrap"].items() if name.endswith("_lid"))
        self.assertLess(ziplock_lid.volume, wrap_lid.volume)

    def test_width_sliding_lid_clears_travel_and_is_retained(self) -> None:
        result = gridfinity_box.build(
            unit_width=5,
            unit_depth=2,
            unit_height=2,
            auto_split=False,
            lid_style="wrap",
        )
        box = next(part for name, part in result.items() if name.endswith("_box"))
        lid = next(part for name, part in result.items() if name.endswith("_lid"))
        layout = gridfinity_box._resolve_dovetail_layout(
            box,
            unit_width=5,
            unit_depth=2,
        )
        self.assertEqual(layout.slide_axis, "width")
        self.assert_modeled_lid_clearances(box, lid, layout)
        seated_lid = (
            Pos(0.0, 0.0, layout.box_top_z - gridfinity_box.DOVETAIL_LID_THICKNESS_MM) * lid
        )

        for travel_fraction in (0.0, 0.25, 0.5, 1.05):
            with self.subTest(travel_fraction=travel_fraction):
                traveling_lid = Pos(layout.lid_length * travel_fraction, 0.0, 0.0) * seated_lid
                self.assertEqual(overlap_volume(box, traveling_lid), 0.0)

        blocked_lid = Pos(-0.3, 0.0, 0.0) * seated_lid
        self.assertGreater(overlap_volume(box, blocked_lid), 1.0)
        lifted_lid = Pos(0.0, 0.0, gridfinity_box.DOVETAIL_MODELED_CLEARANCE_MM + 0.15) * seated_lid
        self.assertGreater(overlap_volume(box, lifted_lid), 1.0)


class DovetailReferenceGeometryTests(unittest.TestCase):
    @staticmethod
    def is_inside(part, x: float, y: float, z: float) -> bool:
        return part.is_inside(Vector(x, y, z), 1e-5)

    @classmethod
    def setUpClass(cls) -> None:
        cls.ziplock_result = gridfinity_box.build(
            unit_width=2,
            unit_depth=5,
            unit_height=9,
            auto_split=False,
            lid_style="ziplock",
        )
        cls.ziplock_box = cls.ziplock_result["2x5x9u_dovetail_ziplock_box"]
        cls.ziplock_lid = cls.ziplock_result["2x5x9u_dovetail_ziplock_lid"]
        cls.wrap_result = gridfinity_box.build(
            unit_width=2,
            unit_depth=8,
            unit_height=9,
            auto_split=False,
            lid_style="wrap",
        )
        cls.wrap_box = cls.wrap_result["2x8x9u_dovetail_wrap_box"]
        cls.feature_plain_box = cls.build_wrap_feature_box()

    def test_ziplock_reference_height_floor_and_lid_envelope(self) -> None:
        box_bounds = self.ziplock_box.bounding_box()
        lid_bounds = self.ziplock_lid.bounding_box()

        self.assertAlmostEqual(box_bounds.max.Z, 63.0, places=6)
        self.assertTrue(self.is_inside(self.ziplock_box, 0.0, 0.0, 7.39))
        self.assertFalse(self.is_inside(self.ziplock_box, 0.0, 0.0, 7.41))
        self.assertAlmostEqual(lid_bounds.size.X, 81.931376, places=5)
        self.assertAlmostEqual(lid_bounds.size.Y, 208.565685, places=5)
        self.assertAlmostEqual(lid_bounds.size.Z, 2.4, places=5)

    def test_depth_channel_has_vertical_wall_throat_slope_and_open_high_end(self) -> None:
        bounds = self.ziplock_box.bounding_box()
        x_minimum = bounds.min.X
        left_corner_boundary_x = (
            x_minimum
            + gridfinity_box.DOVETAIL_MINIMUM_WALL_MM
            + gridfinity_box.DOVETAIL_CHANNEL_INTERIOR_REACH_MM
        )
        right_corner_boundary_x = (
            bounds.max.X
            - gridfinity_box.DOVETAIL_MINIMUM_WALL_MM
            - gridfinity_box.DOVETAIL_CHANNEL_INTERIOR_REACH_MM
        )

        self.assertTrue(
            self.is_inside(
                self.ziplock_box,
                left_corner_boundary_x - gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                bounds.min.Y + 1.0,
                60.3,
            )
        )
        self.assertFalse(
            self.is_inside(
                self.ziplock_box,
                left_corner_boundary_x + 3.0 * gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                bounds.min.Y + 1.0,
                60.3,
            )
        )
        self.assertTrue(
            self.is_inside(
                self.ziplock_box,
                right_corner_boundary_x + gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                bounds.min.Y + 1.0,
                60.3,
            )
        )
        self.assertFalse(
            self.is_inside(
                self.ziplock_box,
                right_corner_boundary_x - 3.0 * gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                bounds.min.Y + 1.0,
                60.3,
            )
        )
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 2.3, 0.0, 60.3))
        self.assertFalse(self.is_inside(self.ziplock_box, x_minimum + 2.5, 0.0, 60.3))
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 0.62, 0.0, 60.5))
        self.assertFalse(self.is_inside(self.ziplock_box, x_minimum + 0.65, 0.0, 60.5))
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 1.52, 0.0, 61.8))
        self.assertFalse(self.is_inside(self.ziplock_box, x_minimum + 1.55, 0.0, 61.8))
        self.assertTrue(self.is_inside(self.ziplock_box, 0.0, bounds.min.Y + 0.62, 60.4))
        self.assertFalse(self.is_inside(self.ziplock_box, 0.0, bounds.min.Y + 0.65, 60.4))
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 2.3, bounds.min.Y + 0.5, 60.5))
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 2.3, bounds.min.Y + 0.8, 60.5))
        self.assertFalse(
            self.is_inside(self.ziplock_box, x_minimum + 1.0, bounds.min.Y + 1.0, 60.5)
        )
        self.assertTrue(self.is_inside(self.ziplock_box, x_minimum + 1.5, bounds.min.Y + 1.5, 60.5))
        self.assertTrue(
            self.is_inside(self.ziplock_box, bounds.max.X - 1.5, bounds.min.Y + 1.5, 60.5)
        )
        self.assertTrue(self.is_inside(self.ziplock_box, 0.0, bounds.max.Y - 1.0, 60.3))
        self.assertFalse(self.is_inside(self.ziplock_box, 0.0, bounds.max.Y - 1.0, 60.5))
        self.assertFalse(
            self.is_inside(self.ziplock_box, x_minimum + 2.3, bounds.max.Y - 0.5, 60.5)
        )

    def test_width_sliding_uses_the_same_channel_and_end_profile(self) -> None:
        result = gridfinity_box.build(
            unit_width=5,
            unit_depth=2,
            unit_height=9,
            auto_split=False,
            lid_style="ziplock",
        )
        box = result["5x2x9u_dovetail_ziplock_box"]
        bounds = box.bounding_box()
        lower_corner_boundary_y = (
            bounds.min.Y
            + gridfinity_box.DOVETAIL_MINIMUM_WALL_MM
            + gridfinity_box.DOVETAIL_CHANNEL_INTERIOR_REACH_MM
        )
        upper_corner_boundary_y = (
            bounds.max.Y
            - gridfinity_box.DOVETAIL_MINIMUM_WALL_MM
            - gridfinity_box.DOVETAIL_CHANNEL_INTERIOR_REACH_MM
        )

        self.assertTrue(
            self.is_inside(
                box,
                bounds.min.X + 1.0,
                lower_corner_boundary_y - gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                60.3,
            )
        )
        self.assertFalse(
            self.is_inside(
                box,
                bounds.min.X + 1.0,
                lower_corner_boundary_y + 3.0 * gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                60.3,
            )
        )
        self.assertTrue(
            self.is_inside(
                box,
                bounds.min.X + 1.0,
                upper_corner_boundary_y + gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                60.3,
            )
        )
        self.assertFalse(
            self.is_inside(
                box,
                bounds.min.X + 1.0,
                upper_corner_boundary_y - 3.0 * gridfinity_box.DOVETAIL_BOOLEAN_OVERLAP_MM,
                60.3,
            )
        )
        self.assertTrue(self.is_inside(box, 0.0, bounds.min.Y + 2.3, 60.3))
        self.assertFalse(self.is_inside(box, 0.0, bounds.min.Y + 2.5, 60.3))
        self.assertTrue(self.is_inside(box, 0.0, bounds.min.Y + 0.62, 60.5))
        self.assertFalse(self.is_inside(box, 0.0, bounds.min.Y + 0.65, 60.5))
        self.assertTrue(self.is_inside(box, bounds.min.X + 0.5, bounds.min.Y + 2.3, 60.5))
        self.assertTrue(self.is_inside(box, bounds.min.X + 0.8, bounds.min.Y + 2.3, 60.5))
        self.assertFalse(self.is_inside(box, bounds.min.X + 1.0, bounds.min.Y + 1.0, 60.5))
        self.assertTrue(self.is_inside(box, bounds.min.X + 1.5, bounds.min.Y + 1.5, 60.5))
        self.assertTrue(self.is_inside(box, bounds.min.X + 1.5, bounds.max.Y - 1.5, 60.5))
        self.assertTrue(self.is_inside(box, bounds.max.X - 1.0, 0.0, 60.3))
        self.assertFalse(self.is_inside(box, bounds.max.X - 1.0, 0.0, 60.5))
        self.assertFalse(self.is_inside(box, bounds.max.X - 0.5, bounds.min.Y + 2.3, 60.5))

    def test_wrap_matches_reference_trough_shelf_and_volume(self) -> None:
        bounds = self.wrap_box.bounding_box()
        inner_minimum = bounds.min.X + gridfinity_box.DOVETAIL_MINIMUM_WALL_MM
        left_spring = inner_minimum + gridfinity_box.DOVETAIL_WRAP_LEFT_LEDGE_MM
        center = left_spring + gridfinity_box.DOVETAIL_WRAP_RADIUS_MM
        shelf_x = center + gridfinity_box.DOVETAIL_WRAP_RADIUS_MM + 5.0
        shelf_top = bounds.max.Z - gridfinity_box.DOVETAIL_INTERIOR_CEILING_DROP_MM

        self.assertTrue(self.is_inside(self.wrap_box, center, 0.0, 7.39))
        self.assertFalse(self.is_inside(self.wrap_box, center, 0.0, 7.41))
        self.assertTrue(self.is_inside(self.wrap_box, left_spring - 0.1, 0.0, 34.0))
        self.assertFalse(self.is_inside(self.wrap_box, left_spring + 0.1, 0.0, 34.0))
        self.assertTrue(self.is_inside(self.wrap_box, shelf_x, 0.0, shelf_top - 0.01))
        self.assertFalse(self.is_inside(self.wrap_box, shelf_x, 0.0, shelf_top + 0.01))
        self.assertTrue(self.wrap_box.is_valid)
        self.assertEqual(len(self.wrap_box.solids()), 1)
        self.assertLess(
            abs(self.wrap_box.volume - 826010.950) / 826010.950,
            0.02,
        )

    def test_wrap_scales_for_narrow_box(self) -> None:
        result = gridfinity_box.build(
            unit_width=5,
            unit_depth=1,
            unit_height=3,
            auto_split=False,
            lid_style="wrap",
        )
        for part in result.values():
            self.assertTrue(part.is_valid)
            self.assertEqual(len(part.solids()), 1)

    def test_one_unit_wrap_box_has_documented_usable_cavity(self) -> None:
        result = gridfinity_box.build(
            unit_width=1,
            unit_depth=1,
            unit_height=1,
            auto_split=False,
            lid_style="wrap",
        )
        box = next(part for name, part in result.items() if name.endswith("_box"))
        box_bounds = box.bounding_box()
        usable_cavity_height = (
            box_bounds.max.Z
            - gridfinity_box.DOVETAIL_INTERIOR_CEILING_DROP_MM
            - gridfinity_box.DOVETAIL_INTERIOR_FLOOR_Z
        )

        self.assertAlmostEqual(
            usable_cavity_height,
            gridfinity_box.DOVETAIL_MINIMUM_USABLE_CAVITY_MM,
            places=6,
        )
        self.assertGreaterEqual(
            usable_cavity_height + gridfinity_box.POSITION_TOLERANCE_MM,
            1.2,
        )
        self.assertTrue(box.is_valid)
        self.assertEqual(len(box.solids()), 1)

    @staticmethod
    def build_wrap_feature_box(**feature_parameters):
        result = gridfinity_box.build(
            unit_width=2,
            unit_depth=3,
            unit_height=4,
            auto_split=False,
            lid_style="wrap",
            **feature_parameters,
        )
        return next(part for name, part in result.items() if name.endswith("_box"))

    def test_wrap_visible_full_and_partial_dividers_change_geometry(self) -> None:
        divider_parameters = (
            {"horizontal_dividers": "1.5"},
            {"vertical_dividers": "0.5"},
            {"horizontal_dividers": "1.5@0-0.5"},
        )
        for parameters in divider_parameters:
            with self.subTest(parameters=parameters):
                divider_box = self.build_wrap_feature_box(**parameters)
                self.assertNotAlmostEqual(self.feature_plain_box.volume, divider_box.volume)
                self.assertTrue(divider_box.is_valid)
                self.assertEqual(len(divider_box.solids()), 1)

    def test_wrap_rejects_full_and_partial_dividers_embedded_in_shelf(self) -> None:
        divider_parameters = (
            {"vertical_dividers": "1"},
            {"horizontal_dividers": "1.5@1-2"},
        )
        for parameters in divider_parameters:
            with self.subTest(parameters=parameters):
                with self.assertRaisesRegex(ValueError, "fully embedded in the raised shelf"):
                    self.build_wrap_feature_box(**parameters)

    def test_width_sliding_wrap_validates_divider_visibility(self) -> None:
        common_parameters = {
            "unit_width": 3,
            "unit_depth": 2,
            "unit_height": 4,
            "auto_split": False,
            "lid_style": "wrap",
        }
        plain_result = gridfinity_box.build(**common_parameters)
        visible_result = gridfinity_box.build(
            **common_parameters,
            vertical_dividers="1.5",
        )
        plain_box = next(part for name, part in plain_result.items() if name.endswith("_box"))
        visible_box = next(part for name, part in visible_result.items() if name.endswith("_box"))
        self.assertNotAlmostEqual(plain_box.volume, visible_box.volume)
        self.assertTrue(visible_box.is_valid)
        self.assertEqual(len(visible_box.solids()), 1)

        with self.assertRaisesRegex(ValueError, "fully embedded in the raised shelf"):
            gridfinity_box.build(
                unit_width=3,
                unit_depth=2,
                unit_height=4,
                horizontal_dividers="1.5",
                auto_split=False,
                lid_style="wrap",
            )

    def test_wrap_scoop_only_changes_geometry(self) -> None:
        scoop_box = self.build_wrap_feature_box(scoops=True)

        self.assertNotAlmostEqual(self.feature_plain_box.volume, scoop_box.volume)
        self.assertTrue(scoop_box.is_valid)
        self.assertEqual(len(scoop_box.solids()), 1)

    def test_wrap_trough_raised_floor_only_changes_geometry(self) -> None:
        raised_floor_box = self.build_wrap_feature_box(raised_floors="0.5-1.0@0.5-1.0:2")

        self.assertNotAlmostEqual(self.feature_plain_box.volume, raised_floor_box.volume)
        self.assertTrue(raised_floor_box.is_valid)
        self.assertEqual(len(raised_floor_box.solids()), 1)

    def test_wrap_rejects_raised_floor_fully_embedded_in_shelf(self) -> None:
        with self.assertRaisesRegex(ValueError, "fully embedded in the wrap shelf"):
            self.build_wrap_feature_box(raised_floors="1.5-2@1-2:2")

    def test_wrap_rejects_floor_above_lid_ceiling(self) -> None:
        with self.assertRaisesRegex(ValueError, "dovetail lid ceiling"):
            self.build_wrap_feature_box(raised_floors="0-1@0-1:19")


class DovetailLidSplitTests(unittest.TestCase):
    def test_automatic_splits_use_matching_box_and_lid_suffixes(self) -> None:
        result = gridfinity_box.build(
            unit_width=2,
            unit_depth=8,
            unit_height=6,
            lid_style="wrap",
        )
        box_names = [name for name in result if "_box_" in name]
        lid_names = [name for name in result if "_lid_" in name]

        self.assertEqual(len(box_names), 2)
        self.assertEqual(len(lid_names), 2)
        self.assertEqual(
            [name.rsplit("_box_", 1)[1] for name in box_names],
            [name.rsplit("_lid_", 1)[1] for name in lid_names],
        )
        for part in result.values():
            bounding_box = part.bounding_box()
            self.assertTrue(part.is_valid)
            self.assertEqual(len(part.solids()), 1)
            self.assertTrue(
                gridfinity_box._tile_fits(
                    bounding_box.size.X,
                    bounding_box.size.Y,
                    240.0,
                    210.0,
                    True,
                )
            )

    def test_forced_split_names_both_part_kinds_stably(self) -> None:
        result = gridfinity_box.build(
            unit_width=2,
            unit_depth=4,
            unit_height=3,
            split_depth="2",
            auto_split=False,
            lid_style="ziplock",
        )

        self.assertEqual(len(result), 4)
        self.assertEqual(
            tuple(result),
            (
                "2x4x3u_split_depth_2u_dovetail_ziplock_box_depth_1_of_2",
                "2x4x3u_split_depth_2u_dovetail_ziplock_box_depth_2_of_2",
                "2x4x3u_split_depth_2u_dovetail_ziplock_lid_depth_1_of_2",
                "2x4x3u_split_depth_2u_dovetail_ziplock_lid_depth_2_of_2",
            ),
        )

    def test_asymmetric_lid_and_box_split_planes_align(self) -> None:
        result = gridfinity_box.build(
            unit_width=2,
            unit_depth=4,
            unit_height=2,
            split_depth="1",
            auto_split=False,
            lid_style="ziplock",
        )
        first_box = next(
            part for name, part in result.items() if name.endswith("_box_depth_1_of_2")
        )
        second_box = next(
            part for name, part in result.items() if name.endswith("_box_depth_2_of_2")
        )
        first_lid = next(
            part for name, part in result.items() if name.endswith("_lid_depth_1_of_2")
        )
        second_lid = next(
            part for name, part in result.items() if name.endswith("_lid_depth_2_of_2")
        )

        self.assertAlmostEqual(
            first_box.bounding_box().max.Y,
            first_lid.bounding_box().max.Y,
            places=6,
        )
        self.assertAlmostEqual(
            second_box.bounding_box().min.Y,
            second_lid.bounding_box().min.Y,
            places=6,
        )

    def test_split_bars_keep_three_lid_sections_connected(self) -> None:
        result = gridfinity_box.build(
            unit_width=2,
            unit_depth=9,
            unit_height=2,
            split_depth="3,6",
            auto_split=False,
            lid_style="wrap",
        )
        lid_parts = [part for name, part in result.items() if "_lid_" in name]

        self.assertEqual(len(lid_parts), 3)
        for lid_part in lid_parts:
            self.assertTrue(lid_part.is_valid)
            self.assertEqual(len(lid_part.solids()), 1)

    def test_split_bars_keep_two_axis_lid_tiles_connected(self) -> None:
        result = gridfinity_box.build(
            unit_width=3,
            unit_depth=3,
            unit_height=2,
            split_width_u="1,2",
            split_depth="1,2",
            auto_split=False,
            lid_style="ziplock",
        )
        lid_parts = [part for name, part in result.items() if "_lid_" in name]

        self.assertEqual(len(lid_parts), 9)
        for lid_part in lid_parts:
            self.assertTrue(lid_part.is_valid)
            self.assertEqual(len(lid_part.solids()), 1)

    def test_lid_splitter_returns_exact_clipped_parts(self) -> None:
        lid = Pos(0.0, 0.0, 1.2) * Box(83.0, 167.0, 2.4)
        parts = gridfinity_box._split_rendered_lid(
            lid,
            reference_bounding_box=lid.bounding_box(),
            split_width_positions_u=(),
            split_depth_positions_u=(2.0,),
            unit_width=2,
            unit_depth=4,
        )

        self.assertEqual(len(parts), 2)
        self.assertAlmostEqual(
            sum(part.volume for part in parts.values()),
            lid.volume,
            places=6,
        )


if __name__ == "__main__":
    unittest.main()
