#!/usr/bin/env python3
"""Downloads the official Reimagined resource pack and converts it for Horizon.

Example: python3 convert.py
         python3 convert.py my-pack.zip -o converted.zip
"""
import argparse
import copy
import hashlib
import io
import json
import re
import sys
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path

# Reimagined is all rights reserved, so this project ships no pack files: the official one is
# downloaded from its author's Modrinth page and changed only on the player's computer.
PACK_URL = "https://cdn.modrinth.com/data/ta5dy0aA/versions/3tFrhmJ5/%C2%A7aReimagined%C2%A70_%C2%A78%5Bv1.63.7%5D%C2%A70.zip"
PACK_SHA512 = (
    "2bd746f3c2f6c2f804ba69d5238e0effee1425b1d03b90631b2c8cda19a5f470"
    "cea9161f228b084b2368e147a4618f8b6e4cec56c5971590e727828958e42f8b"
)
DEFAULT_OUTPUT = Path("Reimagined_v1.63.7-horizon.zip")

# The pack formats Horizon Translator 1.0.10 wrote for this pack.
MIN_FORMAT = 15
MAX_FORMAT = 999

# Horizon reads strict JSON, and this pack has comment lines in some of its files.
COMMENT_LINE = re.compile(rb"^([ \t]*)(?:##|//)[^\r\n]*", re.MULTILINE)

# Minecraft refuses names with spaces, and Horizon uses other names for these files.
RENAMED = {
    "assets/minecraft/textures/block/grass.png": "assets/minecraft/textures/block/grass_block.png",
    "assets/minecraft/textures/block/purpur_pillar.png": "assets/minecraft/textures/block/purpur_pillar_side.png",
    "assets/minecraft/textures/block/quartz_pillar.png": "assets/minecraft/textures/block/quartz_pillar_side.png",
}
# Armor textures moved to a new folder; the old files stay for the models that still use them.
ARMOR = "assets/minecraft/textures/models/armor/"
EQUIPMENT = "assets/minecraft/textures/entity/equipment/"
COPIED = {
    ARMOR + "vanilla/iron_layer_1.png": EQUIPMENT + "humanoid/vanilla/iron.png",
    ARMOR + "vanilla/iron_layer_2.png": EQUIPMENT + "humanoid_leggings/vanilla/iron.png",
    ARMOR + "dev/gold_layer_2.png": EQUIPMENT + "humanoid_leggings/dev/gold.png",
}
# Files the game does not look up by resource name keep theirs.
UNNAMED_FILE = re.compile(r"/optifine/|\.txt$")
# Points the models at the renamed grass texture.
GRASS_REFERENCE = re.compile(rb'(block/grass)"')


class ConversionError(Exception):
    """A problem the player can act on. Example: raise ConversionError("pack.zip not found")"""


def fetch_url(url: str) -> bytes:
    """Downloads a file. Example: fetch_url(PACK_URL)"""
    request = urllib.request.Request(url, headers={"User-Agent": "reimagined-horizon"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def download_pack(fetch: Callable[[str], bytes], url: str, sha512: str) -> bytes:
    """Downloads the pack and checks it. Example: download_pack(fetch_url, PACK_URL, PACK_SHA512)"""
    try:
        pack = fetch(url)
    except OSError as error:
        raise ConversionError(f"could not download {url}: {error}") from error
    found = hashlib.sha512(pack).hexdigest()
    if found != sha512:
        raise ConversionError(f"the download is not the expected file: SHA-512 {found}, expected {sha512}")
    return pack


def convert_metadata(content: bytes) -> bytes:
    """Declares the formats Horizon accepts in pack.mcmeta. Example: convert_metadata(b'{"pack": {}}')"""
    metadata = json.loads(content)
    metadata["pack"] |= {
        "pack_format": MIN_FORMAT,
        "min_format": [MIN_FORMAT, 0],
        "max_format": [MAX_FORMAT, 0],
        "supported_formats": {"min_inclusive": MIN_FORMAT, "max_inclusive": MAX_FORMAT},
    }
    return json.dumps(metadata, indent=2, sort_keys=True, ensure_ascii=False).encode()


def convert_name(name: str) -> str:
    """Returns the name a file has in the converted pack. Example: convert_name("assets/a b.png")  # "assets/a_b.png" """
    if name in RENAMED:
        return RENAMED[name]
    if name.startswith("assets/") and not UNNAMED_FILE.search(name):
        return name.replace(" ", "_").lower()
    return name


def convert_file(name: str, content: bytes) -> bytes:
    """Converts the content of one file. Example: convert_file("a.json", b"##note")  # b"" """
    if name == "pack.mcmeta":
        return convert_metadata(content)
    if not name.endswith(".json"):
        return content
    if name.startswith("assets/minecraft/models/"):
        content = GRASS_REFERENCE.sub(rb'\1_block"', content)
    return COMMENT_LINE.sub(rb"\1", content)


def convert_pack(pack: bytes) -> bytes:
    """Returns the pack converted for Horizon. Example: convert_pack(Path("pack.zip").read_bytes())"""
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(pack)) as source, zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as converted:
        for entry in source.infolist():
            content = convert_file(entry.filename, source.read(entry))
            # A copy, because changing the entry would corrupt later reads of the source.
            renamed = copy.copy(entry)
            renamed.filename = convert_name(entry.filename)
            converted.writestr(renamed, content)
            if entry.filename in COPIED:
                converted.writestr(COPIED[entry.filename], content)
    return output.getvalue()


def read_pack(path: Path | None) -> bytes:
    """Reads the given pack, or downloads the official one. Example: read_pack(Path("pack.zip"))"""
    if path is None:
        print("Downloading Reimagined v1.63.7 from Modrinth (about 36 MB)...")
        return download_pack(fetch_url, PACK_URL, PACK_SHA512)
    try:
        return path.read_bytes()
    except OSError as error:
        raise ConversionError(f"could not read {path}: {error}") from error


def write_converted_pack(source: Path | None, output: Path) -> None:
    """Writes the converted pack to a new file. Example: write_converted_pack(None, Path("converted.zip"))"""
    if output.exists():
        raise ConversionError(f"{output} already exists; delete it or choose another name with -o")
    pack = read_pack(source)
    try:
        converted = convert_pack(pack)
    except (zipfile.BadZipFile, KeyError, ValueError) as error:
        raise ConversionError(f"{source or PACK_URL} is not a valid resource pack .zip: {error}") from error
    output.write_bytes(converted)


def main() -> int:
    """Runs the command line. Example: sys.exit(main())"""
    parser = argparse.ArgumentParser(description="Converts the Reimagined resource pack for Horizon.")
    parser.add_argument("pack", nargs="?", type=Path, help="your own Reimagined .zip (default: download the official one)")
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT, help="file to create")
    options = parser.parse_args()
    try:
        write_converted_pack(options.pack, options.output)
    except ConversionError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Done: {options.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
