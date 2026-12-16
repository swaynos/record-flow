"""Opt-in real-microphone smoke check; no narration or audio inspection.

Run directly only with explicit microphone-recording authorization:
    .venv/bin/python -B tests/macos/test_microphone_stream.py
"""

from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import wave

import test_record_flow_ui as harness

sys.path.insert(0, str(harness.ROOT / "src"))
from recording.validation import verify_recording


def main():
    os.umask(0o077)
    # Do not trust a helper compiled before the standalone bundle-ID migration.
    harness.invoke([
        "/usr/bin/swiftc", "-parse-as-library", "-O",
        str(harness.ROOT / "tests/macos/record_flow_ui.swift"),
        "-o", str(harness.UI_DRIVER),
    ], timeout=120)
    harness.require(
        harness.ui("running-apps").get("count") == 0,
        "Close the existing Record Flow controller before this isolated check.",
    )
    run_dir = harness.ROOT / "recordings" / (
        "mic-check-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    )
    run_dir.mkdir(mode=0o700, parents=True)
    fixture = None
    watchdog = None
    app_pids = []
    socket_path = run_dir / "fixture.sock"
    report = {"scope": "real microphone stream validity; no listening or transcription"}
    try:
        fixture, socket_path, _metadata, _root = harness.launch_fixture(run_dir)
        harness.wait_status(
            socket_path, lambda status: status.get("state") == "ready",
            "the disposable local browser fixture", timeout=30,
        )
        harness.launch_app(socket_path)
        pid = harness.wait_for_single_app()
        app_pids.append(pid)
        # Separate process bounds microphone capture even if this driver is interrupted.
        watchdog = subprocess.Popen(
            [
                str(harness.PYTHON),
                str(harness.ROOT / "tests/macos/safety_watchdog.py"),
                "--pid", str(pid), "--socket", str(socket_path),
                "--seconds", "35", "--evidence", str(run_dir / "watchdog.json"),
            ],
            cwd=harness.ROOT,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        selection = harness.ui("select-audio-input", "System Default")
        print(json.dumps({"audioSelection": selection}), flush=True)
        started = harness.ui("click-dock", "New Recording")
        print(json.dumps({"startControl": started}), flush=True)
        harness.wait_for_recording(socket_path, timeout=15)
        # Deliberately capture a bounded short sample, without requiring speech.
        time.sleep(5)
        stopped = harness.ui("click-stop")
        print(json.dumps({"stopControl": stopped}), flush=True)
        saved = harness.wait_for_save(socket_path, timeout=25)
        directory = Path(saved["outputDirectory"])
        report["outputDirectory"] = str(directory)
        report["recordingValidation"] = verify_recording(directory)
        audio = directory / "commentary.wav"
        with wave.open(str(audio), "rb") as stream:
            report["audio"] = {
                "codec": "pcm_s16le",
                "channels": stream.getnchannels(),
                "sampleRate": stream.getframerate(),
                "sampleWidthBytes": stream.getsampwidth(),
                "sampleFrames": stream.getnframes(),
                "durationSeconds": stream.getnframes() / stream.getframerate(),
                "bytes": audio.stat().st_size,
            }
        harness.require(
            report["audio"]["sampleFrames"] > 0
            and report["audio"]["channels"] > 0
            and report["audio"]["sampleRate"] > 0
            and report["audio"]["sampleWidthBytes"] == 2,
            "The WAV must contain nonempty 16-bit PCM audio.",
        )
        probe = harness.invoke([
            "ffprobe", "-v", "error", "-select_streams", "a:0", "-count_frames",
            "-show_entries", "stream=codec_name,sample_rate,channels,nb_read_frames",
            "-of", "json", str(audio),
        ])
        report["audioProbe"] = json.loads(probe.stdout)
        streams = report["audioProbe"].get("streams", [])
        harness.require(
            len(streams) == 1
            and streams[0].get("codec_name") == "pcm_s16le"
            and int(streams[0].get("nb_read_frames", 0)) > 0,
            "FFprobe did not find decodable PCM audio frames.",
        )
        harness.invoke([
            "ffmpeg", "-hide_banner", "-v", "error", "-xerror",
            "-i", str(audio), "-map", "0:a:0", "-f", "null", "-",
        ])
        report["fullAudioDecode"] = "pass"
        report["microphoneStateAfterSave"] = saved.get("audio")
        harness.ui("click-dock", "Close Browser Session")
        fixture.wait(timeout=15)
        harness.wait_until(
            "the native controller to exit",
            lambda: harness.ui("running-apps").get("count") == 0,
            timeout=10,
        )
        report["closure"] = {
            "fixtureExitCode": fixture.returncode,
            "controllerRunning": False,
            "socketPresent": socket_path.exists(),
        }
        report["valid"] = True
        return report
    finally:
        harness.safe_close_fixture(app_pids, fixture, socket_path)
        harness.stop_owned_process(watchdog)


if __name__ == "__main__":
    try:
        result = main()
    except Exception as error:
        print(f"Microphone stream check failed ({type(error).__name__}): {error}", file=sys.stderr)
        raise SystemExit(1) from None
    print(json.dumps(result, indent=2))
