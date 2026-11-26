"""Unit and command-line integration tests for Smart Device Manager."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import smart_device_manager as app


class DeviceManagerTests(unittest.TestCase):
    def test_find_device_is_case_insensitive(self):
        records = [{"name": "Smart Light A1", "room": "101", "status": "offline"}]
        self.assertEqual(app.find_device(records, "smart light a1"), records[0])

    def test_find_device_returns_none_when_missing(self):
        self.assertIsNone(app.find_device([], "Unknown"))

    def test_save_and_load_round_trip(self):
        records = [{"name": "Projector B2", "room": "202", "status": "online"}]
        original_path = app.DATA_FILE
        try:
            with tempfile.TemporaryDirectory() as folder:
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

    def run_cli(self, user_input, initial_data=None):
        """Run the real menu program in an isolated temporary directory."""
        with tempfile.TemporaryDirectory() as folder:
            workdir = Path(folder)
            source = Path(app.__file__).resolve()
            (workdir / "smart_device_manager.py").write_text(
                source.read_text(encoding="utf-8"), encoding="utf-8"
            )
            if initial_data is not None:
                (workdir / "devices.json").write_text(initial_data, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "smart_device_manager.py"],
                input=user_input,
                text=True,
                capture_output=True,
                cwd=workdir,
                timeout=10,
                check=False,
            )

    def test_blank_room_is_rejected(self):
        result = self.run_cli("1\nProjector B2\n\n5\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Both device name and room are required.", result.stdout)

    def test_update_unknown_device_is_rejected(self):
        result = self.run_cli("2\nUnknown Device\n5\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Device not found.", result.stdout)

    def test_empty_inventory_message(self):
        result = self.run_cli("3\n5\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("No devices are registered.", result.stdout)

    def test_invalid_menu_option_is_rejected(self):
        result = self.run_cli("9\n5\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Invalid menu option. Enter a number from 1 to 5.", result.stdout)

    def test_malformed_json_is_handled(self):
        result = self.run_cli("5\n", initial_data="{invalid json")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Warning: could not read saved data", result.stdout)
        self.assertIn("BRIGHT MINDS ACADEMY - DEVICE MANAGER", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
