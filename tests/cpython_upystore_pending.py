from pathlib import Path
import json
import unittest
import asyncio
import shutil
from unittest.mock import patch
import cpython_upystore_install as previous
from cpython_upystore_install import EnvironmentMixin


class ReceiptTests(EnvironmentMixin, unittest.TestCase):
    def test_removed_app_same_version_revision_is_not_an_update(self):
        self.manager.is_update_available = lambda *args: False
        self.install.write_receipt("com.test.removed", {"source": "upystore", "version": "1.0.0", "revision": 1})
        self.assertFalse(self.install.update_available("com.test.removed", "1.0.0", 2, "upystore"))

    def test_missing_files_override_a_stale_manager_update_result(self):
        self.manager.is_update_available = lambda *args: True
        self.assertFalse(self.install.update_available("com.test.removed", "2.0.0", 2, "upystore"))

    def test_removed_app_does_not_import_an_old_foreign_receipt(self):
        self.manager.is_update_available = lambda *args: False
        path = Path(self.install.PREVIOUS_RECEIPTS_DIR)
        path.mkdir(parents=True)
        (path / "com.test.removed.json").write_text(json.dumps({"source": "upystore", "version": "1.0.0", "revision": 1}))
        self.assertFalse(self.install.update_available("com.test.removed", "1.0.0", 2, "upystore"))
        self.assertFalse(Path(self.install.RECEIPTS_DIR, "com.test.removed.json").exists())

    def _remove_during_update(self, phase):
        app = previous.InstallationTests.prepare_archive(self)
        destination = Path("apps/" + app.fullname)
        self.manifest(destination)
        if phase == "details":
            original = self.install.fetch_details
            async def interrupt(*args):
                result = await original(*args)
                await asyncio.sleep(0)
                shutil.rmtree(destination)
                return result
            owner, name = self.install, "fetch_details"
        elif phase == "download":
            original = self.mpos.DownloadManager.download_url
            async def interrupt(*args, **kwargs):
                result = await original(*args, **kwargs)
                shutil.rmtree(destination)
                return result
            owner, name = self.mpos.DownloadManager, "download_url"
        else:
            original = self.install.extract_package
            async def interrupt(*args, **kwargs):
                result = await original(*args, **kwargs)
                shutil.rmtree(destination)
                return result
            owner, name = self.install, "extract_package"
        with patch.object(owner, name, interrupt):
            with self.assertRaisesRegex(RuntimeError, "no longer installed"):
                asyncio.run(self.install.install_package(app, update_only=True))
        self.assertFalse(destination.exists())
        self.assertFalse(self.install._INSTALLING)
        self.assertEqual(list(Path(self.install.WORK_DIR, "stage").iterdir()), [])
        self.assertEqual(list(Path(self.install.WORK_DIR, "backup").iterdir()), [])

    def test_update_only_rejects_uninstall_during_details(self):
        self._remove_during_update("details")

    def test_update_only_rejects_uninstall_during_download(self):
        self._remove_during_update("download")

    def test_update_only_rechecks_after_extraction(self):
        self._remove_during_update("extraction")

    def test_update_only_keeps_valid_installed_update_working(self):
        app = previous.InstallationTests.prepare_archive(self)
        self.manifest(Path("apps/" + app.fullname))
        receipt = asyncio.run(self.install.install_package(app, update_only=True))
        self.assertEqual(receipt["version"], "1.1.0")



if __name__ == "__main__":
    unittest.main()
