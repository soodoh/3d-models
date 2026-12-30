"""Compact parametric Dutch Blitz card storage box with four shared-rib pockets."""

from __future__ import annotations

from collections.abc import Mapping
from importlib.resources import files
from pathlib import Path
from typing import TYPE_CHECKING

from print_models.dovetail import trapezoidal_panel
from print_models.dxf import extrude_dxf
from print_models.models._sliding_deck_box import track_edge_points

if TYPE_CHECKING:
    from build123d import Part

NAME = "dutch_blitz_storage_box"
CAD_LIBRARY = "build123d"
DESCRIPTION = (
    "Compact four-deck Dutch Blitz storage box with shared ribs, sliding locking lid, "
    "and engraved branding."
)

# Pocket measurements taken from Steve's Dutch Blitz Card Holder Insert (Printables 177150).
# Its STL measures 84.0 x 122.8 x 28.8 mm. The 2.0 mm floor leaves 82.0 mm of held card
# length, while each pocket provides 58.4 mm of card width and 12.6 mm per deck.
_SOURCE_CARD_LENGTH = 82.0
_SOURCE_CARD_POCKET_WIDTH = 58.4
_SOURCE_DECK_POCKET_THICKNESS = 12.6

PARAMETERS = {
    "part": "all",
    "card_length": _SOURCE_CARD_LENGTH,
    "card_width": _SOURCE_CARD_POCKET_WIDTH,
    "deck_thickness": _SOURCE_DECK_POCKET_THICKNESS,
    "card_length_clearance": 2.0,
    "wall_thickness": 4.0,
    "bottom_thickness": 4.0,
    "corner_radius": 1.0,
    "lid_fit_clearance": 2.1,
    "lid_depth_fit_clearance": 2.089892,
    "lid_thickness": 3.076608,
    "lid_edge_chamfer": 0.8,
    "logo_size": 32.0,
    "logo_width": 50.0,
    "logo_depth": 0.8,
    "side_logo_size": 40.0,
    "side_logo_width": 52.0,
    "side_logo_depth": 0.8,
    "slogan_size": 10.0,
    "slogan_depth": 0.8,
    "handle_slot": True,
    "handle_slot_depth": 2.0,
    "click_feature": True,
    "divider_count": 4,
    "divider_thickness": 1.6,
    "divider_height": 70.4,
}
PRINT_NOTES = (
    "Print the container upright and the lid flat. Card-pocket width and deck thickness are "
    "measured from Printables model 177150. Tune lid_fit_clearance by printer/material; "
    "increase it for a looser sliding fit or decrease it for a tighter lid."
)

_LOGO_FILE = "dutch_blitz_title_from_124738.dxf"
# Width of the DXF title, which is one unit tall.
_LOGO_ASPECT = 1.133492252681764
_SLOGAN_LINES = ("A Vonderful", "Goot Game!")
_SLOGAN_LINE_SPACING = 0.85

_PART_ALIASES = {
    "all": "all",
    "box": "container",
    "base": "container",
    "container": "container",
    "lid": "lid",
}


def build(
    part: str = "all",
    card_length: float = _SOURCE_CARD_LENGTH,
    card_width: float = _SOURCE_CARD_POCKET_WIDTH,
    deck_thickness: float = _SOURCE_DECK_POCKET_THICKNESS,
    card_length_clearance: float = 2.0,
    wall_thickness: float = 4.0,
    bottom_thickness: float = 4.0,
    corner_radius: float = 1.0,
    lid_fit_clearance: float = 2.1,
    lid_depth_fit_clearance: float = 2.089892,
    lid_thickness: float = 3.076608,
    lid_edge_chamfer: float = 0.8,
    logo_size: float = 32.0,
    logo_width: float = 50.0,
    logo_depth: float = 0.8,
    side_logo_size: float = 40.0,
    side_logo_width: float = 52.0,
    side_logo_depth: float = 0.8,
    slogan_size: float = 10.0,
    slogan_depth: float = 0.8,
    handle_slot: bool = True,
    handle_slot_depth: float = 2.0,
    click_feature: bool = True,
    divider_count: int = 4,
    divider_thickness: float = 1.6,
    divider_height: float = 70.4,
) -> Mapping[str, Part]:
    """Build one or both compact parametric parts."""
    normalized_part = _normalize_part(part)
    _validate_dimensions(
        card_length=card_length,
        card_width=card_width,
        deck_thickness=deck_thickness,
        card_length_clearance=card_length_clearance,
        wall_thickness=wall_thickness,
        bottom_thickness=bottom_thickness,
        corner_radius=corner_radius,
        lid_fit_clearance=lid_fit_clearance,
        lid_depth_fit_clearance=lid_depth_fit_clearance,
        lid_thickness=lid_thickness,
        divider_count=divider_count,
        divider_thickness=divider_thickness,
        divider_height=divider_height,
    )

    interior_width = divider_count * deck_thickness + (divider_count - 1) * divider_thickness
    outer_width = interior_width + 2.0 * wall_thickness
    outer_depth = card_width + 2.0 * wall_thickness
    outer_height = bottom_thickness + card_length + card_length_clearance + lid_thickness

    results: dict[str, Part] = {}
    if normalized_part in {"all", "container"}:
        results["container"] = _build_container(
            outer_width=outer_width,
            outer_depth=outer_depth,
            outer_height=outer_height,
            interior_width=interior_width,
            card_width=card_width,
            deck_thickness=deck_thickness,
            wall_thickness=wall_thickness,
            bottom_thickness=bottom_thickness,
            corner_radius=corner_radius,
            divider_count=divider_count,
            divider_thickness=divider_thickness,
            divider_height=divider_height,
            click_feature=click_feature,
            lid_thickness=lid_thickness,
            side_logo_size=side_logo_size,
            side_logo_width=side_logo_width,
            side_logo_depth=side_logo_depth,
            slogan_size=slogan_size,
            slogan_depth=slogan_depth,
        )

    if normalized_part in {"all", "lid"}:
        results["lid"] = _build_lid(
            outer_width=outer_width,
            outer_depth=outer_depth,
            wall_thickness=wall_thickness,
            lid_fit_clearance=lid_fit_clearance,
            lid_depth_fit_clearance=lid_depth_fit_clearance,
            lid_thickness=lid_thickness,
            lid_edge_chamfer=lid_edge_chamfer,
            logo_size=logo_size,
            logo_width=logo_width,
            logo_depth=logo_depth,
            handle_slot=handle_slot,
            handle_slot_depth=handle_slot_depth,
            click_feature=click_feature,
        )

    return results


def _normalize_part(part: str) -> str:
    normalized = part.strip().lower()

    try:
        return _PART_ALIASES[normalized]
    except KeyError as error:
        choices = ", ".join(sorted(_PART_ALIASES))
        raise ValueError(f"part must be one of: {choices}") from error


def _validate_dimensions(
    *,
    card_length: float,
    card_width: float,
    deck_thickness: float,
    card_length_clearance: float,
    wall_thickness: float,
    bottom_thickness: float,
    corner_radius: float,
    lid_fit_clearance: float,
    lid_depth_fit_clearance: float,
    lid_thickness: float,
    divider_count: int,
    divider_thickness: float,
    divider_height: float,
) -> None:
    positive_dimensions = {
        "card_length": card_length,
        "card_width": card_width,
        "deck_thickness": deck_thickness,
        "wall_thickness": wall_thickness,
        "bottom_thickness": bottom_thickness,
        "lid_thickness": lid_thickness,
        "divider_thickness": divider_thickness,
        "divider_height": divider_height,
    }
    for name, value in positive_dimensions.items():
        if value <= 0:
            raise ValueError(f"{name} must be positive")

    non_negative_dimensions = {
        "card_length_clearance": card_length_clearance,
        "corner_radius": corner_radius,
        "lid_fit_clearance": lid_fit_clearance,
        "lid_depth_fit_clearance": lid_depth_fit_clearance,
    }
    for name, value in non_negative_dimensions.items():
        if value < 0:
            raise ValueError(f"{name} must not be negative")

    if isinstance(divider_count, bool) or not isinstance(divider_count, int) or divider_count < 1:
        raise ValueError("divider_count must be a positive integer")
    if wall_thickness < 3.0:
        raise ValueError("wall_thickness must be at least 3.0 mm for the sliding lid tracks")

    lid_bottom = bottom_thickness + card_length + card_length_clearance
    if not bottom_thickness < divider_height < lid_bottom:
        raise ValueError("divider_height must be above the floor and below the lid")


def _build_container(
    *,
    outer_width: float,
    outer_depth: float,
    outer_height: float,
    interior_width: float,
    card_width: float,
    deck_thickness: float,
    wall_thickness: float,
    bottom_thickness: float,
    corner_radius: float,
    click_feature: bool,
    lid_thickness: float,
    side_logo_size: float,
    side_logo_width: float,
    side_logo_depth: float,
    slogan_size: float,
    slogan_depth: float,
    divider_count: int,
    divider_thickness: float,
    divider_height: float,
) -> Part:
    from build123d import SkipClean

    from print_models.gridfinity import block, box_between

    body = _rounded_prism(outer_width, outer_depth, outer_height, corner_radius)
    body -= block(
        (interior_width, card_width), bottom_thickness, outer_height + 1.0 - bottom_thickness
    )

    first_rib_x = -interior_width / 2.0 + deck_thickness
    rib_pitch = deck_thickness + divider_thickness
    body += [
        box_between(
            (rib_x, rib_x + divider_thickness),
            (-card_width / 2.0, card_width / 2.0),
            (bottom_thickness, divider_height),
        )
        for rib_x in (first_rib_x + index * rib_pitch for index in range(divider_count - 1))
    ]

    z_center = outer_height / 2.0
    if slogan_depth > 0 and slogan_size > 0:
        for side in (1.0, -1.0):
            body -= _short_side_slogan_cutter(
                side=side,
                x=outer_width / 2.0,
                z_center=z_center,
                size=slogan_size,
                depth=slogan_depth,
            )

    if click_feature:
        track_z = outer_height - lid_thickness - 0.2
        track_dimensions = {
            "outer_width": outer_width,
            "outer_depth": outer_depth,
            "wall_thickness": wall_thickness,
            "track_z": track_z,
        }
        body -= _front_dovetail_track_cuts(**track_dimensions, outer_height=outer_height)
        body -= _front_lid_track_cut(**track_dimensions, outer_height=outer_height)
        body += _top_click_features(**track_dimensions)

    if side_logo_depth > 0 and side_logo_size > 0:
        # Cleaning up after this cut would be very slow, so it comes last and skips that step.
        with SkipClean():
            body -= [
                region
                for side in (1.0, -1.0)
                for region in _side_logo_cutter(
                    side=side,
                    y=outer_depth / 2.0,
                    z_center=z_center,
                    height=side_logo_size,
                    width=side_logo_width,
                    depth=side_logo_depth,
                )
            ]

    return body


def _build_lid(
    *,
    outer_width: float,
    outer_depth: float,
    wall_thickness: float,
    lid_fit_clearance: float,
    lid_depth_fit_clearance: float,
    lid_thickness: float,
    lid_edge_chamfer: float,
    logo_size: float,
    logo_width: float,
    logo_depth: float,
    handle_slot: bool,
    handle_slot_depth: float,
    click_feature: bool,
) -> Part:
    from build123d import Axis, Pos, SkipClean, SlotOverall, chamfer, extrude

    lid_width = outer_width - lid_fit_clearance * 2.0
    lid_depth = outer_depth - lid_depth_fit_clearance * 2.0
    lid = _lid_dovetail_blank(lid_width, lid_depth, lid_thickness)

    if lid_edge_chamfer > 0:
        lid = chamfer(lid.edges().filter_by(Axis.X), min(lid_edge_chamfer, lid_thickness / 3.0))

    if handle_slot and handle_slot_depth > 0:
        lid -= extrude(
            Pos(0.0, -lid_depth / 2.0 + 7.0, lid_thickness) * SlotOverall(25.0, 5.0),
            amount=-min(handle_slot_depth, lid_thickness - 0.4),
        )

    if click_feature:
        groove_center_y = -lid_depth / 2.0 + wall_thickness / 2.0
        lid -= extrude(Pos(0.0, groove_center_y, 0.0) * SlotOverall(10.2, 2.0), amount=0.8)

    if logo_depth > 0 and logo_size > 0:
        # Cleaning up after this cut would be very slow, so it comes last and skips that step.
        with SkipClean():
            lid -= [
                Pos(0.0, 0.0, lid_thickness) * region
                for region in extrude_dxf(
                    _logo_path(), amount=-logo_depth, **_logo_scale(logo_size, logo_width)
                )
            ]

    return lid


def _lid_dovetail_blank(width: float, bottom_depth: float, height: float) -> Part:
    return trapezoidal_panel(
        length=bottom_depth,
        bottom_width=width,
        height=height,
        side_inset=2.154108,
        extrusion_axis="y",
    )


def _rounded_prism(width: float, depth: float, height: float, radius: float) -> Part:
    from build123d import Rectangle, RectangleRounded, extrude

    outline = RectangleRounded(width, depth, radius) if radius > 0 else Rectangle(width, depth)
    return extrude(outline, amount=height)


def _front_dovetail_track_cuts(
    *,
    outer_width: float,
    outer_depth: float,
    wall_thickness: float,
    outer_height: float,
    track_z: float,
) -> list[Part]:
    from build123d import Plane, Polygon, Pos, extrude

    inner_x = outer_width / 2.0 - wall_thickness
    profile = [
        *track_edge_points(inner_x, track_z),
        (outer_width / 2.0 - 1.705694, track_z),
        (inner_x, outer_height),
    ]
    return [
        Pos(0.0, -wall_thickness / 2.0, 0.0)
        * extrude(
            Plane.XZ * Polygon(*((side * x, z) for x, z in profile), align=None),
            amount=(outer_depth - wall_thickness) / 2.0,
            both=True,
        )
        for side in (-1.0, 1.0)
    ]


def _front_lid_track_cut(
    *,
    outer_width: float,
    outer_depth: float,
    wall_thickness: float,
    outer_height: float,
    track_z: float,
) -> Part:
    from build123d import Pos

    from print_models.gridfinity import block

    size = (outer_width - (2.0 * wall_thickness - 1.0), wall_thickness + 2.72)
    center_y = -outer_depth / 2.0 + wall_thickness / 2.0
    return Pos(0.0, center_y, 0.0) * block(size, track_z, outer_height - track_z + 0.5)


def _top_click_features(
    *,
    outer_width: float,
    outer_depth: float,
    wall_thickness: float,
    track_z: float,
) -> list[Part]:
    from build123d import Axis, Pos, SlotOverall, extrude, fillet

    from print_models.gridfinity import block

    frame_outer_width = outer_width - 3.411388
    frame_inner_width = outer_width - (2.0 * wall_thickness - 1.0)
    strip_width = (frame_outer_width - frame_inner_width) / 2.0
    strip_x = frame_inner_width / 2.0 + strip_width / 2.0
    strip = block((strip_width, outer_depth), track_z - 0.2, 0.2)

    lug_y = -outer_depth / 2.0 + wall_thickness / 2.0
    lug = extrude(Pos(0.0, lug_y, track_z) * SlotOverall(10.0, 2.0), amount=0.6)
    lug = fillet(lug.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    return [*(Pos(side * strip_x, 0.0, 0.0) * strip for side in (-1.0, 1.0)), lug]


def _side_logo_cutter(
    *, side: float, y: float, z_center: float, height: float, width: float, depth: float
) -> list[Part]:
    """Build the title for the outside of the back (``side`` 1) or front (``side`` -1) wall."""
    from build123d import Plane

    # The title starts on the wall's surface and reads left to right when facing it.
    wall = Plane(
        origin=(0.0, side * y, z_center),
        x_dir=(-side, 0.0, 0.0),
        z_dir=(0.0, side, 0.0),
    )
    return [
        wall * region
        for region in extrude_dxf(_logo_path(), amount=-depth, **_logo_scale(height, width))
    ]


def _logo_path() -> Path:
    return Path(str(files("print_models.assets.logos").joinpath(_LOGO_FILE)))


def _logo_scale(height: float, width: float) -> dict[str, float]:
    return {"x_scale": width / _LOGO_ASPECT, "y_scale": height}


def _short_side_slogan_cutter(
    *, side: float, x: float, z_center: float, size: float, depth: float
) -> list[Part]:
    """Build the slogan for the outside of the right (``side`` 1) or left (``side`` -1) wall."""
    from build123d import FontStyle, Plane, Pos, Text, extrude

    wall = Plane(
        origin=(side * x, 0.0, z_center),
        x_dir=(0.0, side, 0.0),
        z_dir=(side, 0.0, 0.0),
    )
    line_spacing = size * _SLOGAN_LINE_SPACING
    first_line_y = line_spacing * (len(_SLOGAN_LINES) - 1) / 2.0
    return [
        extrude(
            wall
            * Pos(0.0, first_line_y - index * line_spacing)
            * Text(
                line,
                size,
                font_path=str(_slogan_font_path()),
                font_style=FontStyle.BOLD,
                align=None,
            ),
            amount=-depth,
        )
        for index, line in enumerate(_SLOGAN_LINES)
    ]


def _slogan_font_path() -> Path:
    return Path(str(files("print_models.assets.fonts").joinpath("Fraunces144pt-Black.otf")))
