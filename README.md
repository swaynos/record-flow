# Record Flow

Record Flow is a macOS utility for demonstrating a task in a web browser.
Perform the task yourself. Record Flow captures the visible website, supported
browser interactions, and optional microphone commentary.

Use a recording to:

- Explain a procedure to another person.
- Document a recurring workflow.
- Demonstrate a problem and the actions that produced it.
- Explain your decisions with spoken commentary.
- Give an AI agent evidence to review before it develops automation.
- Compare different ways to complete a task.

**A recording is evidence, not executable automation.** Record Flow does not
automatically write a procedure, prove that a business task succeeded, or give
an agent permission to repeat your actions. Dedicated CLI evidence-retrieval
directives are proposed, not available in this release.

## How it works for you

1. Open a dedicated browser session.
2. Navigate to your website. Sign in if necessary, before capture.
3. Select video only or a microphone.
4. Start recording from the Record Flow Dock menu.
5. Demonstrate your workflow. Pause and resume from the Dock menu as needed.
6. Stop and save with the temporary menu-bar stop icon.
7. Review and validate the local files.

The browser stays open between recordings. You can demonstrate workflows across
HTTP/HTTPS websites without configuring a specific website or account.
Record Flow does not include a browser. It uses **Google Chrome installed on your
Mac**, with an isolated temporary profile instead of your normal Chrome profile.

## What you receive

Each recording has its own directory under the ignored `recordings/` directory.

| File | What it provides |
| --- | --- |
| `browser.mp4` | Video of the browser viewport: the visible website area |
| `commentary.wav` | Optional microphone audio, separate from the video |
| `actions.jsonl` | Filtered records of supported interactions |
| `snapshots/*.json` | Filtered page structure, not a full page archive |
| `manifest.json` | Recording status, metadata, capture gaps, and file hashes |
| `summary.md` | A short technical capture summary, not a generated procedure |

Some recordings also retain media segments and assembly files. See the
[recording format](docs/recording-format.md) before processing or sharing files.

## Requirements and installation

Use macOS with Google Chrome, Python `3.15.2` (the current
[project pin](.python-version)), FFmpeg/FFprobe on `PATH`, and Apple's Swift
command-line tools. A microphone is optional.

From this checkout:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
./scripts/build-record-flow.sh
.venv/bin/python src/record_flow.py doctor
```

Make sure `python` selects the project Python version before creating the
environment. The developer requirements include the runtime requirements and
Pylint. For a runtime-only environment, use `requirements.txt` instead.

Read each `doctor` check. Its `ready` field checks macOS, Chrome, FFmpeg, and
FFprobe. It does **not** include every reported diagnostic, such as the native
build or ignored output. It does not test microphone permission.

The main recorder uses Selenium. Playwright is **not required**.
See [architecture and dependencies](docs/architecture.md).

## First recording

Prepare the browser and Dock application:

```sh
.venv/bin/python src/record_flow.py record
# Optional: queue a name for the next recording.
.venv/bin/python src/record_flow.py record --flow "Example workflow"
```

**`record` prepares the session. It does not start capture.** An existing idle
session is reused without changing its page. A new session opens at `about:blank`.

1. Navigate to an HTTP/HTTPS website in the original Chrome tab.
2. Sign in if needed.
3. Right-click **Record Flow** in the Dock.
4. Under **Audio Input**, choose **None — video only**, **System Default**, or a
   named microphone.
5. Choose **New Recording**. For microphone capture, approve the macOS prompt
   if one appears.
6. Wait for the circular menu-bar stop icon before demonstrating the task.
7. Use **Pause** and **Resume** in the Dock menu when needed.
8. Click the menu-bar stop icon once. Wait for saving to finish.
9. Check **Last recording** in the Dock menu. Expect **Saved** or
   **Saved — video only**. Treat **Partial** as an incomplete or unconfirmed result.
10. Choose **Show recording in Finder**.

Check status and validate the reported output:

```sh
.venv/bin/python src/record_flow.py status
.venv/bin/python src/record_flow.py verify "recordings/RECORDING DIRECTORY"
```

Review video and optional audio locally. `browser.mp4` does not contain the
microphone track. Use a player that can load `commentary.wav` as an external
audio track.

Choose **New Recording** again to reuse the browser. When finished, use
**Close Browser Session** in the Dock menu, or:

```sh
.venv/bin/python src/record_flow.py close
```

Do not use CLI `pause`, `resume`, or `stop` as replacements for native controls
on a microphone recording. See the [CLI reference](docs/cli-reference.md).

## Use from another project

The CLI is the supported programmatic interface. A consuming project can use a
thin shell launcher to invoke this checkout's CLI with its own virtual environment:

```sh
./scripts/record-flow.sh record --flow "Daily Bronze Upgrade"
./scripts/record-flow.sh status
./scripts/record-flow.sh verify "/absolute/path/to/recording"
```

These examples assume the consumer has added the
[example launcher](docs/user-guide.md#consumer-integration); this repository does
not install it into other projects. The launcher locates Record Flow and forwards
arguments, output, and exit status. It does not record, sign in, share cookies,
or install anything. `record` can prepare/reuse Chrome and the app, but the person
still starts capture with **New Recording** and operates the browser.

Use the [CLI contract](docs/cli-reference.md) for outputs, states, failures, and
current audio limitations. Proposed `list`, `inspect`, `actions`, and `gaps`
directives extend the same interface; they are not implemented.

## Privacy and limits

- Files stay local. New recording directories use owner-only permissions:
  directories `0700`, files `0600`. These permissions are not encryption.
- Capture is limited to the dedicated Chrome viewport. It excludes the desktop,
  browser toolbar, and system audio.
- Structured records omit typed values and filter URLs and display text.
  **Video can still show private content. Audio can contain private speech.**
- Pause before sensitive work. Wait for pause to complete. Hide private content
  before resuming. Filtering is not a guarantee that all sensitive data is removed.
- Capture follows the original tab. New tabs, browser-internal pages, arbitrary
  embedded frames, and very short-lived pages are not fully supported.
- A valid file set does not prove complete interaction coverage. Review reported
  capture gaps and truncated snapshots.
- Website state is available during the open session. Persistence after closure
  is not promised. Record Flow does not import your personal Chrome session.

The normal recorder does not need desktop screen-capture permission.
Microphone permission is requested only for an audio-enabled start.

## Documentation

| Document | Use it to |
| --- | --- |
| [User stories](docs/user-stories.md) | Understand capabilities and acceptance criteria |
| [User guide](docs/user-guide.md) | Install, operate, and troubleshoot the utility |
| [Recording format](docs/recording-format.md) | Interpret files, timestamps, and evidence limits |
| [Architecture](docs/architecture.md) | Understand components, dependencies, and state changes |
| [CLI reference](docs/cli-reference.md) | Integrate through existing directives and distinguish proposed extensions |
| [Validation evidence](docs/record-flow-validation.md) | Distinguish verified behavior from remaining checks |
| [Record Flow skill](.opencode/skills/record-flow/SKILL.md) | Assist a human operator through the current interface |

## Development and experiments

See the [verification procedures](docs/record-flow-validation.md#verification-procedures).
Some native checks record real microphone audio or take screenshots. Run them
only with explicit authorization. Previous results are not a fresh test run.

[Playwright Codegen](docs/codegen-prototype.md) is a separate, optional experiment
for local fixtures. It exports a limited set of generated actions. It does not
provide the main recorder's video, microphone audio, or integrated pause/resume.
Its integration gate has not passed.
