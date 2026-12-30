"""Download the upstream Charybdis Nano meshes used as local validation baselines.

The files are pinned to exact commits and saved under ``exports/source/``, which Git ignores.
Bastard Keyboards publishes its files under CC BY-NC-SA 4.0. The lens adapter repository states no
license, so keep its files local.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "exports" / "source" / "charybdis_nano"
CHARYBDIS = "Bastardkb/Charybdis/f6a393afe966de7f1355c0db26ab44f36ced4129/files"
SKELETYL = "Bastardkb/Skeletyl/2bfc1e62f9759e867b8f6fb192b5e74bfd8a0378"
SENSOR_BOARD = "victorlucachi/charybdis-pmw3610-breakout/nicenano"

REFERENCES = {
    "right_case.3mf": f"{CHARYBDIS}/3x5 nano/charybdisnano_v3_v1.3mf",
    "right_plate_flush.stl": f"{CHARYBDIS}/3x5 nano/plates/alien_flush_v1_3.stl",
    "trackball_top.stl": f"{CHARYBDIS}/3x5 nano/adapter_v2_top_v75.stl",
    "trackball_bottom_btu.stl": f"{CHARYBDIS}/mods/btu/adapter_btu_bottom_v32.stl",
    "btu_socket_2_5mm.stl": f"{CHARYBDIS}/mods/static-bearing/printable_btu_2.5mm_ball.stl",
    "sensor_cover.stl": f"{CHARYBDIS}/sensor_cover_v51.stl",
    "audiojack_adapter.stl": f"{CHARYBDIS}/splinktegrated adapters/audiojack.stl",
    "left_case_unmirrored.3mf": f"{SKELETYL}/V4/case_v5.3mf",
    "left_plate_flush_unmirrored.stl": f"{SKELETYL}/V4/plates/plate_flush_v2_4.stl",
    "lens_adapter.stl": f"{SENSOR_BOARD}/lens_adapter/pmw3610_charybdis_adapter.stl",
}


def download(item: tuple[str, str]) -> str:
    """Save one reference unless it is already present."""
    filename, source = item
    target = OUTPUT_DIR / filename
    if target.exists():
        return f"kept {filename}"
    with urlopen(f"https://raw.githubusercontent.com/{quote(source)}", timeout=30) as response:
        target.write_bytes(response.read())
    return f"downloaded {filename}"


def main() -> None:
    """Download every missing reference in parallel."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for message in pool.map(download, REFERENCES.items()):
            print(message)


if __name__ == "__main__":
    main()
