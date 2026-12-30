"""Reusable lofted helical-thread geometry for printable models."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from print_models.solids import loft_polygons

if TYPE_CHECKING:
    from build123d import Part


def twisted_thread(
    *,
    pitch_mm: float,
    root_radius_mm: float,
    major_radius_mm: float,
    crest_half_degrees: float,
    height_mm: float,
    profile_samples: int = 16,
    section_degrees: float = 30.0,
    right_hand: bool = True,
) -> Part:
    """Build a solid helical thread from a rotating radial profile.

    The result includes the core through ``root_radius_mm``. Union it with a shaft for an
    external thread, or subtract it from a body to form a matching internal thread.
    """
    _validate_parameters(
        pitch_mm=pitch_mm,
        root_radius_mm=root_radius_mm,
        major_radius_mm=major_radius_mm,
        crest_half_degrees=crest_half_degrees,
        height_mm=height_mm,
        profile_samples=profile_samples,
        section_degrees=section_degrees,
    )

    axial_step_mm = pitch_mm * section_degrees / 360.0
    section_count = math.ceil(height_mm / axial_step_mm)
    section_heights = tuple(height_mm * index / section_count for index in range(section_count + 1))
    handedness = 1.0 if right_hand else -1.0

    sections = [
        [
            (x, y, section_height_mm)
            for x, y in _thread_profile_points(
                root_radius_mm,
                major_radius_mm,
                crest_half_degrees,
                phase_degrees=handedness * 360.0 * section_height_mm / pitch_mm,
                profile_samples=profile_samples,
            )
        ]
        for section_height_mm in section_heights
    ]
    return loft_polygons(sections, ruled=True)


def _thread_profile_points(
    root_radius_mm: float,
    major_radius_mm: float,
    crest_half_degrees: float,
    *,
    phase_degrees: float,
    profile_samples: int,
) -> tuple[tuple[float, float], ...]:
    points = []
    for index in range(profile_samples):
        local_angle_degrees = -180.0 + 360.0 * index / profile_samples
        absolute_angle_degrees = abs(local_angle_degrees)
        if absolute_angle_degrees <= crest_half_degrees:
            radius_mm = major_radius_mm
        else:
            radius_mm = major_radius_mm - (major_radius_mm - root_radius_mm) * (
                (absolute_angle_degrees - crest_half_degrees) / (180.0 - crest_half_degrees)
            )
        angle_radians = math.radians(local_angle_degrees + phase_degrees)
        points.append((radius_mm * math.cos(angle_radians), radius_mm * math.sin(angle_radians)))
    return tuple(points)


def _validate_parameters(
    *,
    pitch_mm: float,
    root_radius_mm: float,
    major_radius_mm: float,
    crest_half_degrees: float,
    height_mm: float,
    profile_samples: int,
    section_degrees: float,
) -> None:
    for name, value in (
        ("pitch_mm", pitch_mm),
        ("root_radius_mm", root_radius_mm),
        ("major_radius_mm", major_radius_mm),
        ("height_mm", height_mm),
        ("section_degrees", section_degrees),
    ):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive.")
    if major_radius_mm <= root_radius_mm:
        raise ValueError("major_radius_mm must be greater than root_radius_mm.")
    if not math.isfinite(crest_half_degrees) or not 0 <= crest_half_degrees < 180:
        raise ValueError("crest_half_degrees must be finite and in the range [0, 180).")
    if profile_samples < 8:
        raise ValueError("profile_samples must be at least 8.")
    if section_degrees > 90:
        raise ValueError("section_degrees must not exceed 90 degrees.")
