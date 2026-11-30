from pathlib import Path
import json
import unittest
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


if __name__ == "__main__":
    unittest.main()
