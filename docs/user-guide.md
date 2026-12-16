# User guide

Record Flow records a workflow that **you** perform in a dedicated Chrome window.
It does not operate the website for you. See the [user stories](user-stories.md)
for intended outcomes and the [validation record](record-flow-validation.md)
for what has been checked.

## Install and prepare

Use this repository on macOS. Install:

- Google Chrome at `/Applications/Google Chrome.app`.
- Python `3.15.2`, the version in [`.python-version`](../.python-version).
- FFmpeg and FFprobe on `PATH`.
- Apple's command-line tools, including `swiftc`.
- A microphone, only if you want commentary.

Record Flow does not bundle Chrome or Chromium. Selenium manages the connection
through ChromeDriver. Driver setup can require network access for a compatible
driver. It is not a separate browser installation supplied by Record Flow.

From the checkout root, with `python` selecting the project version:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
./scripts/build-record-flow.sh
.venv/bin/python src/record_flow.py doctor
```

Use `requirements.txt` instead for runtime dependencies without Pylint.
The build creates `.build/RecordFlow.app` and signs it locally. This procedure
does not install a packaged application or promise a notarized distribution.

### Interpret prerequisite checks

`doctor` prints JSON. Read all fields:

| Check | What it establishes |
| --- | --- |
| `macOS` | The current platform is Darwin |
| `chrome` | The expected Chrome application directory exists |
| `ffmpeg`, `ffprobe` | The executables can be found on `PATH` |
| `nativeAppBuilt` | The application directory exists, not that its build is valid |
| `recordingDirectoryIgnored` | Git ignores the output directory |
| `microphone` | Guidance about when permission is requested, not a permission test |
| `screenCapturePermission` | The normal recorder does not need desktop capture permission |

`ready` and the exit status use only macOS, Chrome, FFmpeg, and FFprobe.
A successful diagnostic is not a live browser, audio, or installation test.
Python dependencies must be installed before this command can run.

## First recording

### 1. Prepare the session

```sh
.venv/bin/python src/record_flow.py record
```

Expect a dedicated Chrome window and a Record Flow Dock icon.
A new browser opens at `about:blank`. An existing idle session keeps its page.
The command reports `state: ready` and `recordingStarted: false`.
These fields mean preparation, not recording.

To name the next recording, use:

```sh
.venv/bin/python src/record_flow.py record --flow "Submit a request"
```

Choose a short name without private data. The name must pass privacy checks,
contain 1–80 printable characters after normalization, and produce a nonempty slug.
The queued name applies once. Running `record` without a name clears it.
Do not queue another name while capture is active.

### 2. Prepare the website

1. Navigate to an HTTP/HTTPS website in the original tab.
2. Sign in yourself if necessary.
3. Prepare the page for the demonstration.

Record Flow needs no website account, `.env`, or application-specific
configuration. It does not import cookies from your normal Chrome profile.
Browser-internal pages, including `about:blank`, cannot be recorded.

### 3. Select audio

Right-click **Record Flow** in the Dock. Open **Audio Input**.

| Choice | Result |
| --- | --- |
| None — video only | No microphone activation, prompt, or audio file |
| System Default | Resolve the default microphone when capture starts |
| A named device | Use that input; do not switch silently if it disappears |

The choice is remembered. You cannot change it during startup, capture, pause,
or saving. Resume uses the device resolved for this recording, not a newly
selected system default.

### 4. Start

Choose **New Recording**, or **New Recording — NAME** for a queued name.
For microphone capture, approve the macOS microphone prompt if it appears.
Do not begin the demonstration until the circular menu-bar stop icon appears.
An error in the Dock menu means startup did not complete normally.

### 5. Demonstrate the workflow

Use the browser yourself. Navigate between supported websites in the original
tab. Speak only if you selected a microphone.

Capture includes visible page content. Do not enter secrets during capture.
The structured interaction records omit typed values, but video can show them.

### 6. Pause and resume

1. Choose **Pause** in the Dock menu.
2. Wait for the transition to finish. **Resume** becomes available.
3. Check the OS microphone indicator when microphone release matters.
4. Perform the activity you want to exclude.
5. Hide private content before resuming.
6. Choose **Resume**.
7. Wait for **Pause** to become available before continuing.

The recorder excludes paused segments and discards queued paused actions.
Private content left on screen can be recorded after resume.
Current real-microphone pause/release and paired playback acceptance remains
unverified; see [verification limits](record-flow-validation.md#outstanding-acceptance).
Do not use raw CLI pause/resume as microphone controls.

### 7. Stop and save

Click the circular menu-bar stop icon once. You can stop while recording or paused.
The icon changes to a saving indication. Wait for the result.

Inspect **Last recording** in the Dock menu:

| Result | Meaning |
| --- | --- |
| Saved | Media finalization completed with microphone audio |
| Saved — video only | Media finalization completed without microphone audio |
| Partial — inspect the saved files | Capture or finalization was incomplete |
| Partial — save could not be confirmed | The result is unknown; inspect before retrying |
| Not saved — capture did not start | Startup was cancelled before capture |

Successful completion removes the stop icon. A Dock save result is not an
independent validation report.

### 8. Locate, validate, and review

Choose **Show recording in Finder**. It appears when the native app has a result
path. Alternatively, run `status` and read `outputDirectory`:

```sh
.venv/bin/python src/record_flow.py status
.venv/bin/python src/record_flow.py verify "recordings/RECORDING DIRECTORY"
```

Replace the example path with the reported directory. A successful verification
prints `valid: true` and media/count information. Failure prints an error and
exits nonzero. Verification does not repair files.

Review `browser.mp4` locally. For narration, use a player that loads
`commentary.wav` as an external audio track. The MP4 has no embedded audio.
Review capture gaps even if validation passes. The [format reference](recording-format.md)
explains why valid files do not guarantee full coverage.

### 9. Continue or close

For another workflow, navigate in the same browser and choose **New Recording**.
Each recording gets a new directory. Website state lasts for the open session;
do not assume that it persists after closure.

When idle, choose **Close Browser Session**. This closes the dedicated browser
and ends the controller through the native close path.

CLI alternative:

```sh
.venv/bin/python src/record_flow.py close
```

`state: closing` acknowledges the request. It does not prove shutdown has finished.
Quitting the Dock app alone does not close the browser service.

## Controls and states

There is no persistent control panel. The Dock menu is the idle control surface.
The temporary menu-bar item stops capture and indicates saving.

| Control | Available when |
| --- | --- |
| Audio Input | The native controller is idle and no request is in progress |
| New Recording | Service is ready, complete, or recovered; native controller is idle |
| Pause | Native state is recording and no request is in progress |
| Resume | Native state is paused and no request is in progress |
| Stop and save recording | A recording is active, including paused |
| Show recording in Finder | A previous result path is available |
| Close Browser Session | No native recording/request is active and service state permits closure |

User-facing lifecycle:

```text
Closed -> Ready -> Recording <-> Paused
                       |           |
                       +-----+-----+
                             v
                           Saving
                          /      \
                       Saved    Partial -> Review evidence
                         |                    |
                         v                    v
                       Ready          Ready only after recovery,
                                      or close the idle session
```

Failures can also occur before saving. Do not assume that **Partial** means
the recorder is ready for a new start. See the
[internal state reference](architecture.md#state-reference).

## CLI reference

Run commands from the checkout root with:

```sh
.venv/bin/python src/record_flow.py --help
```

The [CLI reference](cli-reference.md) is the authoritative command specification,
including argument types, output fields, exit statuses, retries, and proposed
extensions. The following table is an operating overview of existing commands.
Commands print JSON results; help, errors, and native build output have different
rules. In particular, automatic native build messages can precede `record` JSON.

| Command and arguments | Result and restrictions |
| --- | --- |
| `record [--flow NAME]` | Start/reuse service, check browser, queue/clear name, open native app; does not start capture |
| `status` | Read current service status; requires a reachable service |
| `pause` | Send a browser-service pause request; requires recording state |
| `resume` | Send a browser-service resume request; requires paused state |
| `stop` | Send a browser-service stop request without native audio segment reports |
| `close` | Request idle service shutdown; rejected during preparation/capture/pause/saving |
| `verify DIRECTORY` | Validate main-recorder files locally; does not require a running service |
| `doctor` | Check the limited prerequisites described above |
| `codegen --flow NAME --url URL --allow-origin ORIGIN` | Experimental capture; repeat `--allow-origin` as needed; initial URL must exactly match an approved loopback origin |
| `verify-codegen DIRECTORY` | Validate experimental Codegen artifacts, not main-recorder output |

**Use native controls for normal recording.** CLI `pause`, `resume`, and `stop`
do not call the Swift microphone lifecycle. They are not safe substitutes for
native microphone controls. In particular, CLI `stop` does not supply audio
segments needed to finalize a narrated recording. Even for video-only mode,
mixing native and raw service controls is not the recommended user workflow.

There is no public CLI command to start capture, select audio, list recordings,
repair files, or invoke recovery. Underscore-prefixed commands are internal.
See the [Codegen instructions](codegen-prototype.md#run-the-experiment)
before using experimental commands.

## Consumer integration

A consuming application or AI agent should call the public CLI, not import
recorder modules or send private socket requests. Keep the recorder's dependencies,
browser session, native app, private state, and output in its own installation.
Use the [CLI reference](cli-reference.md) to interpret each directive.

### Add a thin launcher

After installing Record Flow, a consumer can save this example as
`scripts/record-flow.sh` in its **own** project and make it executable.
This is a copyable example, not a script installed by this repository:

```sh
#!/bin/sh
set -eu

root="${RECORD_FLOW_HOME:-$HOME/Git/record-flow}"
python="$root/.venv/bin/python"
cli="$root/src/record_flow.py"

if [ ! -d "$root" ]; then
    echo "Record Flow checkout not found: $root" >&2
    exit 1
fi
if [ ! -x "$python" ]; then
    echo "Record Flow Python interpreter not found: $python" >&2
    exit 1
fi
if [ ! -f "$cli" ]; then
    echo "Record Flow CLI not found: $cli" >&2
    exit 1
fi

cd "$root"
exec "$python" "$cli" "$@"
```

`RECORD_FLOW_HOME` is an example launcher override, **not** a recorder environment
setting. Use an absolute path for it. The default is `"$HOME/Git/record-flow"`.
Run `chmod +x scripts/record-flow.sh` in the consuming project after creating it.

The checks report missing prerequisites on stderr with exit `1`; they do not
install anything. `"$@"` preserves argument boundaries, including spaces in names
and paths. `exec` replaces the launcher with Python, preserving the invoked
command's stdout, stderr, and exit status. The launcher adds no JSON envelope and
does not filter native build messages. A failed `cd` exits before invocation.

Because it changes directory, a relative `verify` path is relative to the
**Record Flow checkout**, not the consuming project. Prefer the absolute
`outputDirectory` from `status`. Do not construct output paths from a display
name: names are normalized and directories can receive collision suffixes.

The launcher does not record, sign in, share cookies, or install dependencies.
The forwarded directive determines effects; for example, `record` can build/open
the native application and prepare Chrome without starting capture.

### Complete a consumer workflow

From the consuming project, with its launcher already configured:

1. Check prerequisites and read all diagnostics, not just the process status:

   ```sh
   ./scripts/record-flow.sh doctor
   ```

   `ready: true` does not prove the native build, live browser, or microphone.
   Resolve missing dependencies using the installation procedure.

2. Prepare one explicitly named session:

   ```sh
   ./scripts/record-flow.sh record --flow "Daily Bronze Upgrade"
   ```

   Expect exit `0` and the preparation result containing `recordingStarted: false`.
   If stdout is not one JSON document, check the documented native-build caveat.
   A failure can occur after the browser or queued name has changed.

3. Hand control to the person. They navigate and sign in before capture, select
   **Audio Input**, choose **New Recording**, demonstrate the workflow, use native
   **Pause**/**Resume**, and click the menu-bar stop icon once. Wait for the native
   saved/partial result. Do not poll or operate the browser while they demonstrate.

4. After the person says they have finished, inspect:

   ```sh
   ./scripts/record-flow.sh status
   ```

   Check `state`, `recordingId`, and `outputDirectory` for the intended recording.
   Do not mistake a previous result path or `service: ready` for completed capture.
   If the service is absent, report unavailable status; preserve known files.
   A `failed`, `recovered`, or uncertain result remains partial/unknown.

5. Validate the reported directory, replacing this example:

   ```sh
   ./scripts/record-flow.sh verify "/absolute/path/to/recording"
   ```

   Read exit status and output separately. Success gives `valid: true` and media
   metadata. A handled validation failure gives text on stderr and exit `1`, not
   necessarily JSON. Keep partial files even when validation rejects them.
   The person reviews local video and optional external `commentary.wav`; neither
   a saved label nor a pass proves complete coverage or business success.

6. For another workflow, reuse the session with native **New Recording**. If a new
   explicit name is needed, invoke `record --flow NAME` only after returning idle.
   Close only when the user requests it and no recording is active:

   ```sh
   ./scripts/record-flow.sh close
   ```

   `state: closing` acknowledges shutdown; it does not prove every process exited.
   Native **Close Browser Session** also exits the controller.

The consumer owns locating the checkout, forwarding arguments, interpreting
outputs/states, protecting sensitive metadata, and respecting human control.
Record Flow owns capture, its dependencies, private state, artifacts, and
validation. Do not compensate for missing CLI capabilities with internal requests.
After a timeout, inspect before retrying; there is no duplicate-request guarantee.
Proposed discovery/inspection directives are documented in
[future CLI capabilities](cli-reference.md#proposed-directives), not available yet.

## Failure and recovery

| Symptom | Action |
| --- | --- |
| New Recording is disabled | Finish the current transition/recording. Read the Dock error and `status`. Do not force another start. |
| Browser-internal page rejected | Navigate to an HTTP/HTTPS website in the original tab, then start deliberately. |
| Microphone permission denied | Check macOS **System Settings → Privacy & Security → Microphone**. Allow Record Flow if desired. Select video only instead if narration is not required. |
| Named microphone unavailable | Reconnect it or choose another device while idle. Resume will not silently choose a replacement. |
| Microphone disconnects | Wait for partial handling. Keep available output. Restore the input before starting a new recording. |
| Browser closes or unsupported navigation stops capture | Inspect the error and partial files. Allow native recovery to finish; it cannot recreate missing content. |
| Controller/service disconnects | Treat capture or save as incomplete or unknown. Inspect status and the available directory before retrying. |
| Verification fails | Retain the directory and the error. Check prerequisites and reported missing files. Do not change hashes/status to make validation pass. |
| Partial result cannot be repaired | Preserve it. There is no general repair CLI. Close an idle failed session before preparing another. |

Do not delete profiles, locks, recordings, or private state as a routine repair.
If an operation times out, inspect its result before repeating it.
Do not automatically replay website actions.

## Privacy, state, and updates

Files remain under the checkout's ignored `recordings/`. New directories use
`0700`; files use `0600`. Video, audio, page labels, and device identifiers may
still be sensitive. Permissions are not encryption or a complete privacy filter.

Private service state defaults to `~/.local/state/record-flow/service/`.
`XDG_STATE_HOME` changes the private state root to
`$XDG_STATE_HOME/record-flow/`. Keep the build and service on the same setting.
No `.env` is loaded. Do not print or share private logs, cookies, or profiles.

Before changing builds, close the idle browser session and old controller.
Rebuild from this checkout. If a kept-in-Dock icon points to an old app, remove
that shortcut and keep this checkout's `.build/RecordFlow.app`.
The bundle identifier is `com.recordflow.app`. Recheck actual macOS permissions
after a rebuild. Do not migrate credentials, cookies, browser profiles, or locks.
