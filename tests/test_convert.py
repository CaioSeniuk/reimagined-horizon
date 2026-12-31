"""Run with: python3 -m unittest"""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import convert

METADATA = b'{"pack": {"min_format": 1, "description": "x"}, "overlays": {}}'


def build_pack(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as pack:
        for name, content in files.items():
            pack.writestr(name, content)
    return buffer.getvalue()


def convert_files(files: dict[str, bytes]) -> dict[str, bytes]:
    converted = convert.convert_pack(build_pack({"pack.mcmeta": METADATA} | files))
    with zipfile.ZipFile(io.BytesIO(converted)) as pack:
        return {name: pack.read(name) for name in pack.namelist() if name != "pack.mcmeta"}


class FakePackServer:
    """Stands in for Modrinth."""

    def __init__(self, content: bytes, error: OSError | None = None) -> None:
        self.content = content
        self.error = error

    def fetch(self, url: str) -> bytes:
        if self.error:
            raise self.error
        return self.content


class ConvertPackTest(unittest.TestCase):
    def test_metadata_declares_horizon_formats_and_keeps_the_rest(self) -> None:
        metadata = json.loads(convert.convert_metadata(METADATA))
        self.assertEqual(metadata["pack"]["min_format"], [convert.MIN_FORMAT, 0])
        self.assertEqual(metadata["pack"]["description"], "x")
        self.assertIn("overlays", metadata)

    def test_comment_lines_leave_json_but_not_other_files(self) -> None:
        files = {"assets/a.json": b'{\n  ## note\n  "url": "http://x"\n}', "assets/a.fsh": b"## kept"}
        expected = {"assets/a.json": b'{\n  \n  "url": "http://x"\n}', "assets/a.fsh": b"## kept"}
        self.assertEqual(convert_files(files), expected)

    def test_resource_names_lose_spaces_but_optifine_names_do_not(self) -> None:
        kept = "assets/minecraft/optifine/ctm/New folder/0.png"
        self.assertEqual(set(convert_files({"assets/New a.png": b"1", kept: b"2"})), {"assets/new_a.png", kept})

    def test_grass_texture_and_its_references_are_renamed(self) -> None:
        model = "assets/minecraft/models/item/grass.json"
        files = convert_files({"assets/minecraft/textures/block/grass.png": b"1", model: b'{"l": "block/grass"}'})
        self.assertEqual(files["assets/minecraft/textures/block/grass_block.png"], b"1")
        self.assertEqual(files[model], b'{"l": "block/grass_block"}')

    def test_armor_is_copied_and_kept(self) -> None:
        old, new = next(iter(convert.COPIED.items()))
        self.assertEqual(convert_files({old: b"1"}), {old: b"1", new: b"1"})


class DownloadPackTest(unittest.TestCase):
    def test_returns_verified_pack(self) -> None:
        sha512 = hashlib.sha512(b"pack").hexdigest()
        self.assertEqual(convert.download_pack(FakePackServer(b"pack").fetch, "url", sha512), b"pack")

    def test_rejects_unexpected_content(self) -> None:
        with self.assertRaisesRegex(convert.ConversionError, "expected abc"):
            convert.download_pack(FakePackServer(b"other").fetch, "url", "abc")

    def test_reports_network_failure(self) -> None:
        with self.assertRaisesRegex(convert.ConversionError, "offline"):
            convert.download_pack(FakePackServer(b"", OSError("offline")).fetch, "url", "abc")


class WriteConvertedPackTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name, "pack.zip")
        self.output = Path(folder.name, "converted.zip")

    def assert_rejected(self, message: str) -> None:
        with self.assertRaisesRegex(convert.ConversionError, message):
            convert.write_converted_pack(self.source, self.output)

    def test_writes_new_file_and_keeps_source(self) -> None:
        original = build_pack({"pack.mcmeta": METADATA})
        self.source.write_bytes(original)
        convert.write_converted_pack(self.source, self.output)
        self.assertTrue(zipfile.is_zipfile(self.output))
        self.assertEqual(self.source.read_bytes(), original)

    def test_never_overwrites(self) -> None:
        self.output.write_bytes(b"mine")
        self.assert_rejected("already exists")
        self.assertEqual(self.output.read_bytes(), b"mine")

    def test_rejects_file_that_is_not_a_pack(self) -> None:
        self.source.write_bytes(b"text")
        self.assert_rejected("not a valid resource pack")

    def test_reports_missing_file(self) -> None:
        self.assert_rejected("could not read")


if __name__ == "__main__":
    unittest.main()
