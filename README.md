# record-flow
A macOS utility for recording narrated browser workflows with viewport video, microphone audio, and privacy-filtered interaction logs

## Install

Requires macOS, Google Chrome, Python `3.15.2` (see `.python-version`),
FFmpeg/FFprobe on `PATH`, and Apple's Swift command-line tools for the native
build. From this repository:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
./scripts/build-record-flow.sh
.venv/bin/python src/record_flow.py doctor
```

This utility is standalone and site-agnostic. Record human-operated workflows
on HTTP/HTTPS websites, including navigation between domains. No account,
credentials, `.env`, or website configuration is required.

## Open a website and record

```sh
.venv/bin/python src/record_flow.py record
# Optional name for the next Dock recording:
.venv/bin/python src/record_flow.py record --flow "Example workflow"
```

This opens a dedicated visible Chrome session at `about:blank` and the native
**Record Flow** Dock app, or reuses the open session without navigating it.
It does not start capture. Navigate to any HTTP/HTTPS website in the original
tab before choosing **New Recording**. Browser-internal pages are unsupported;
trying to start there leaves capture off and explains what to do next.

Website sign-in is optional and entirely user-controlled. If needed, sign in
before starting capture or pause before sensitive activity. There is no
recorder-owned login, credential handling, cookie export, or authentication
verification. Selenium uses an isolated temporary profile, not your personal
Chrome profile. Website state lasts for the open session; persistence after
closing Chrome is not promised.

Right-click the Dock icon and select **Audio Input**:

- **None — video only** never requests microphone permission or writes audio.
- **System Default** resolves the current default input at recording start.
- A named input selects that specific device; a missing device stays unavailable.

Selection is remembered, disabled during capture and pause, and held constant
across Pause/Resume. Input loss preserves partial output instead of silently
switching devices. Microphone permission is requested only when starting an
audio-enabled recording; approve macOS privacy prompts yourself.

Choose **New Recording** in the Dock menu to start. Use **Pause** and **Resume**
there, and click the temporary circular menu-bar stop icon to stop and save.
The icon adapts to light/dark menu bars and disappears when idle. The Dock menu
reports **Saved**, **Saved — video only**, or **Partial**, and offers
**Show recording in Finder**. There is no persistent control panel.

```sh
.venv/bin/python src/record_flow.py status
.venv/bin/python src/record_flow.py verify "recordings/RECORDING DIRECTORY"
.venv/bin/python src/record_flow.py close
```

The browser session stays open between flows and websites. Close it only when finished,
using `close` or **Close Browser Session** in the Dock menu.

## Output and privacy

New recordings are local under this checkout's ignored `recordings/`. Each flow
contains `browser.mp4`, `actions.jsonl`, sanitized structure snapshots, and a
manifest with artifact hashes and audio-selection metadata. Microphone flows also
contain `commentary.wav`. Directories are owner-only `0700`; files are `0600`.

Capture is limited to the dedicated Chrome page viewport: no desktop, toolbar,
or system audio. Structured output omits typed values and URL query/fragment
data. Video can still show private page content: pause before sensitive work.
Unsupported frames and capture gaps are reported, not silently treated as complete.
Capture follows the original browser tab; new tabs, browser-internal pages, and
arbitrary iframe contents are not fully supported. The collector is reinstalled
after navigation; very short-lived pages or actions before installation may be
missed. Site-agnostic does not mean every website or browser surface is guaranteed.

Video and narration are separate files. `browser.mp4` has no embedded audio;
for narrated playback, open it with `commentary.wav` as an external audio track
in a suitable local player. Review narration locally; there is no need to upload it.

Private state defaults to `~/.local/state/record-flow/` (or beneath
`XDG_STATE_HOME`): `service/` contains socket/status/log/lock files, `codegen/`
holds the separate experimental Codegen profile and temporary exports.
`XDG_STATE_HOME` is the only state-location override; no `.env` is loaded.
Legacy cookie files, if present, are unused and are not read, moved, or removed.
Do not inspect or share private state or logs.

## Experimental Codegen

Install Playwright separately and expose its `playwright` CLI through `PATH` or
`PLAYWRIGHT_CLI`; this utility does not use another project's browser installation.
For a disposable local page only:

```sh
.venv/bin/python src/record_flow.py codegen \
  --flow "Local fixture" --url "http://127.0.0.1:18765/" \
  --allow-origin "http://127.0.0.1:18765"
.venv/bin/python src/record_flow.py verify-codegen "recordings/CODEGEN DIRECTORY"
```

Operate the Codegen browser yourself, then close it to sanitize and save.
The initial origin must be explicitly approved and loopback-only; this is not
a navigation sandbox. Do not use credentials or private data. Raw generated
source is temporary, private, never executed, and removed after parsing.
Codegen does not supply synchronized narration, action timing, snapshots, or
observed action success. Its full integration gate remains unpassed; see
[prototype status](docs/codegen-prototype.md).

## Verification

```sh
.venv/bin/python -B -m unittest discover -s tests -v
.venv/bin/python -B tests/macos/test_record_flow_ui.py
```

The native test uses a disposable local Selenium fixture. It requires
user-authorized Accessibility, input-event, screen-capture, and microphone
permissions. It exercises real Dock/menu-bar controls, audio modes, failure
recovery, and session reuse, with an independent capture watchdog. Disposable
recordings/screenshots stay under ignored `.build/record-flow-ui-*`.
The normal recorder does not require desktop screen-capture permission.

For an explicitly authorized, unattended real-microphone stream check:

```sh
.venv/bin/python -B tests/macos/test_microphone_stream.py
```

Close existing Record Flow sessions first. This opt-in check uses a disposable
local browser page, the actual Dock/menu-bar controls and System Default input.
It records a short sample, validates the recording and fully decodes the WAV
without playback or transcription, then closes its controller and browser.
An independent watchdog bounds capture. It requires macOS Accessibility,
input-event and microphone authorization; it does not take desktop screenshots.
Private artifacts stay under ignored `recordings/mic-check-*`.
Stream validity does not establish speech audibility, pause exclusion or sync.

See [historical validation](docs/record-flow-validation.md).
Historical results are not fresh acceptance.

## Migration and Dock shortcut

Old recordings and private state from any prior checkout are deliberately left
untouched. Do not copy credentials, cookies, profiles, locks, or logs to migrate.
The normal recorder does not import old website sessions. The bundle identifier is
`com.recordflow.app`; macOS permissions must be verified after rebuilding. Quit
any old controller before starting this build.
If a kept-in-Dock icon points to the old app, remove that shortcut and keep
this checkout's `.build/RecordFlow.app` instead.
