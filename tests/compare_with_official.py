"""Proves the conversion added no content of its own. Usage: python3 tests/compare_with_official.py converted.zip"""
import io
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import convert  # noqa: E402

TEXT_FILES = (".json", ".mcmeta")


def read_entries(pack: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(pack)) as archive:
        return {entry.filename: archive.read(entry) for entry in archive.infolist() if not entry.is_dir()}


def main() -> int:
    official = read_entries(convert.download_pack(convert.fetch_url, convert.PACK_URL, convert.PACK_SHA512))
    converted = read_entries(Path(sys.argv[1]).read_bytes())
    contents = set(official.values())
    edited = sorted(name for name, content in converted.items() if content not in contents)
    unexpected = [name for name in edited if not name.endswith(TEXT_FILES)]
    print("Edited text files:", *edited, sep="\n  ")
    print("New names:", *sorted(converted.keys() - official.keys()), sep="\n  ")
    print(f"{len(official)} official files, {len(converted)} converted, {len(edited)} edited, unexpected: {unexpected}")
    return int(bool(unexpected))


if __name__ == "__main__":
    sys.exit(main())
