"""Model catalog used by the export CLI."""

from __future__ import annotations

from importlib import import_module
from types import ModuleType

MODEL_MODULES = (
    "print_models.models.dutch_blitz_storage_box",
    "print_models.models.five_crowns_storage_box",
    "print_models.models.monopoly_deal_storage_box",
    "print_models.models.ratchet_toothpaste_tube_squeezer",
    "print_models.models.oxo_ice_cream_scoop_trigger_keeper",
    "print_models.models.platypus_quickdraw_backflush_adapter",
    "print_models.models.charybdis_trackball_mount",
    "print_models.models.charybdis_nano_case",
    "print_models.models.gridfinity_box",
    "print_models.models.gridfinity_irregular_box",
    "print_models.models.gridfinity_sloped_tray",
    "print_models.models.gridfinity_cup_holder",
    "print_models.models.gridfinity_spice_jar_holder",
    "print_models.models.gridfinity_spice_combo_holder",
    "print_models.models.gridfinity_whiskey_snifter",
    "print_models.models.gridfinity_small_snifter",
    "print_models.models.gridfinity_double_jigger",
    "print_models.models.gridfinity_oxo_angled_jigger",
    "print_models.models.gridfinity_tea_cup",
    "print_models.models.gridfinity_shot_glass",
    "print_models.models.gridfinity_oxo_cocktail_strainer",
    "print_models.models.gridfinity_large_strainer",
    "print_models.models.gridfinity_hawthorne_strainer",
    "print_models.models.gridfinity_silverware_set",
    "print_models.models.gridfinity_teaspoon",
    "print_models.models.gridfinity_exact_fit_baseplate",
    "print_models.models.gridfinity_shims",
)


def cad_library(module: ModuleType) -> str:
    """Name the CAD library a model uses. CadQuery is the default until every model is ported."""
    return getattr(module, "CAD_LIBRARY", "cadquery")


def group_by_library(models: dict[str, ModuleType]) -> dict[str, list[str]]:
    """Group model names by CAD library, because each library needs its own process."""
    groups: dict[str, list[str]] = {}
    for name, module in models.items():
        groups.setdefault(cad_library(module), []).append(name)
    return groups


def load_models() -> dict[str, ModuleType]:
    """Load all registered model modules by their public NAME."""
    models: dict[str, ModuleType] = {}

    for module_path in MODEL_MODULES:
        module = import_module(module_path)
        name = module.NAME
        models[name] = module

    return models
