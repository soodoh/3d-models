"""Parametric recreation of a Monopoly Deal sliding deck box."""

from __future__ import annotations

from collections.abc import Mapping
from importlib.resources import files
from typing import TYPE_CHECKING

from print_models.models._sliding_deck_box import build_sliding_deck_box

if TYPE_CHECKING:
    from build123d import Part

NAME = "monopoly_deal_storage_box"
CAD_LIBRARY = "build123d"
DESCRIPTION = "Parametric rebuild of a Monopoly Deal deck box body and sliding lid."
PARAMETERS = {
    "part": "all",
    "outer_width": 98.362904,
    "outer_depth": 64.0,
    "body_bottom_z": -2.0,
    "body_height": 41.0,
    "wall_thickness": 3.0,
    "bottom_thickness": 2.0,
    "corner_radius": 1.55,
    "body_center_x": -0.103886,
    "body_center_y": -0.356632,
    "lid_width": 95.362904,
    "lid_depth": 61.820216,
    "lid_bottom_z": 35.000004,
    "lid_base_thickness": 4.30,
    "lid_relief_height": 1.23,
    "lid_right_gap": 3.0,
    "lid_edge_chamfer": 0.8,
    "side_groove_depth": 0.65,
    "side_groove_height": 1.25,
    "logo_raise": True,
}
PRINT_NOTES = (
    "The body and lid are modeled in the same assembled coordinate frame as the source STLs. "
    "Use part=container or part=lid to export individual printable parts. "
    "The Monopoly Deal lid logo outline is extracted from Printables model 697154 by GWiz "
    "under CC-BY-NC-SA 4.0."
)

_LOGO_FILE = "monopoly_deal_lid_logo_from_printables_697154.dxf"


def build(
    part: str = "all",
    outer_width: float = 98.362904,
    outer_depth: float = 64.0,
    body_bottom_z: float = -2.0,
    body_height: float = 41.0,
    wall_thickness: float = 3.0,
    bottom_thickness: float = 2.0,
    corner_radius: float = 1.55,
    body_center_x: float = -0.103886,
    body_center_y: float = -0.356632,
    lid_width: float = 95.362904,
    lid_depth: float = 61.820216,
    lid_bottom_z: float = 35.000004,
    lid_base_thickness: float = 4.30,
    lid_relief_height: float = 1.23,
    lid_right_gap: float = 3.0,
    lid_edge_chamfer: float = 0.8,
    side_groove_depth: float = 0.65,
    side_groove_height: float = 1.25,
    logo_raise: bool = True,
) -> Mapping[str, Part]:
    """Build one or both Monopoly Deal deck box parts."""
    logo_path = files("print_models.assets.logos").joinpath(_LOGO_FILE)
    return build_sliding_deck_box(
        part=part,
        outer_width=outer_width,
        outer_depth=outer_depth,
        body_bottom_z=body_bottom_z,
        body_height=body_height,
        wall_thickness=wall_thickness,
        bottom_thickness=bottom_thickness,
        corner_radius=corner_radius,
        body_center_x=body_center_x,
        body_center_y=body_center_y,
        lid_width=lid_width,
        lid_depth=lid_depth,
        lid_bottom_z=lid_bottom_z,
        lid_base_thickness=lid_base_thickness,
        lid_relief_height=lid_relief_height,
        lid_right_gap=lid_right_gap,
        lid_edge_chamfer=lid_edge_chamfer,
        side_groove_depth=side_groove_depth,
        side_groove_height=side_groove_height,
        logo_path=logo_path if logo_raise else None,
        logo_overlap=0.05,
    )
