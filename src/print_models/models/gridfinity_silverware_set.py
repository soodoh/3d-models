"""Split lipless Gridfinity modules for a Cambridge Beacon place setting and steak knives."""

from __future__ import annotations

from collections.abc import Sequence
from math import cos, pi, sin
from typing import TYPE_CHECKING

from print_models.models.gridfinity_box import _split_rendered_part

if TYPE_CHECKING:
    from build123d import Part

NAME = "gridfinity_silverware_set"
CAD_LIBRARY = "build123d"
DESCRIPTION = (
    "Split fitted lipless Gridfinity modules for eight Cambridge Beacon salad forks, dinner forks, "
    "teaspoons, dinner spoons, dinner knives, and full-profile steak knives."
)
PARAMETERS = {
    "unit_depth": 6,
    "unit_height": 6,
    "fork_unit_width": 2,
    "spoon_unit_width": 2,
    "knife_unit_width": 2,
    "steak_knife_unit_width": 4,
    "split_depth_u": 3.0,
    "large_fork_width_mm": 25.0,
    "large_fork_length_mm": 208.0,
    "large_fork_stack_height_mm": 24.0,
    "large_fork_handle_bottom_width_mm": 10.0,
    "large_fork_handle_narrow_width_mm": 7.0,
    "small_fork_width_mm": 23.0,
    "small_fork_length_mm": 180.0,
    "small_fork_stack_height_mm": 22.0,
    "small_fork_handle_bottom_width_mm": 9.0,
    "small_fork_handle_narrow_width_mm": 7.0,
    "small_spoon_width_mm": 36.0,
    "small_spoon_length_mm": 175.0,
    "small_spoon_stack_height_mm": 23.0,
    "large_spoon_width_mm": 41.0,
    "large_spoon_length_mm": 201.0,
    "large_spoon_stack_height_mm": 24.0,
    "spoon_handle_bottom_width_mm": 10.0,
    "spoon_handle_narrow_width_mm": 7.0,
    "knife_count": 8,
    "knife_length_mm": 236.0,
    "knife_handle_length_mm": 125.0,
    "knife_blade_length_mm": 111.0,
    "knife_blade_width_mm": 19.0,
    "knife_blade_thickness_mm": 2.0,
    "knife_blade_transition_length_mm": 10.0,
    "knife_blade_transition_extra_width_mm": 1.0,
    "knife_handle_width_mm": 14.0,
    "knife_handle_thickness_mm": 7.5,
    "steak_knife_count": 8,
    "steak_knife_length_mm": 222.0,
    "steak_knife_handle_length_mm": 106.0,
    "steak_knife_blade_length_mm": 116.0,
    "steak_knife_blade_width_mm": 17.6,
    "steak_knife_blade_thickness_mm": 1.0,
    "steak_knife_handle_top_width_mm": 24.0,
    "steak_knife_handle_narrow_width_mm": 16.5,
    "steak_knife_handle_main_width_mm": 21.0,
    "steak_knife_handle_bottom_width_mm": 27.5,
    "steak_knife_handle_thickness_mm": 15.2,
    "steak_knife_handle_neck_thickness_mm": 11.0,
    "steak_knife_handle_tip_thickness_mm": 6.0,
    "steak_knife_handle_cap_length_mm": 11.0,
    "steak_knife_handle_cap_peak_offset_mm": 5.0,
    "steak_knife_handle_neck_length_mm": 22.0,
    "steak_knife_handle_edge_bulb_length_mm": 18.0,
    "steak_knife_handle_edge_bulb_peak_offset_mm": 9.0,
    "steak_knife_handle_edge_bulb_flat_length_mm": 12.0,
    "steak_knife_slot_middle_extension_mm": 4.0,
    "fit_clearance_mm": 1.0,
    "vertical_clearance_mm": 1.0,
    "knife_slot_clearance_mm": 0.5,
    "cavity_gap_mm": 4.0,
    "knife_rib_mm": 1.2,
    "knife_handle_lift_angle_degrees": 3.0,
    "utensil_handle_extension_mm": 4.0,
    "utensil_grab_bay_length_mm": 40.0,
    "utensil_grab_bay_center_y_mm": -42.0,
    "utensil_lead_in_mm": 2.0,
    "utensil_lead_in_depth_mm": 8.0,
    "utensil_handle_lift_mm": 4.0,
    "wall_thickness_mm": 1.0,
}
PRINT_NOTES = (
    "The fork and spoon modules store each group of eight in fitted silhouette pockets with a "
    "2 mm floor, tapered lead-ins, lifted handles, and a shared wall-to-wall grab bay. The dinner "
    "knife module stores eight knives side by side, blade-edge down, in stepped slots. Its blade "
    "cutouts taper over the first 10 mm beyond each handle, starting 1 mm wider than the regular "
    "blade slots. The 4U steak-knife module adds eight individually fitted edge-down slots traced "
    "from calibrated "
    "broadside and edge-on photos. Its 222 mm profiles use the measured 106 mm handle and 116 mm "
    "blade, including the 27.5/21/16.5/24 mm broadside transitions. The annotated edge profile "
    "uses a 15.2 mm main handle, a smooth transition through an 11 mm waist, and an 18 mm upper "
    "edge bulb with approximately 16 mm width and 12 mm long parallel sides before it curves "
    "inward to the 6 mm blade entry. Both knife modules add 0.5 mm clearance per slot side "
    "and tilt the handles upward by 3 degrees for pickup. The steak-knife slots span the usable "
    "width evenly, with the outer slots against the left and right deck margins. Each 6U module is "
    "split at 3U into front and back STL parts; place matching pairs together on adjacent "
    "Gridfinity cells and print with the bases down. All modules omit the stacking lip and trim "
    "the side walls flush with the cutout infill."
)

GRIDFINITY_HEIGHT_UNIT_MM = 7.0
STACKING_LIP_ENABLED = False
MINIMUM_CAVITY_FLOOR_MM = 2.0
MINIMUM_DECK_RING_MM = 2.0
BOOLEAN_OVERLAP_MM = 0.2
STEAK_KNIFE_MIDDLE_EXTENSION_START_MM = 22.0
SPOON_CAVITY_OFFSETS_MM = ((-18.0, -20.0), (17.0, 20.0))
SPOON_CAP_START_FRACTION = 0.90
SPOON_CAP_ARC_INTERVALS = 8

# Eating-end width ratios traced from the official overhead product image. Physical handle
# measurements supplied by the owner set the handle portion of each final profile.
_FORK_HEAD_WIDTH_PROFILE = (
    (0.70, 0.88),
    (0.75, 1.00),
    (0.82, 0.98),
    (0.90, 0.91),
    (0.98, 0.82),
    (1.00, 0.80),
)
_SPOON_BOWL_WIDTH_PROFILE = (
    (0.70, 0.36),
    (0.75, 0.81),
    (0.80, 0.97),
    (0.85, 1.00),
    (0.90, 0.95),
    (0.95, 0.78),
    (0.98, 0.55),
    (1.00, 0.00),
)


def _handled_utensil_width_profile(
    *,
    max_width_mm: float,
    bottom_handle_width_mm: float,
    narrow_handle_width_mm: float,
    eating_end_profile: Sequence[tuple[float, float]],
) -> tuple[tuple[float, float], ...]:
    """Return a profile with handle widths fixed in physical millimeters."""
    handle_width_span_mm = bottom_handle_width_mm - narrow_handle_width_mm
    handle_widths_mm = (
        (0.00, bottom_handle_width_mm),
        (0.02, bottom_handle_width_mm),
        (0.10, bottom_handle_width_mm - 0.10 * handle_width_span_mm),
        (0.30, bottom_handle_width_mm - 0.33 * handle_width_span_mm),
        (0.50, bottom_handle_width_mm - 0.67 * handle_width_span_mm),
        (0.65, narrow_handle_width_mm),
    )
    return (
        *(
            (length_fraction, width_mm / max_width_mm)
            for length_fraction, width_mm in handle_widths_mm
        ),
        *eating_end_profile,
    )


def _fork_width_profile(
    *, max_width_mm: float, bottom_handle_width_mm: float, narrow_handle_width_mm: float
) -> tuple[tuple[float, float], ...]:
    """Return a fork-head-scaled profile with measured handle widths."""
    return _handled_utensil_width_profile(
        max_width_mm=max_width_mm,
        bottom_handle_width_mm=bottom_handle_width_mm,
        narrow_handle_width_mm=narrow_handle_width_mm,
        eating_end_profile=_FORK_HEAD_WIDTH_PROFILE,
    )


def _spoon_width_profile(
    *, max_width_mm: float, bottom_handle_width_mm: float, narrow_handle_width_mm: float
) -> tuple[tuple[float, float], ...]:
    """Return a bowl-scaled profile with measured handle widths."""
    return _handled_utensil_width_profile(
        max_width_mm=max_width_mm,
        bottom_handle_width_mm=bottom_handle_width_mm,
        narrow_handle_width_mm=narrow_handle_width_mm,
        eating_end_profile=_SPOON_BOWL_WIDTH_PROFILE,
    )


def _monotonic_profile_samples(
    width_profile: Sequence[tuple[float, float]], *, samples_per_interval: int = 8
) -> tuple[tuple[float, float], ...]:
    """Sample a shape-preserving cubic profile without spline width undershoot."""
    fractions = tuple(point[0] for point in width_profile)
    widths = tuple(point[1] for point in width_profile)
    intervals = tuple(
        fractions[index + 1] - fractions[index] for index in range(len(fractions) - 1)
    )
    secants = tuple(
        (widths[index + 1] - widths[index]) / intervals[index] for index in range(len(intervals))
    )

    slopes = [_profile_endpoint_slope(intervals[0], intervals[1], secants[0], secants[1])]
    for index in range(1, len(fractions) - 1):
        previous_secant = secants[index - 1]
        next_secant = secants[index]
        if previous_secant * next_secant <= 0.0:
            slopes.append(0.0)
            continue
        previous_weight = 2.0 * intervals[index] + intervals[index - 1]
        next_weight = intervals[index] + 2.0 * intervals[index - 1]
        slopes.append(
            (previous_weight + next_weight)
            / (previous_weight / previous_secant + next_weight / next_secant)
        )
    slopes.append(_profile_endpoint_slope(intervals[-1], intervals[-2], secants[-1], secants[-2]))

    samples = []
    for index, interval in enumerate(intervals):
        for sample_index in range(samples_per_interval):
            parameter = sample_index / samples_per_interval
            parameter_squared = parameter * parameter
            parameter_cubed = parameter_squared * parameter
            width = (
                (2.0 * parameter_cubed - 3.0 * parameter_squared + 1.0) * widths[index]
                + (parameter_cubed - 2.0 * parameter_squared + parameter) * interval * slopes[index]
                + (-2.0 * parameter_cubed + 3.0 * parameter_squared) * widths[index + 1]
                + (parameter_cubed - parameter_squared) * interval * slopes[index + 1]
            )
            samples.append((fractions[index] + parameter * interval, width))
    samples.append(width_profile[-1])
    return tuple(samples)


def _profile_endpoint_slope(
    endpoint_interval: float,
    adjacent_interval: float,
    endpoint_secant: float,
    adjacent_secant: float,
) -> float:
    """Return a shape-preserving endpoint slope for a monotonic cubic profile."""
    slope = (
        (2.0 * endpoint_interval + adjacent_interval) * endpoint_secant
        - endpoint_interval * adjacent_secant
    ) / (endpoint_interval + adjacent_interval)
    if slope * endpoint_secant <= 0.0:
        return 0.0
    if endpoint_secant * adjacent_secant < 0.0 and abs(slope) > abs(3.0 * endpoint_secant):
        return 3.0 * endpoint_secant
    return slope


def build(
    unit_depth: int = 6,
    unit_height: int = 6,
    fork_unit_width: int = 2,
    spoon_unit_width: int = 2,
    knife_unit_width: int = 2,
    steak_knife_unit_width: int = 4,
    split_depth_u: float = 3.0,
    large_fork_width_mm: float = 25.0,
    large_fork_length_mm: float = 208.0,
    large_fork_stack_height_mm: float = 24.0,
    large_fork_handle_bottom_width_mm: float = 10.0,
    large_fork_handle_narrow_width_mm: float = 7.0,
    small_fork_width_mm: float = 23.0,
    small_fork_length_mm: float = 180.0,
    small_fork_stack_height_mm: float = 22.0,
    small_fork_handle_bottom_width_mm: float = 9.0,
    small_fork_handle_narrow_width_mm: float = 7.0,
    small_spoon_width_mm: float = 36.0,
    small_spoon_length_mm: float = 175.0,
    small_spoon_stack_height_mm: float = 23.0,
    large_spoon_width_mm: float = 41.0,
    large_spoon_length_mm: float = 201.0,
    large_spoon_stack_height_mm: float = 24.0,
    spoon_handle_bottom_width_mm: float = 10.0,
    spoon_handle_narrow_width_mm: float = 7.0,
    knife_count: int = 8,
    knife_length_mm: float = 236.0,
    knife_handle_length_mm: float = 125.0,
    knife_blade_length_mm: float = 111.0,
    knife_blade_width_mm: float = 19.0,
    knife_blade_thickness_mm: float = 2.0,
    knife_blade_transition_length_mm: float = 10.0,
    knife_blade_transition_extra_width_mm: float = 1.0,
    knife_handle_width_mm: float = 14.0,
    knife_handle_thickness_mm: float = 7.5,
    steak_knife_count: int = 8,
    steak_knife_length_mm: float = 222.0,
    steak_knife_handle_length_mm: float = 106.0,
    steak_knife_blade_length_mm: float = 116.0,
    steak_knife_blade_width_mm: float = 17.6,
    steak_knife_blade_thickness_mm: float = 1.0,
    steak_knife_handle_top_width_mm: float = 24.0,
    steak_knife_handle_narrow_width_mm: float = 16.5,
    steak_knife_handle_main_width_mm: float = 21.0,
    steak_knife_handle_bottom_width_mm: float = 27.5,
    steak_knife_handle_thickness_mm: float = 15.2,
    steak_knife_handle_neck_thickness_mm: float = 11.0,
    steak_knife_handle_tip_thickness_mm: float = 6.0,
    steak_knife_handle_cap_length_mm: float = 11.0,
    steak_knife_handle_cap_peak_offset_mm: float = 5.0,
    steak_knife_handle_neck_length_mm: float = 22.0,
    steak_knife_handle_edge_bulb_length_mm: float = 18.0,
    steak_knife_handle_edge_bulb_peak_offset_mm: float = 9.0,
    steak_knife_handle_edge_bulb_flat_length_mm: float = 12.0,
    steak_knife_slot_middle_extension_mm: float = 4.0,
    fit_clearance_mm: float = 1.0,
    vertical_clearance_mm: float = 1.0,
    knife_slot_clearance_mm: float = 0.5,
    cavity_gap_mm: float = 4.0,
    knife_rib_mm: float = 1.2,
    knife_handle_lift_angle_degrees: float = 3.0,
    utensil_handle_extension_mm: float = 4.0,
    utensil_grab_bay_length_mm: float = 40.0,
    utensil_grab_bay_center_y_mm: float = -42.0,
    utensil_lead_in_mm: float = 2.0,
    utensil_lead_in_depth_mm: float = 8.0,
    utensil_handle_lift_mm: float = 4.0,
    wall_thickness_mm: float = 1.0,
):
    """Build four fitted modules and return their eight print-bed-safe halves."""
    _validate_parameters(
        unit_depth=unit_depth,
        unit_height=unit_height,
        fork_unit_width=fork_unit_width,
        spoon_unit_width=spoon_unit_width,
        knife_unit_width=knife_unit_width,
        steak_knife_unit_width=steak_knife_unit_width,
        split_depth_u=split_depth_u,
        large_fork_width_mm=large_fork_width_mm,
        large_fork_length_mm=large_fork_length_mm,
        large_fork_stack_height_mm=large_fork_stack_height_mm,
        large_fork_handle_bottom_width_mm=large_fork_handle_bottom_width_mm,
        large_fork_handle_narrow_width_mm=large_fork_handle_narrow_width_mm,
        small_fork_width_mm=small_fork_width_mm,
        small_fork_length_mm=small_fork_length_mm,
        small_fork_stack_height_mm=small_fork_stack_height_mm,
        small_fork_handle_bottom_width_mm=small_fork_handle_bottom_width_mm,
        small_fork_handle_narrow_width_mm=small_fork_handle_narrow_width_mm,
        small_spoon_width_mm=small_spoon_width_mm,
        small_spoon_length_mm=small_spoon_length_mm,
        small_spoon_stack_height_mm=small_spoon_stack_height_mm,
        large_spoon_width_mm=large_spoon_width_mm,
        large_spoon_length_mm=large_spoon_length_mm,
        large_spoon_stack_height_mm=large_spoon_stack_height_mm,
        spoon_handle_bottom_width_mm=spoon_handle_bottom_width_mm,
        spoon_handle_narrow_width_mm=spoon_handle_narrow_width_mm,
        knife_count=knife_count,
        knife_length_mm=knife_length_mm,
        knife_handle_length_mm=knife_handle_length_mm,
        knife_blade_length_mm=knife_blade_length_mm,
        knife_blade_width_mm=knife_blade_width_mm,
        knife_blade_thickness_mm=knife_blade_thickness_mm,
        knife_blade_transition_length_mm=knife_blade_transition_length_mm,
        knife_blade_transition_extra_width_mm=knife_blade_transition_extra_width_mm,
        knife_handle_width_mm=knife_handle_width_mm,
        knife_handle_thickness_mm=knife_handle_thickness_mm,
        steak_knife_count=steak_knife_count,
        steak_knife_length_mm=steak_knife_length_mm,
        steak_knife_handle_length_mm=steak_knife_handle_length_mm,
        steak_knife_blade_length_mm=steak_knife_blade_length_mm,
        steak_knife_blade_width_mm=steak_knife_blade_width_mm,
        steak_knife_blade_thickness_mm=steak_knife_blade_thickness_mm,
        steak_knife_handle_top_width_mm=steak_knife_handle_top_width_mm,
        steak_knife_handle_narrow_width_mm=steak_knife_handle_narrow_width_mm,
        steak_knife_handle_main_width_mm=steak_knife_handle_main_width_mm,
        steak_knife_handle_bottom_width_mm=steak_knife_handle_bottom_width_mm,
        steak_knife_handle_thickness_mm=steak_knife_handle_thickness_mm,
        steak_knife_handle_neck_thickness_mm=steak_knife_handle_neck_thickness_mm,
        steak_knife_handle_tip_thickness_mm=steak_knife_handle_tip_thickness_mm,
        steak_knife_handle_cap_length_mm=steak_knife_handle_cap_length_mm,
        steak_knife_handle_cap_peak_offset_mm=steak_knife_handle_cap_peak_offset_mm,
        steak_knife_handle_neck_length_mm=steak_knife_handle_neck_length_mm,
        steak_knife_handle_edge_bulb_length_mm=steak_knife_handle_edge_bulb_length_mm,
        steak_knife_handle_edge_bulb_peak_offset_mm=steak_knife_handle_edge_bulb_peak_offset_mm,
        steak_knife_handle_edge_bulb_flat_length_mm=steak_knife_handle_edge_bulb_flat_length_mm,
        steak_knife_slot_middle_extension_mm=steak_knife_slot_middle_extension_mm,
        fit_clearance_mm=fit_clearance_mm,
        vertical_clearance_mm=vertical_clearance_mm,
        knife_slot_clearance_mm=knife_slot_clearance_mm,
        cavity_gap_mm=cavity_gap_mm,
        knife_rib_mm=knife_rib_mm,
        knife_handle_lift_angle_degrees=knife_handle_lift_angle_degrees,
        utensil_handle_extension_mm=utensil_handle_extension_mm,
        utensil_grab_bay_length_mm=utensil_grab_bay_length_mm,
        utensil_grab_bay_center_y_mm=utensil_grab_bay_center_y_mm,
        utensil_lead_in_mm=utensil_lead_in_mm,
        utensil_lead_in_depth_mm=utensil_lead_in_depth_mm,
        utensil_handle_lift_mm=utensil_handle_lift_mm,
        wall_thickness_mm=wall_thickness_mm,
    )

    fork_module = _build_stacked_utensil_module(
        unit_width=fork_unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        utensil_specs=(
            (
                small_fork_width_mm,
                small_fork_length_mm,
                small_fork_stack_height_mm,
                _fork_width_profile(
                    max_width_mm=small_fork_width_mm,
                    bottom_handle_width_mm=small_fork_handle_bottom_width_mm,
                    narrow_handle_width_mm=small_fork_handle_narrow_width_mm,
                ),
            ),
            (
                large_fork_width_mm,
                large_fork_length_mm,
                large_fork_stack_height_mm,
                _fork_width_profile(
                    max_width_mm=large_fork_width_mm,
                    bottom_handle_width_mm=large_fork_handle_bottom_width_mm,
                    narrow_handle_width_mm=large_fork_handle_narrow_width_mm,
                ),
            ),
        ),
        fit_clearance_mm=fit_clearance_mm,
        vertical_clearance_mm=vertical_clearance_mm,
        cavity_gap_mm=cavity_gap_mm,
        handle_extension_mm=utensil_handle_extension_mm,
        grab_bay_length_mm=utensil_grab_bay_length_mm,
        grab_bay_center_y_mm=utensil_grab_bay_center_y_mm,
        lead_in_mm=utensil_lead_in_mm,
        lead_in_depth_mm=utensil_lead_in_depth_mm,
        handle_lift_mm=utensil_handle_lift_mm,
        wall_thickness_mm=wall_thickness_mm,
    )
    spoon_module = _build_stacked_utensil_module(
        unit_width=spoon_unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        utensil_specs=(
            (
                small_spoon_width_mm,
                small_spoon_length_mm,
                small_spoon_stack_height_mm,
                _spoon_width_profile(
                    max_width_mm=small_spoon_width_mm,
                    bottom_handle_width_mm=spoon_handle_bottom_width_mm,
                    narrow_handle_width_mm=spoon_handle_narrow_width_mm,
                ),
            ),
            (
                large_spoon_width_mm,
                large_spoon_length_mm,
                large_spoon_stack_height_mm,
                _spoon_width_profile(
                    max_width_mm=large_spoon_width_mm,
                    bottom_handle_width_mm=spoon_handle_bottom_width_mm,
                    narrow_handle_width_mm=spoon_handle_narrow_width_mm,
                ),
            ),
        ),
        fit_clearance_mm=fit_clearance_mm,
        vertical_clearance_mm=vertical_clearance_mm,
        cavity_gap_mm=cavity_gap_mm,
        handle_extension_mm=utensil_handle_extension_mm,
        grab_bay_length_mm=utensil_grab_bay_length_mm,
        grab_bay_center_y_mm=utensil_grab_bay_center_y_mm,
        lead_in_mm=utensil_lead_in_mm,
        lead_in_depth_mm=utensil_lead_in_depth_mm,
        handle_lift_mm=utensil_handle_lift_mm,
        cavity_offsets_mm=SPOON_CAVITY_OFFSETS_MM,
        wall_thickness_mm=wall_thickness_mm,
    )
    knife_module = _build_knife_module(
        unit_width=knife_unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        knife_count=knife_count,
        knife_length_mm=knife_length_mm,
        knife_handle_length_mm=knife_handle_length_mm,
        knife_blade_length_mm=knife_blade_length_mm,
        knife_blade_width_mm=knife_blade_width_mm,
        knife_blade_thickness_mm=knife_blade_thickness_mm,
        knife_handle_width_mm=knife_handle_width_mm,
        knife_handle_thickness_mm=knife_handle_thickness_mm,
        vertical_clearance_mm=vertical_clearance_mm,
        knife_slot_clearance_mm=knife_slot_clearance_mm,
        knife_rib_mm=knife_rib_mm,
        knife_handle_lift_angle_degrees=knife_handle_lift_angle_degrees,
        wall_thickness_mm=wall_thickness_mm,
        blade_transition_length_mm=knife_blade_transition_length_mm,
        blade_transition_extra_width_mm=knife_blade_transition_extra_width_mm,
    )
    steak_knife_physical_profile = _steak_knife_section_profile(
        knife_length_mm=steak_knife_length_mm,
        handle_length_mm=steak_knife_handle_length_mm,
        blade_length_mm=steak_knife_blade_length_mm,
        blade_width_mm=steak_knife_blade_width_mm,
        blade_thickness_mm=steak_knife_blade_thickness_mm,
        handle_top_width_mm=steak_knife_handle_top_width_mm,
        handle_narrow_width_mm=steak_knife_handle_narrow_width_mm,
        handle_main_width_mm=steak_knife_handle_main_width_mm,
        handle_bottom_width_mm=steak_knife_handle_bottom_width_mm,
        handle_thickness_mm=steak_knife_handle_thickness_mm,
        handle_neck_thickness_mm=steak_knife_handle_neck_thickness_mm,
        handle_tip_thickness_mm=steak_knife_handle_tip_thickness_mm,
        handle_cap_length_mm=steak_knife_handle_cap_length_mm,
        handle_cap_peak_offset_mm=steak_knife_handle_cap_peak_offset_mm,
        handle_neck_length_mm=steak_knife_handle_neck_length_mm,
        handle_edge_bulb_length_mm=steak_knife_handle_edge_bulb_length_mm,
        handle_edge_bulb_peak_offset_mm=steak_knife_handle_edge_bulb_peak_offset_mm,
        handle_edge_bulb_flat_length_mm=steak_knife_handle_edge_bulb_flat_length_mm,
    )
    steak_knife_slot_profile = _extend_steak_knife_profile_middle(
        steak_knife_physical_profile,
        extension_mm=steak_knife_slot_middle_extension_mm,
    )
    steak_knife_module = _build_knife_module(
        unit_width=steak_knife_unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        knife_count=steak_knife_count,
        knife_length_mm=steak_knife_length_mm + steak_knife_slot_middle_extension_mm,
        knife_handle_length_mm=(
            steak_knife_handle_length_mm + steak_knife_slot_middle_extension_mm
        ),
        knife_blade_length_mm=steak_knife_blade_length_mm,
        knife_blade_width_mm=steak_knife_blade_width_mm,
        knife_blade_thickness_mm=steak_knife_blade_thickness_mm,
        knife_handle_width_mm=steak_knife_handle_bottom_width_mm,
        knife_handle_thickness_mm=steak_knife_handle_thickness_mm,
        vertical_clearance_mm=vertical_clearance_mm,
        knife_slot_clearance_mm=knife_slot_clearance_mm,
        knife_rib_mm=knife_rib_mm,
        knife_handle_lift_angle_degrees=knife_handle_lift_angle_degrees,
        wall_thickness_mm=wall_thickness_mm,
        section_profile=steak_knife_slot_profile,
        spread_slots_across_width=True,
    )

    parts = {}
    parts.update(
        _split_module(
            "fork_module",
            fork_module,
            unit_width=fork_unit_width,
            unit_depth=unit_depth,
            split_depth_u=split_depth_u,
        )
    )
    parts.update(
        _split_module(
            "spoon_module",
            spoon_module,
            unit_width=spoon_unit_width,
            unit_depth=unit_depth,
            split_depth_u=split_depth_u,
        )
    )
    parts.update(
        _split_module(
            "knife_module",
            knife_module,
            unit_width=knife_unit_width,
            unit_depth=unit_depth,
            split_depth_u=split_depth_u,
        )
    )
    parts.update(
        _split_module(
            "steak_knife_module",
            steak_knife_module,
            unit_width=steak_knife_unit_width,
            unit_depth=unit_depth,
            split_depth_u=split_depth_u,
        )
    )
    return parts


def _build_stacked_utensil_module(
    *,
    unit_width: int,
    unit_depth: int,
    unit_height: int,
    utensil_specs: Sequence[tuple[float, float, float, tuple[tuple[float, float], ...]]],
    fit_clearance_mm: float,
    vertical_clearance_mm: float,
    cavity_gap_mm: float,
    handle_extension_mm: float,
    grab_bay_length_mm: float,
    grab_bay_center_y_mm: float,
    lead_in_mm: float,
    lead_in_depth_mm: float,
    handle_lift_mm: float,
    wall_thickness_mm: float,
    cavity_offsets_mm: Sequence[tuple[float, float]] | None = None,
    stacking_lip_enabled: bool = STACKING_LIP_ENABLED,
):
    from print_models.gridfinity import BIN_FLOOR_Z, box_between

    box = _render_empty_module(
        unit_width=unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        wall_thickness_mm=wall_thickness_mm,
        stacking_lip_enabled=stacking_lip_enabled,
    )
    bounds = box.bounding_box()
    floor_top_z = BIN_FLOOR_Z
    deck_top_z = unit_height * GRIDFINITY_HEIGHT_UNIT_MM
    inner_x_min = bounds.min.X + wall_thickness_mm
    inner_x_max = bounds.max.X - wall_thickness_mm
    inner_y_min = bounds.min.Y + wall_thickness_mm
    inner_y_max = bounds.max.Y - wall_thickness_mm

    cleared_widths = tuple(spec[0] + 2.0 * fit_clearance_mm for spec in utensil_specs)
    if cavity_offsets_mm is None:
        cavity_centers = tuple(
            (center_x, 0.0) for center_x in _packed_centers(cleared_widths, gap_mm=cavity_gap_mm)
        )
        total_cavity_width = sum(cleared_widths) + cavity_gap_mm * (len(cleared_widths) - 1)
        if total_cavity_width + 2.0 * MINIMUM_DECK_RING_MM > inner_x_max - inner_x_min:
            raise ValueError(
                "The utensil cavities do not leave a safe deck ring in the selected width."
            )
    else:
        if len(cavity_offsets_mm) != len(utensil_specs):
            raise ValueError("cavity_offsets_mm must provide one center for each utensil cavity.")
        cavity_centers = tuple(cavity_offsets_mm)

    pocket_depth_mm = deck_top_z - floor_top_z - MINIMUM_CAVITY_FLOOR_MM
    pocket_bottom_z = deck_top_z - pocket_depth_mm
    cavities = []
    fitted_cavities = []
    for (center_x, center_y), (width_mm, length_mm, stack_height_mm, width_profile) in zip(
        cavity_centers, utensil_specs, strict=True
    ):
        _validate_cavity_floor(
            deck_top_z=deck_top_z,
            floor_top_z=floor_top_z,
            pocket_depth_mm=stack_height_mm + vertical_clearance_mm + handle_lift_mm,
        )
        fitted_cavity = _build_utensil_profile_cutter(
            center_x=center_x,
            center_y=center_y,
            bottom_z=pocket_bottom_z,
            top_z=deck_top_z + BOOLEAN_OVERLAP_MM,
            width_mm=width_mm,
            length_mm=length_mm,
            width_profile=width_profile,
            clearance_mm=fit_clearance_mm,
            handle_extension_mm=handle_extension_mm,
        )
        cavity = _build_utensil_cutter(
            center_x=center_x,
            center_y=center_y,
            bottom_z=pocket_bottom_z,
            top_z=deck_top_z + BOOLEAN_OVERLAP_MM,
            width_mm=width_mm,
            length_mm=length_mm,
            width_profile=width_profile,
            fit_clearance_mm=fit_clearance_mm,
            handle_extension_mm=handle_extension_mm,
            lead_in_mm=lead_in_mm,
            lead_in_depth_mm=lead_in_depth_mm,
            handle_lift_mm=handle_lift_mm,
        )
        fitted_bounds = fitted_cavity.bounding_box()
        if (
            fitted_bounds.min.X < inner_x_min + MINIMUM_DECK_RING_MM
            or fitted_bounds.max.X > inner_x_max - MINIMUM_DECK_RING_MM
            or fitted_bounds.min.Y < inner_y_min + MINIMUM_DECK_RING_MM
            or fitted_bounds.max.Y > inner_y_max - MINIMUM_DECK_RING_MM
        ):
            raise ValueError("A utensil cavity does not leave the required surrounding deck ring.")
        lead_in_bounds = cavity.bounding_box()
        if (
            lead_in_bounds.min.X < inner_x_min
            or lead_in_bounds.max.X > inner_x_max
            or lead_in_bounds.min.Y < inner_y_min
            or lead_in_bounds.max.Y > inner_y_max
        ):
            raise ValueError("A utensil lead-in intersects the module wall.")
        if any(
            fitted_cavity.distance_to(existing_cavity) < cavity_gap_mm
            for existing_cavity in fitted_cavities
        ):
            raise ValueError("The fitted utensil cavities do not leave the required gap.")
        fitted_cavities.append(fitted_cavity)
        cavities.append(cavity)

    grab_bay = _build_unified_grab_bay_cutter(
        center_y=grab_bay_center_y_mm,
        bottom_z=pocket_bottom_z,
        top_z=deck_top_z + BOOLEAN_OVERLAP_MM,
        width_mm=inner_x_max - inner_x_min,
        length_mm=grab_bay_length_mm,
        lead_in_mm=lead_in_mm,
        lead_in_depth_mm=lead_in_depth_mm,
        handle_lift_mm=handle_lift_mm,
    )
    grab_bay_bounds = grab_bay.bounding_box()
    if (
        grab_bay_bounds.min.X < inner_x_min - 1e-6
        or grab_bay_bounds.max.X > inner_x_max + 1e-6
        or grab_bay_bounds.min.Y < inner_y_min
        or grab_bay_bounds.max.Y > 0.0
    ):
        raise ValueError("The unified utensil grab bay must remain inside the lower module half.")
    if any(grab_bay.distance_to(cavity) > 1e-6 for cavity in fitted_cavities):
        raise ValueError("The unified utensil grab bay must intersect every utensil handle pocket.")

    fill = box_between(
        (inner_x_min, inner_x_max),
        (inner_y_min, inner_y_max),
        (floor_top_z - BOOLEAN_OVERLAP_MM, deck_top_z),
    )
    return box + fill - (grab_bay + cavities)


def _steak_knife_section_profile(
    *,
    knife_length_mm: float,
    handle_length_mm: float,
    blade_length_mm: float,
    blade_width_mm: float,
    blade_thickness_mm: float,
    handle_top_width_mm: float,
    handle_narrow_width_mm: float,
    handle_main_width_mm: float,
    handle_bottom_width_mm: float,
    handle_thickness_mm: float,
    handle_neck_thickness_mm: float,
    handle_tip_thickness_mm: float,
    handle_cap_length_mm: float,
    handle_cap_peak_offset_mm: float,
    handle_neck_length_mm: float,
    handle_edge_bulb_length_mm: float,
    handle_edge_bulb_peak_offset_mm: float,
    handle_edge_bulb_flat_length_mm: float,
) -> tuple[tuple[float, float, float], ...]:
    """Return independent edge and broadside curves fitted to the physical handle traces."""
    handle_transition_mm = min(BOOLEAN_OVERLAP_MM, handle_length_mm * 0.01)
    blade_start_mm = handle_length_mm
    handle_end_station_mm = handle_length_mm - handle_transition_mm
    cap_start_mm = handle_length_mm - handle_cap_length_mm
    cap_peak_mm = handle_length_mm - handle_cap_peak_offset_mm
    neck_start_mm = cap_start_mm - handle_neck_length_mm
    neck_midpoint_mm = (neck_start_mm + cap_start_mm) / 2.0
    lower_neck_curve_mm = neck_start_mm - 0.50 * handle_neck_length_mm
    pre_neck_curve_mm = neck_start_mm - 0.23 * handle_neck_length_mm
    narrow_broadside_mm = neck_start_mm + 0.64 * handle_neck_length_mm
    early_cap_mm = cap_start_mm + 0.35 * (cap_peak_mm - cap_start_mm)
    late_cap_mm = cap_start_mm + 0.70 * (cap_peak_mm - cap_start_mm)
    early_tip_mm = cap_peak_mm + 0.35 * (handle_end_station_mm - cap_peak_mm)
    late_tip_mm = cap_peak_mm + 0.70 * (handle_end_station_mm - cap_peak_mm)
    edge_bulb_start_mm = handle_length_mm - handle_edge_bulb_length_mm
    edge_bulb_peak_mm = handle_length_mm - handle_edge_bulb_peak_offset_mm
    edge_bulb_half_flat_mm = handle_edge_bulb_flat_length_mm / 2.0
    edge_plateau_start_mm = edge_bulb_peak_mm - edge_bulb_half_flat_mm
    edge_plateau_end_mm = edge_bulb_peak_mm + edge_bulb_half_flat_mm

    edge_controls = (
        (0.0, 0.2),
        (1.5, 0.42 * handle_thickness_mm),
        (3.0, 0.72 * handle_thickness_mm),
        (5.0, 0.94 * handle_thickness_mm),
        (7.0, handle_thickness_mm),
        (lower_neck_curve_mm, handle_thickness_mm),
        (pre_neck_curve_mm, 0.90 * handle_thickness_mm),
        (neck_start_mm, 0.84 * handle_thickness_mm),
        (neck_start_mm + 0.23 * handle_neck_length_mm, 1.06 * handle_neck_thickness_mm),
        (neck_midpoint_mm, handle_neck_thickness_mm),
        (edge_bulb_start_mm, 0.92 * handle_thickness_mm),
        (edge_plateau_start_mm, 1.04 * handle_thickness_mm),
        (edge_plateau_end_mm, 1.04 * handle_thickness_mm),
        (handle_end_station_mm, handle_tip_thickness_mm),
    )
    broadside_controls = (
        (0.0, 0.0),
        (3.0, 0.31 * handle_bottom_width_mm),
        (6.0, 0.69 * handle_bottom_width_mm),
        (9.0, 0.92 * handle_bottom_width_mm),
        (12.0, handle_bottom_width_mm),
        (
            18.0,
            handle_main_width_mm + 0.40 * (handle_bottom_width_mm - handle_main_width_mm),
        ),
        (22.0, handle_main_width_mm),
        (lower_neck_curve_mm, handle_main_width_mm),
        (pre_neck_curve_mm, 0.99 * handle_main_width_mm),
        (neck_start_mm, 0.97 * handle_main_width_mm),
        (neck_start_mm + 0.23 * handle_neck_length_mm, 0.90 * handle_main_width_mm),
        (neck_midpoint_mm, 1.03 * handle_narrow_width_mm),
        (narrow_broadside_mm, handle_narrow_width_mm),
        (neck_start_mm + 0.77 * handle_neck_length_mm, 1.02 * handle_narrow_width_mm),
        (cap_start_mm, 0.80 * handle_top_width_mm),
        (early_cap_mm, 0.89 * handle_top_width_mm),
        (late_cap_mm, 0.97 * handle_top_width_mm),
        (cap_peak_mm, handle_top_width_mm),
        (early_tip_mm, handle_top_width_mm),
        (late_tip_mm, handle_top_width_mm),
        (handle_end_station_mm, handle_top_width_mm),
    )
    handle_distances = tuple(
        sorted({distance_mm for distance_mm, _ in (*edge_controls, *broadside_controls)})
    )
    handle_sections = tuple(
        (
            distance_mm,
            _interpolate_profile_value(edge_controls, distance_mm),
            _interpolate_profile_value(broadside_controls, distance_mm),
        )
        for distance_mm in handle_distances
    )
    return (
        *handle_sections,
        (blade_start_mm, blade_thickness_mm, blade_width_mm),
        (blade_start_mm + 0.22 * blade_length_mm, blade_thickness_mm, blade_width_mm),
        (blade_start_mm + 0.46 * blade_length_mm, blade_thickness_mm, 0.97 * blade_width_mm),
        (blade_start_mm + 0.68 * blade_length_mm, blade_thickness_mm, 0.85 * blade_width_mm),
        (blade_start_mm + 0.86 * blade_length_mm, blade_thickness_mm, 0.51 * blade_width_mm),
        (knife_length_mm, blade_thickness_mm, 0.0),
    )


def _extend_steak_knife_profile_middle(
    profile: Sequence[tuple[float, float, float]], *, extension_mm: float
) -> tuple[tuple[float, float, float], ...]:
    """Extend the straight middle handle section without changing either end profile."""
    return tuple(
        (
            distance_mm + extension_mm,
            thickness_mm,
            edge_depth_mm,
        )
        if distance_mm > STEAK_KNIFE_MIDDLE_EXTENSION_START_MM
        else (distance_mm, thickness_mm, edge_depth_mm)
        for distance_mm, thickness_mm, edge_depth_mm in profile
    )


def _interpolate_profile_value(
    control_points: Sequence[tuple[float, float]], distance_mm: float
) -> float:
    for (start_distance, start_value), (end_distance, end_value) in zip(
        control_points, control_points[1:], strict=False
    ):
        if distance_mm <= end_distance:
            span_fraction = (distance_mm - start_distance) / (end_distance - start_distance)
            return start_value + span_fraction * (end_value - start_value)
    return control_points[-1][1]


def _steak_knife_broadside_spine_offset(
    distance_mm: float, *, handle_bottom_width_mm: float
) -> float:
    """Return the traced spine offset that centers the pointed handle butt."""
    controls = (
        (0.0, -0.50 * handle_bottom_width_mm),
        (3.0, -0.38 * handle_bottom_width_mm),
        (6.0, -0.22 * handle_bottom_width_mm),
        (9.0, -0.08 * handle_bottom_width_mm),
        (12.0, 0.0),
    )
    if distance_mm >= controls[-1][0]:
        return 0.0
    return _interpolate_profile_value(controls, distance_mm)


def _build_knife_module(
    *,
    unit_width: int,
    unit_depth: int,
    unit_height: int,
    knife_count: int,
    knife_length_mm: float,
    knife_handle_length_mm: float,
    knife_blade_length_mm: float,
    knife_blade_width_mm: float,
    knife_blade_thickness_mm: float,
    knife_handle_width_mm: float,
    knife_handle_thickness_mm: float,
    vertical_clearance_mm: float,
    knife_slot_clearance_mm: float,
    knife_rib_mm: float,
    knife_handle_lift_angle_degrees: float,
    wall_thickness_mm: float,
    section_profile: Sequence[tuple[float, float, float]] | None = None,
    spread_slots_across_width: bool = False,
    blade_transition_length_mm: float = 0.0,
    blade_transition_extra_width_mm: float = 0.0,
):
    from build123d import Axis

    from print_models.gridfinity import BIN_FLOOR_Z, box_between

    box = _render_empty_module(
        unit_width=unit_width,
        unit_depth=unit_depth,
        unit_height=unit_height,
        wall_thickness_mm=wall_thickness_mm,
    )
    bounds = box.bounding_box()
    floor_top_z = BIN_FLOOR_Z
    deck_top_z = unit_height * GRIDFINITY_HEIGHT_UNIT_MM
    inner_x_min = bounds.min.X + wall_thickness_mm
    inner_x_max = bounds.max.X - wall_thickness_mm
    inner_y_min = bounds.min.Y + wall_thickness_mm
    inner_y_max = bounds.max.Y - wall_thickness_mm

    if section_profile is None:
        maximum_thickness_mm = max(
            knife_handle_thickness_mm,
            knife_blade_thickness_mm + blade_transition_extra_width_mm,
        )
        maximum_edge_depth_mm = max(knife_handle_width_mm, knife_blade_width_mm)
    else:
        _validate_knife_section_profile(section_profile, knife_length_mm=knife_length_mm)
        maximum_thickness_mm = max(section[1] for section in section_profile)
        maximum_edge_depth_mm = max(section[2] for section in section_profile)

    maximum_slot_width = maximum_thickness_mm + 2.0 * knife_slot_clearance_mm
    minimum_slot_pitch = maximum_slot_width + knife_rib_mm
    slots_width = knife_count * maximum_slot_width + (knife_count - 1) * knife_rib_mm
    if slots_width + 2.0 * MINIMUM_DECK_RING_MM > inner_x_max - inner_x_min:
        raise ValueError("The knife slots do not leave a safe deck ring in the selected width.")
    cleared_length = knife_length_mm + 2.0 * knife_slot_clearance_mm
    if cleared_length + 2.0 * MINIMUM_DECK_RING_MM > inner_y_max - inner_y_min:
        raise ValueError("The knife slots do not leave a safe deck ring in the selected depth.")

    maximum_slot_depth = maximum_edge_depth_mm + vertical_clearance_mm
    _validate_cavity_floor(
        deck_top_z=deck_top_z,
        floor_top_z=floor_top_z,
        pocket_depth_mm=maximum_slot_depth,
    )
    if spread_slots_across_width and knife_count > 1:
        first_center_x = inner_x_min + MINIMUM_DECK_RING_MM + maximum_slot_width / 2.0
        last_center_x = inner_x_max - MINIMUM_DECK_RING_MM - maximum_slot_width / 2.0
        slot_pitch = (last_center_x - first_center_x) / (knife_count - 1)
    else:
        slot_pitch = minimum_slot_pitch
        first_center_x = -(knife_count - 1) * slot_pitch / 2.0
    handle_start_y = -knife_length_mm / 2.0 - knife_slot_clearance_mm
    transition_y = -knife_length_mm / 2.0 + knife_handle_length_mm
    blade_tip_y = knife_length_mm / 2.0
    blade_end_y = blade_tip_y + knife_slot_clearance_mm

    if section_profile is None:
        blade_depth = knife_blade_width_mm + vertical_clearance_mm
    else:
        blade_depth = section_profile[-1][2] + vertical_clearance_mm
    blade_pivot_z = deck_top_z - blade_depth

    lift_axis = Axis((0.0, blade_tip_y, blade_pivot_z), (1.0, 0.0, 0.0))
    slots = []
    for slot_index in range(knife_count):
        center_x = first_center_x + slot_index * slot_pitch
        if section_profile is None:
            handle_slot_width = knife_handle_thickness_mm + 2.0 * knife_slot_clearance_mm
            blade_slot_width = knife_blade_thickness_mm + 2.0 * knife_slot_clearance_mm
            handle_depth = knife_handle_width_mm + vertical_clearance_mm
            blade_depth = knife_blade_width_mm + vertical_clearance_mm
            handle = _build_rounded_section_along_y(
                center_x=center_x,
                start_y=handle_start_y,
                end_y=transition_y + BOOLEAN_OVERLAP_MM,
                width_mm=handle_slot_width,
                bottom_z=deck_top_z - handle_depth,
                top_z=deck_top_z + BOOLEAN_OVERLAP_MM,
                round_start=True,
                round_end=False,
            )
            blade = _build_rounded_section_along_y(
                center_x=center_x,
                start_y=transition_y - BOOLEAN_OVERLAP_MM,
                end_y=blade_end_y,
                width_mm=blade_slot_width,
                bottom_z=deck_top_z - blade_depth,
                top_z=deck_top_z + BOOLEAN_OVERLAP_MM,
                round_start=False,
                round_end=True,
            )
            blade_transition = _build_profiled_knife_slot(
                center_x=center_x,
                start_y=transition_y,
                deck_top_z=deck_top_z,
                knife_length_mm=blade_transition_length_mm,
                section_profile=(
                    (
                        0.0,
                        knife_blade_thickness_mm + blade_transition_extra_width_mm,
                        knife_blade_width_mm,
                    ),
                    (
                        blade_transition_length_mm,
                        knife_blade_thickness_mm,
                        knife_blade_width_mm,
                    ),
                ),
                lateral_clearance_mm=knife_slot_clearance_mm,
                vertical_clearance_mm=vertical_clearance_mm,
            )
            slot = handle + [blade, blade_transition]
        else:
            slot = _build_profiled_knife_slot(
                center_x=center_x,
                start_y=-knife_length_mm / 2.0,
                deck_top_z=deck_top_z,
                knife_length_mm=knife_length_mm,
                section_profile=section_profile,
                lateral_clearance_mm=knife_slot_clearance_mm,
                vertical_clearance_mm=vertical_clearance_mm,
            )
        slot = slot.rotate(lift_axis, -knife_handle_lift_angle_degrees)
        slot_bounds = slot.bounding_box()
        if (
            slot_bounds.min.Y < inner_y_min + MINIMUM_DECK_RING_MM
            or slot_bounds.max.Y > inner_y_max - MINIMUM_DECK_RING_MM
        ):
            raise ValueError(
                "The angled knife slots do not leave a safe deck ring at the selected angle."
            )
        slots.append(slot)

    fill = box_between(
        (inner_x_min, inner_x_max),
        (inner_y_min, inner_y_max),
        (floor_top_z - BOOLEAN_OVERLAP_MM, deck_top_z),
    )
    return box + fill - slots


def _validate_knife_section_profile(
    section_profile: Sequence[tuple[float, float, float]], *, knife_length_mm: float
) -> None:
    if len(section_profile) < 2:
        raise ValueError("section_profile must contain at least two stations.")
    distances = tuple(section[0] for section in section_profile)
    if abs(distances[0]) > 1e-6 or abs(distances[-1] - knife_length_mm) > 1e-6:
        raise ValueError("section_profile must span the complete knife length.")
    if any(end <= start for start, end in zip(distances, distances[1:], strict=False)):
        raise ValueError("section_profile station distances must increase.")
    if any(thickness <= 0.0 or edge_depth < 0.0 for _, thickness, edge_depth in section_profile):
        raise ValueError(
            "section_profile dimensions must be positive, except for a zero tip depth."
        )


def _build_profiled_knife_slot(
    *,
    center_x: float,
    start_y: float,
    deck_top_z: float,
    knife_length_mm: float,
    section_profile: Sequence[tuple[float, float, float]],
    lateral_clearance_mm: float,
    vertical_clearance_mm: float,
) -> Part:
    extended_profile = list(section_profile)
    if lateral_clearance_mm > 0.0:
        extended_profile.insert(
            0,
            (-lateral_clearance_mm, section_profile[0][1], section_profile[0][2]),
        )
        extended_profile.append(
            (
                knife_length_mm + lateral_clearance_mm,
                section_profile[-1][1],
                section_profile[-1][2],
            )
        )

    top_z = deck_top_z + BOOLEAN_OVERLAP_MM
    sections = []
    for distance_mm, thickness_mm, edge_depth_mm in extended_profile:
        half_width = thickness_mm / 2.0 + lateral_clearance_mm
        x_min, x_max = center_x - half_width, center_x + half_width
        y = start_y + distance_mm
        bottom_z = deck_top_z - edge_depth_mm - vertical_clearance_mm
        sections.append(
            ((x_min, y, bottom_z), (x_max, y, bottom_z), (x_max, y, top_z), (x_min, y, top_z))
        )
    return _loft_polygons(sections, ruled=True)


def _loft_polygons(
    sections: Sequence[Sequence[tuple[float, float, float]]], *, ruled: bool = False
) -> Part:
    """Loft through closed outlines that all have the same number of points."""
    from build123d import Part, Solid, Wire

    return Part() + Solid.loft(
        [Wire.make_polygon(section, close=True) for section in sections], ruled=ruled
    )


def _render_empty_module(
    *,
    unit_width: int,
    unit_depth: int,
    unit_height: int,
    wall_thickness_mm: float,
    stacking_lip_enabled: bool = STACKING_LIP_ENABLED,
) -> Part:
    from print_models.gridfinity import block, gridfinity_bin

    box = gridfinity_bin(
        unit_width,
        unit_depth,
        unit_height,
        wall=wall_thickness_mm,
        lip=stacking_lip_enabled,
    )
    if stacking_lip_enabled:
        return box

    size = box.bounding_box().size
    return box & block(
        (size.X + 2.0 * BOOLEAN_OVERLAP_MM, size.Y + 2.0 * BOOLEAN_OVERLAP_MM),
        -BOOLEAN_OVERLAP_MM,
        unit_height * GRIDFINITY_HEIGHT_UNIT_MM + BOOLEAN_OVERLAP_MM,
    )


def _utensil_outline_points(
    *,
    width_mm: float,
    length_mm: float,
    width_profile: tuple[tuple[float, float], ...],
    clearance_mm: float,
    handle_extension_mm: float,
) -> tuple[tuple[float, float], ...]:
    half_width = width_mm / 2.0
    object_start_y = -length_mm / 2.0
    object_end_y = length_mm / 2.0
    extended_start_y = object_start_y - handle_extension_mm
    cleared_start_y = extended_start_y - clearance_mm
    cleared_end_y = object_end_y + clearance_mm
    profile_closes_at_end = width_profile[-1][1] == 0.0
    sampled_profile = _monotonic_profile_samples(width_profile)
    if profile_closes_at_end:
        cap_width_ratio = min(
            width_profile,
            key=lambda point: abs(point[0] - SPOON_CAP_START_FRACTION),
        )[1]
        base_cap_radius = half_width * cap_width_ratio
        cap_center_fraction = 1.0 - base_cap_radius / length_mm
        sampled_profile = tuple(
            point for point in sampled_profile if point[0] <= cap_center_fraction
        )
    first_half_width = half_width * sampled_profile[0][1] + clearance_mm
    right_points = [
        (first_half_width, extended_start_y),
        *(
            (
                half_width * width_ratio + clearance_mm,
                object_start_y + length_mm * length_fraction,
            )
            for length_fraction, width_ratio in sampled_profile
        ),
    ]
    if profile_closes_at_end:
        cap_center_y = object_end_y - base_cap_radius
        cap_radius = base_cap_radius + clearance_mm
        right_points[-1] = (cap_radius, cap_center_y)
        right_points.extend(
            (
                cap_radius * cos(pi * arc_index / (2.0 * SPOON_CAP_ARC_INTERVALS)),
                cap_center_y + cap_radius * sin(pi * arc_index / (2.0 * SPOON_CAP_ARC_INTERVALS)),
            )
            for arc_index in range(1, SPOON_CAP_ARC_INTERVALS)
        )
    else:
        right_points[-1] = (right_points[-1][0], cleared_end_y)
    left_points = [(-x, y) for x, y in reversed(right_points)]
    return (
        (0.0, cleared_start_y),
        *right_points,
        (0.0, cleared_end_y),
        *left_points,
    )


def _build_utensil_profile_cutter(
    *,
    center_x: float,
    center_y: float,
    bottom_z: float,
    top_z: float,
    width_mm: float,
    length_mm: float,
    width_profile: tuple[tuple[float, float], ...],
    clearance_mm: float,
    handle_extension_mm: float,
) -> Part:
    from build123d import Polygon, Pos, extrude

    outline_points = _utensil_outline_points(
        width_mm=width_mm,
        length_mm=length_mm,
        width_profile=width_profile,
        clearance_mm=clearance_mm,
        handle_extension_mm=handle_extension_mm,
    )
    return extrude(
        Pos(center_x, center_y, bottom_z) * Polygon(*outline_points, align=None),
        amount=top_z - bottom_z,
    )


def _build_utensil_cutter(
    *,
    center_x: float,
    center_y: float,
    bottom_z: float,
    top_z: float,
    width_mm: float,
    length_mm: float,
    width_profile: tuple[tuple[float, float], ...],
    fit_clearance_mm: float,
    handle_extension_mm: float = 4.0,
    lead_in_mm: float = 2.0,
    lead_in_depth_mm: float = 8.0,
    handle_lift_mm: float = 4.0,
):
    from build123d import Plane, Polygon, Pos, extrude

    profile = _build_utensil_profile_cutter(
        center_x=center_x,
        center_y=center_y,
        bottom_z=bottom_z,
        top_z=top_z,
        width_mm=width_mm,
        length_mm=length_mm,
        width_profile=width_profile,
        clearance_mm=fit_clearance_mm,
        handle_extension_mm=handle_extension_mm,
    )
    object_start_y = -length_mm / 2.0
    lead_start_z = top_z - BOOLEAN_OVERLAP_MM - lead_in_depth_mm
    lower_outline = _utensil_outline_points(
        width_mm=width_mm,
        length_mm=length_mm,
        width_profile=width_profile,
        clearance_mm=fit_clearance_mm,
        handle_extension_mm=handle_extension_mm,
    )
    upper_outline = _utensil_outline_points(
        width_mm=width_mm,
        length_mm=length_mm,
        width_profile=width_profile,
        clearance_mm=fit_clearance_mm + lead_in_mm,
        handle_extension_mm=handle_extension_mm,
    )
    profile_lead_in = _loft_polygons(
        [
            [(center_x + x, center_y + y, z) for x, y in outline]
            for outline, z in ((lower_outline, lead_start_z), (upper_outline, top_z))
        ]
    )

    handle_lift_end_y = object_start_y + 0.65 * length_mm
    wedge_half_width = width_mm / 2.0 + fit_clearance_mm + lead_in_mm + BOOLEAN_OVERLAP_MM
    wedge_start_y = object_start_y - handle_extension_mm - fit_clearance_mm - lead_in_mm
    lift_wedge = extrude(
        Plane.YZ
        * Polygon(
            (wedge_start_y, bottom_z - BOOLEAN_OVERLAP_MM),
            (wedge_start_y, bottom_z + handle_lift_mm),
            (object_start_y, bottom_z + handle_lift_mm),
            (handle_lift_end_y, bottom_z - BOOLEAN_OVERLAP_MM),
            align=None,
        ),
        amount=wedge_half_width,
        both=True,
    )
    return profile + profile_lead_in - Pos(center_x, center_y, 0.0) * lift_wedge


def _build_unified_grab_bay_cutter(
    *,
    center_y: float,
    bottom_z: float,
    top_z: float,
    width_mm: float,
    length_mm: float,
    lead_in_mm: float,
    lead_in_depth_mm: float,
    handle_lift_mm: float,
) -> Part:
    from build123d import Circle, Pos, Rectangle, extrude, loft

    lower_radius = length_mm / 2.0
    upper_radius = lower_radius + lead_in_mm
    lower_straight_width = width_mm - 2.0 * lower_radius
    upper_straight_width = width_mm - 2.0 * upper_radius
    if upper_straight_width <= 0.0:
        raise ValueError("The grab bay is too narrow for its rounded ends and lead-in.")

    bay_bottom_z = bottom_z + handle_lift_mm
    bay_height = top_z - bay_bottom_z
    lead_start_z = top_z - BOOLEAN_OVERLAP_MM - lead_in_depth_mm
    bay = extrude(
        Pos(0.0, center_y, bay_bottom_z) * Rectangle(lower_straight_width, length_mm),
        amount=bay_height,
    )
    lead_in = loft(
        (
            Pos(0.0, center_y, lead_start_z) * Rectangle(lower_straight_width, length_mm),
            Pos(0.0, center_y, top_z)
            * Rectangle(upper_straight_width, length_mm + 2.0 * lead_in_mm),
        )
    )
    ends = []
    for side in (-1.0, 1.0):
        lower_x = side * lower_straight_width / 2.0
        upper_x = side * upper_straight_width / 2.0
        ends += [
            extrude(Pos(lower_x, center_y, bay_bottom_z) * Circle(lower_radius), amount=bay_height),
            loft(
                (
                    Pos(lower_x, center_y, lead_start_z) * Circle(lower_radius),
                    Pos(upper_x, center_y, top_z) * Circle(upper_radius),
                )
            ),
        ]
    return bay + [lead_in, *ends]


def _build_rounded_section_along_y(
    *,
    center_x: float,
    start_y: float,
    end_y: float,
    width_mm: float,
    bottom_z: float,
    top_z: float,
    round_start: bool,
    round_end: bool,
) -> Part:
    from build123d import Circle, Pos, extrude

    from print_models.gridfinity import box_between

    radius = width_mm / 2.0
    body_start_y = start_y + radius if round_start else start_y
    body_end_y = end_y - radius if round_end else end_y
    section = box_between(
        (center_x - radius, center_x + radius), (body_start_y, body_end_y), (bottom_z, top_z)
    )
    cap_centers = [
        *([body_start_y] if round_start else []),
        *([body_end_y] if round_end else []),
    ]
    return section + [
        extrude(Pos(center_x, y, bottom_z) * Circle(radius), amount=top_z - bottom_z)
        for y in cap_centers
    ]


def _packed_centers(widths: Sequence[float], *, gap_mm: float) -> tuple[float, ...]:
    total_width = sum(widths) + gap_mm * (len(widths) - 1)
    next_edge = -total_width / 2.0
    centers = []
    for width in widths:
        centers.append(next_edge + width / 2.0)
        next_edge += width + gap_mm
    return tuple(centers)


def _split_module(
    module_name: str,
    module: Part,
    *,
    unit_width: int,
    unit_depth: int,
    split_depth_u: float,
) -> dict[str, Part]:
    split_parts = _split_rendered_part(
        module,
        reference_bounding_box=module.bounding_box(),
        split_width_positions_u=(),
        split_depth_positions_u=(split_depth_u,),
        unit_width=unit_width,
        unit_depth=unit_depth,
    )
    return {
        f"{module_name}_front": split_parts["depth_1_of_2"],
        f"{module_name}_back": split_parts["depth_2_of_2"],
    }


def _validate_cavity_floor(
    *, deck_top_z: float, floor_top_z: float, pocket_depth_mm: float
) -> None:
    if deck_top_z - pocket_depth_mm - floor_top_z < MINIMUM_CAVITY_FLOOR_MM:
        raise ValueError(
            "unit_height is too short for the selected cavity depth while preserving a "
            f"{MINIMUM_CAVITY_FLOOR_MM:g} mm cavity floor."
        )


def _validate_parameters(**parameters) -> None:
    integer_names = (
        "unit_depth",
        "unit_height",
        "fork_unit_width",
        "spoon_unit_width",
        "knife_unit_width",
        "knife_count",
        "steak_knife_unit_width",
        "steak_knife_count",
    )
    for name in integer_names:
        value = parameters[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer.")

    nonnegative_names = (
        "fit_clearance_mm",
        "vertical_clearance_mm",
        "knife_slot_clearance_mm",
        "knife_blade_transition_extra_width_mm",
        "knife_handle_lift_angle_degrees",
    )
    for name, value in parameters.items():
        if (
            name in integer_names
            or name in nonnegative_names
            or name == "utensil_grab_bay_center_y_mm"
        ):
            continue
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero.")
    for name in nonnegative_names:
        if parameters[name] < 0:
            raise ValueError(f"{name} must not be negative.")
    if parameters["knife_handle_lift_angle_degrees"] >= 90.0:
        raise ValueError("knife_handle_lift_angle_degrees must be less than 90 degrees.")
    if parameters["knife_blade_transition_length_mm"] > parameters["knife_blade_length_mm"]:
        raise ValueError("knife_blade_transition_length_mm must not exceed knife_blade_length_mm.")

    unit_depth = parameters["unit_depth"]
    split_depth_u = parameters["split_depth_u"]
    if not 0.0 < split_depth_u < unit_depth:
        raise ValueError("split_depth_u must be inside the module depth.")
    for fork_size in ("large", "small"):
        bottom_width_name = f"{fork_size}_fork_handle_bottom_width_mm"
        narrow_width_name = f"{fork_size}_fork_handle_narrow_width_mm"
        fork_width_name = f"{fork_size}_fork_width_mm"
        if parameters[bottom_width_name] <= parameters[narrow_width_name]:
            raise ValueError(f"{bottom_width_name} must exceed {narrow_width_name}.")
        if parameters[bottom_width_name] >= parameters[fork_width_name]:
            raise ValueError(
                f"{fork_size.capitalize()} fork handle widths must remain narrower than the fork "
                "head."
            )
    spoon_handle_bottom_width_mm = parameters["spoon_handle_bottom_width_mm"]
    spoon_handle_narrow_width_mm = parameters["spoon_handle_narrow_width_mm"]
    if spoon_handle_bottom_width_mm <= spoon_handle_narrow_width_mm:
        raise ValueError("spoon_handle_bottom_width_mm must exceed spoon_handle_narrow_width_mm.")
    if spoon_handle_bottom_width_mm >= min(
        parameters["small_spoon_width_mm"], parameters["large_spoon_width_mm"]
    ):
        raise ValueError("Spoon handle widths must remain narrower than both spoon bowls.")
    knife_length_mm = parameters["knife_length_mm"]
    component_length = parameters["knife_handle_length_mm"] + parameters["knife_blade_length_mm"]
    if abs(component_length - knife_length_mm) > 1e-6:
        raise ValueError("knife handle and blade lengths must add up to knife_length_mm.")

    steak_knife_length_mm = parameters["steak_knife_length_mm"]
    steak_component_length = (
        parameters["steak_knife_handle_length_mm"] + parameters["steak_knife_blade_length_mm"]
    )
    if abs(steak_component_length - steak_knife_length_mm) > 1e-6:
        raise ValueError(
            "steak knife handle and blade lengths must add up to steak_knife_length_mm."
        )

    steak_handle_widths = (
        parameters["steak_knife_handle_bottom_width_mm"],
        parameters["steak_knife_handle_top_width_mm"],
        parameters["steak_knife_handle_main_width_mm"],
        parameters["steak_knife_handle_narrow_width_mm"],
    )
    if any(
        wider <= narrower
        for wider, narrower in zip(steak_handle_widths, steak_handle_widths[1:], strict=False)
    ):
        raise ValueError(
            "steak knife handle widths must descend from bottom to top, main, and narrow widths."
        )
    if (
        parameters["steak_knife_handle_thickness_mm"]
        <= parameters["steak_knife_handle_neck_thickness_mm"]
    ):
        raise ValueError(
            "steak_knife_handle_thickness_mm must exceed steak_knife_handle_neck_thickness_mm."
        )
    if (
        parameters["steak_knife_handle_thickness_mm"]
        <= parameters["steak_knife_handle_tip_thickness_mm"]
    ):
        raise ValueError(
            "steak_knife_handle_thickness_mm must exceed steak_knife_handle_tip_thickness_mm."
        )

    handle_cap_length_mm = parameters["steak_knife_handle_cap_length_mm"]
    handle_cap_peak_offset_mm = parameters["steak_knife_handle_cap_peak_offset_mm"]
    handle_neck_length_mm = parameters["steak_knife_handle_neck_length_mm"]
    handle_length_mm = parameters["steak_knife_handle_length_mm"]
    if handle_cap_peak_offset_mm >= handle_cap_length_mm:
        raise ValueError(
            "steak_knife_handle_cap_peak_offset_mm must be less than "
            "steak_knife_handle_cap_length_mm."
        )
    if handle_cap_length_mm + handle_neck_length_mm >= handle_length_mm:
        raise ValueError("The steak knife neck and cap must fit inside the handle length.")

    edge_bulb_length_mm = parameters["steak_knife_handle_edge_bulb_length_mm"]
    edge_bulb_peak_offset_mm = parameters["steak_knife_handle_edge_bulb_peak_offset_mm"]
    if edge_bulb_peak_offset_mm >= edge_bulb_length_mm:
        raise ValueError(
            "steak_knife_handle_edge_bulb_peak_offset_mm must be less than "
            "steak_knife_handle_edge_bulb_length_mm."
        )
    if edge_bulb_length_mm >= handle_length_mm:
        raise ValueError("The steak knife edge bulb must fit inside the handle length.")

    edge_bulb_flat_length_mm = parameters["steak_knife_handle_edge_bulb_flat_length_mm"]
    edge_bulb_half_flat_mm = edge_bulb_flat_length_mm / 2.0
    if edge_bulb_half_flat_mm >= min(
        edge_bulb_peak_offset_mm,
        edge_bulb_length_mm - edge_bulb_peak_offset_mm,
    ):
        raise ValueError("The steak knife edge bulb flat must fit inside the bulb length.")
