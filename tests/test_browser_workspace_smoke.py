"""Regression for choosing the runner's packaged browser with its sandbox intact."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("browser_workspace_smoke",ROOT/"tests/browser_workspace_smoke.py")
smoke=importlib.util.module_from_spec(spec);spec.loader.exec_module(smoke)

class BrowserSelection(unittest.TestCase):
    def test_packaged_google_chrome_precedes_raw_chromium(self):
        available={"google-chrome":"/usr/bin/google-chrome","chromium":"/usr/bin/chromium"}
        with patch.dict(smoke.os.environ,{},clear=True),patch.object(smoke.shutil,"which",side_effect=available.get):
            self.assertEqual(smoke.chromium(),"/usr/bin/google-chrome")
    def test_explicit_path_still_honored(self):
        with patch.dict(smoke.os.environ,{"ROUND_TABLE_CHROME":"/explicit/chrome"},clear=True):
            self.assertEqual(smoke.chromium(),"/explicit/chrome")
    def test_chromium_available_when_packaged_browser_absent(self):
        with patch.dict(smoke.os.environ,{},clear=True),patch.object(smoke.shutil,"which",side_effect={"chromium":"/usr/bin/chromium"}.get):
            self.assertEqual(smoke.chromium(),"/usr/bin/chromium")
