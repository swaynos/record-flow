"""Regression checks for checkout-independent recorder ownership."""

import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import config
import record_flow


class MigrationTests(unittest.TestCase):
    def test_configuration_has_no_ea_automation_settings(self):
        for setting in ("SOLVE_DAILY_CHALLENGES", "PACK_NAMES", "OPENAI_API_KEY"):
            self.assertFalse(hasattr(config, setting))

    def test_private_state_and_cli_resolve_outside_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            env = {**os.environ, "XDG_STATE_HOME": directory}
            result = subprocess.run(
                [sys.executable, "-B", str(ROOT / "src" / "record_flow.py"), "_desktop-info"],
                cwd=directory, env=env, capture_output=True, text=True, check=True,
            )
            info = json.loads(result.stdout)
            self.assertEqual(info["projectRoot"], str(ROOT))
            self.assertEqual(
                Path(info["socketPath"]),
                Path(directory).resolve() / "record-flow" / "service" / "control.sock",
            )

    def test_runtime_modules_belong_to_this_checkout(self):
        for module in (config, record_flow):
            self.assertTrue(Path(module.__file__).resolve().is_relative_to(ROOT))

    def test_build_and_service_use_same_socket_namespace(self):
        build = (ROOT / "scripts" / "build-record-flow.sh").read_text()
        self.assertIn('$STATE_HOME/record-flow/service/control.sock', build)
        self.assertEqual(record_flow.STATE_DIRECTORY, config.STATE_DIRECTORY / "service")
        self.assertIn("<string>com.recordflow.app</string>", build)

    def test_native_bundle_points_to_this_service_when_built(self):
        info = ROOT / ".build" / "RecordFlow.app" / "Contents" / "Info.plist"
        if not info.exists():
            self.skipTest("Native build checked separately on macOS.")
        with info.open("rb") as file:
            bundle = plistlib.load(file)
        self.assertEqual(bundle["RecordFlowSocketPath"], str(record_flow.SOCKET_PATH))
        self.assertEqual(bundle["CFBundleIdentifier"], "com.recordflow.app")


if __name__ == "__main__":
    unittest.main()
