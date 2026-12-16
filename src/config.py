"""Recorder-owned private state; no website or credentials are configured."""

import os
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

STATE_DIRECTORY = Path(
    os.getenv("XDG_STATE_HOME", str(Path.home() / ".local" / "state"))
).expanduser().resolve() / "record-flow"
