"""Site-independent startup and browser health contracts."""

import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from selenium.common.exceptions import WebDriverException

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import config
import record_flow


class SiteAgnosticTests(unittest.TestCase):
    def test_configuration_has_no_site_or_credential_settings(self):
        for name in (
            "APP_URL", "APP_ORIGIN", "AUTH_ORIGINS", "EMAIL", "PASSWORD",
            "COOKIES_FILE", "LEGACY_COOKIES_FILE", "GMAIL_EA_VERIFICATION",
        ):
            self.assertFalse(hasattr(config, name), name)

    def test_recorder_does_not_import_site_adapters(self):
        self.assertFalse(hasattr(record_flow, "login"))
        for name in ("login", "gmail_verification"):
            self.assertIsNone(importlib.util.find_spec(name))

    def test_browser_launches_blank_without_credentials_or_environment_file(self):
        from browser_session import create_driver

        with patch.dict(os.environ, {}, clear=True):
            with patch("browser_session.WebDriver") as chrome:
                driver = create_driver()
        self.assertIs(driver, chrome.return_value)
        chrome.return_value.get.assert_called_once_with("about:blank")
        options = chrome.call_args.kwargs["options"]
        self.assertFalse(any("user-data-dir" in arg for arg in options.arguments))

    def test_browser_initialization_failure_closes_owned_driver(self):
        from browser_session import create_driver

        with patch("browser_session.WebDriver") as chrome:
            chrome.return_value.get.side_effect = WebDriverException("private details")
            with self.assertRaises(WebDriverException):
                create_driver()
            chrome.return_value.quit.assert_called_once()

    def test_session_health_does_not_require_site_authentication(self):
        with tempfile.TemporaryDirectory() as directory:
            driver = Mock()
            driver.window_handles = ["neutral"]
            driver.current_window_handle = "neutral"
            service = record_flow.RecorderService(
                driver, Path(directory) / "recordings", Path(directory) / "status.json",
            )
            service.set_startup("ready")
            self.assertEqual(service.handle({"command": "check-session"})["service"], "ready")
            self.assertNotIn("appUrl", service.public_status())
            driver.execute_script.assert_not_called()
            driver.window_handles = []
            with self.assertRaisesRegex(record_flow.RecorderServiceError, "closed"):
                service.handle({"command": "check-session"})


if __name__ == "__main__":
    unittest.main()
