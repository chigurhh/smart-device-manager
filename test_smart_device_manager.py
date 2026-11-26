"""Basic automated checks for Smart Device Manager helper functions."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import smart_device_manager as app


class DeviceManagerTests(unittest.TestCase):
    def test_find_device_is_case_insensitive(self):
        records = [{"name": "Smart Light A1", "room": "101", "status": "offline"}]
        self.assertEqual(app.find_device(records, "smart light a1"), records[0])

    def test_find_device_returns_none_when_missing(self):
        self.assertIsNone(app.find_device([], "Unknown"))

    def test_save_and_load_round_trip(self):
        records = [{"name": "Projector B2", "room": "202", "status": "online"}]
        with tempfile.TemporaryDirectory() as folder:
            original_path = app.DATA_FILE
            try:
                app.DATA_FILE = Path(folder) / "devices.json"
                self.assertTrue(app.save_devices(records))
                self.assertEqual(app.load_devices(), records)
            finally:
                app.DATA_FILE = original_path

    def test_load_missing_file_returns_empty_list(self):
        original_path = app.DATA_FILE
        try:
            with tempfile.TemporaryDirectory() as folder:
                app.DATA_FILE = Path(folder) / "missing.json"
                self.assertEqual(app.load_devices(), [])
        finally:
            app.DATA_FILE = original_path


if __name__ == "__main__":
    unittest.main()
