import asyncio
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

from cpython_upystore_install import EnvironmentMixin


class StorageTests(EnvironmentMixin, unittest.TestCase):

    def test_legacy_runtime_uses_framework_install(self):
        calls = []
        self.manager.install_mpk = lambda *args: calls.append(args)
        asyncio.run(self.install.extract_package("archive.mpk", "stage/com.example.upgrade", "com.example.upgrade"))
        self.assertEqual(calls, [("archive.mpk", "stage/com.example.upgrade")])

    def test_extent_extraction_preserves_bytes_and_reports_progress(self):
        payload = b"test" * 3000
        Path("archive.mpk").write_bytes(payload)
        streams = []
        progress = []
        events = []
        real_open = open

        def tracked_open(path, *args, **kwargs):
            value = real_open(path, *args, **kwargs)
            if path == "archive.mpk":
                streams.append(value)
            return value

        async def report(phase, percent):
            progress.append((phase, percent))

        async def reserve(length, align, defrag_first, progress):
            self.assertTrue(all(stream.closed for stream in streams))
            self.assertTrue(defrag_first)
            await progress(0, 0)
            return (length, align)

        class Extractor:
            def __init__(inner, destination, expected_app_name, free_space_limit):
                self.assertEqual(expected_app_name, "com.example.upgrade")
                inner.chunks = []
                events.append(inner)

            async def feed_async(inner, chunk, handler):
                inner.chunks.append(chunk)
                if len(inner.chunks) == 1:
                    self.assertEqual(await handler(64, 1), (64, 1))

            def finish(inner):
                self.assertEqual(b"".join(inner.chunks), payload)

        extent = types.SimpleNamespace(open_writer=reserve)
        module = types.ModuleType("mpos.content.streaming_unzip")
        module.StreamingUnzip = Extractor
        with patch.object(self.mpos, "extent", extent, create=True), patch.dict(sys.modules, {module.__name__: module}), patch.object(self.install, "open", tracked_open, create=True):
            asyncio.run(self.install.extract_package("archive.mpk", "stage/com.example.upgrade", "com.example.upgrade", report))
        self.assertEqual(progress, [(0, 0)])
        self.assertTrue(all(stream.closed for stream in streams))
        self.assertEqual(len(events), 1)

    def test_failed_async_extraction_closes_archive(self):
        Path("archive.mpk").write_bytes(b"bytes")
        streams = []
        real_open = open

        def tracked_open(*args):
            value = real_open(*args)
            streams.append(value)
            return value

        class Extractor:
            def __init__(inner, *args, **kwargs):
                pass

            async def feed_async(inner, *args):
                raise OSError("No contiguous flash space")

        module = types.ModuleType("mpos.content.streaming_unzip")
        module.StreamingUnzip = Extractor
        with patch.object(self.mpos, "extent", object(), create=True), patch.dict(sys.modules, {module.__name__: module}), patch.object(self.install, "open", tracked_open, create=True):
            with self.assertRaisesRegex(OSError, "contiguous"):
                asyncio.run(self.install.extract_package("archive.mpk", "stage/com.example.upgrade", "com.example.upgrade"))
        self.assertTrue(streams)
        self.assertTrue(all(stream.closed for stream in streams))


if __name__ == "__main__":
    unittest.main()
