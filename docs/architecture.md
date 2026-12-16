# Architecture

This document explains the current recorder. Read the [user guide](user-guide.md)
for operation and the [user stories](user-stories.md) for intended outcomes.
The [CLI reference](cli-reference.md) specifies the public programmatic interface
and separates current directives from proposed extensions.

## Components and dependencies

```text
Person operates installed Chrome       Person uses Dock/menu-bar controls
              |                                      |
              v                                      v
        Isolated browser                    Native Swift application
        |             |                        |             |
   Page collector   Viewport images          Microphone    Control requests
        |             |                        |             |
        +-- Selenium / ChromeDriver -----------|------ Python service
                                              |             |
                                         Audio segments     +-- Structured files
                                              |             |
                                              +-- FFmpeg ---+-- Local recording
                                                   |
                                                FFprobe
```

| Component | Responsibility | Installation |
| --- | --- | --- |
| Google Chrome | Displays user-selected websites in an isolated profile | Install on the Mac; not bundled |
| Selenium | Creates the browser and issues browser/JavaScript/DevTools requests | Python runtime dependency |
| ChromeDriver | Connects Selenium to installed Chrome | Selenium can resolve/manage the compatible driver; network access may be needed |
| Chrome DevTools Protocol | Supplies viewport JPEG images through `Page.captureScreenshot` | Part of Chrome |
| JavaScript collector | Observes supported interactions and selected page structure | Included source, injected into the owned page |
| Python service | Owns browser, capture lifecycle, structured output, and media finalization | Project source |
| Native Swift application | Provides controls and captures microphone segments | Build locally with Apple's Swift tools |
| FFmpeg | Encodes images as H.264 and assembles active video/audio segments | Install separately on `PATH` |
| FFprobe | Reads video/audio metadata | Install with FFmpeg on `PATH` |
| Validator | Checks supported output status, metadata, files, hashes, and video decode | Project source |
| Playwright CLI | Runs the separate Codegen experiment | Optional separate installation; not a main-recorder dependency |

Selenium is a browser connection, not a microphone recorder. FFmpeg is a media
processor, not a website controller. The current implementation needs both.
Replacing Selenium would require another implementation of browser lifecycle,
script injection, page health checks, and viewport capture.

The only runtime Python requirement is `selenium>=4.22.0`.
The developer requirements add Pylint. The current Python pin is `3.15.2`;
the source does not establish support for every other Python version.

## Source map

| Path | Responsibility |
| --- | --- |
| [src/record_flow.py](../src/record_flow.py) | Public CLI, private socket service, status, startup, and service watchdog |
| [src/browser_session.py](../src/browser_session.py) | Temporary-profile Chrome opening at `about:blank` |
| [src/config.py](../src/config.py) | Recorder-owned private state root |
| [src/recording/browser.py](../src/recording/browser.py) | Capture lifecycle, navigation, events, snapshots, and finalization |
| [src/recording/event_collector.js](../src/recording/event_collector.js) | Page interaction and structure collection |
| [src/recording/artifacts.py](../src/recording/artifacts.py) | Unique private directories, JSON writers, and hashes |
| [src/recording/privacy.py](../src/recording/privacy.py) | Conservative URL, text, name, and identifier filtering |
| [src/recording/video.py](../src/recording/video.py) | FFmpeg image pipe and video segment metadata |
| [src/recording/validation.py](../src/recording/validation.py) | Main and Codegen validators |
| [native/RecordFlow/main.swift](../native/RecordFlow/main.swift) | Native controls, audio devices, microphone lifecycle, and controller recovery |
| [scripts/build-record-flow.sh](../scripts/build-record-flow.sh) | Local app build, resources, socket binding, and signing |
| [src/recording/codegen.py](../src/recording/codegen.py) | Experimental generated-source parser |
| [src/recording/codegen_session.py](../src/recording/codegen_session.py) | Optional Codegen process/session adapter |

## Session and recording lifecycle

### Preparation

Public CLI `record` ensures a service is available. The service creates a dedicated
Chrome instance with Selenium's temporary profile. It does not use a personal
profile or require website credentials.

The CLI checks browser availability, queues or clears the optional name, and opens
the native application. If the build is missing or selected source/resources changed,
startup can rebuild the native app. A successful preparation result explicitly
reports `recordingStarted: false`.

The service startup state `ready` is not a continuous browser health guarantee.
`check-session` checks the owned browser handle without testing login or page content.
Reusing an idle session leaves its current page unchanged.

### Explicit start

Dock **New Recording** is the current supported capture entry point.
The native controller:

1. Resolves the selected microphone, or selects video-only mode.
2. Calls internal `prepare` with the recording name and audio metadata.
3. Opens microphone capture infrastructure when needed.
4. Calls internal `activate` and waits for browser frames.
5. Begins recording microphone samples.
6. Shows the temporary stop icon.

Preparation allocates a unique directory and validates that the original tab has
a supported HTTP/HTTPS URL. Internal preparation and public session preparation
are different operations.

### Active capture

The Python worker targets approximately 15 iterations per second. This is not a
guaranteed frame rate. Each iteration checks the page, installs the collector if
necessary, drains supported events, takes a viewport JPEG, and feeds FFmpeg.

Navigation and collector requests trigger structure snapshots. History API route
changes are observed. The collector is installed after document navigation, so
very early actions or short-lived pages may be missed.

Capture remains attached to the original tab. Embedded frame structure is not
inspected. Known frame limitations and active frame intervals over one second
are reported. There is no claim of exhaustive browser coverage.

### Pause and resume

Native **Pause** stops the microphone segment before requesting a browser boundary.
The worker finishes the active video segment and records a pause interval.

Native **Resume** reuses the resolved input device, prepares another microphone
segment, requests browser resume, and begins audio recording. Browser resume
discards paused events and starts another active segment.

The service methods alone do not operate the native microphone. Public CLI
`pause`, `resume`, and `stop` forward directly to these methods. They are not
equivalent to the coordinated native controls for microphone recordings.

### Stop and finalization

The native stop action stops the microphone and supplies audio segment reports.
The service finalizes video, assembles narration when requested, records alignment
metadata, writes a technical summary, and hashes the artifact inventory.

One video segment is moved to `browser.mp4`. Multiple segments are concatenated.
Audio segments are concatenated into `commentary.wav`, not embedded in the MP4.
Intentional paused time is excluded from assembled media.

Narrated finalization requires matching audio/video segments and segment-start
offsets within 100 ms. This existing implementation threshold is not a new live
acceptance result. See [timing semantics](recording-format.md#time-segments-and-alignment).

### Failure and shutdown

The service watches native-controller heartbeats. Controller loss during capture
marks it failed and preserves partial output. Native code also handles service
loss, input loss, and internal recovery attempts.

Recovery retains available segments and an incomplete manifest. It is not a
general repair engine and does not turn missing evidence into a successful recording.
An uncertain stop result is shown as **Partial — save could not be confirmed**.
Inspect before retrying; do not replay website actions.

Close is rejected during preparation, capture, pause, or stopping.
The idle service shuts down its worker, quits owned Chrome, and removes its socket.
The native close path also exits the controller. Quitting the idle native app
alone leaves the browser service available.

## State reference

Three live state layers must remain distinct.

| Layer | Examples | Meaning |
| --- | --- | --- |
| Service startup | `starting`, `ready`, `error`, `closing`, `closed` | Availability of the Python service |
| Recorder | `ready`, `prepared`, `recording`, `pausing`, `paused`, `stopping`, `complete`, `failed`, `recovered` | Capture lifecycle |
| Native controller | `STARTING`, `RECORDING`, `PAUSING`, `PAUSED`, `RESUMING`, `SAVING`, `SAVED`, `PARTIAL` | Native control/microphone coordination |

Native labels and service state are not interchangeable. Manifest status is a
fourth, persisted description: see [file-set status](recording-format.md#file-set-status).
Recorder `complete` can mean either a saved microphone recording or saved video only.
Recorder `recovered` can still have an `incomplete` manifest.

| Operation | Permitted recorder state | Result or refusal |
| --- | --- | --- |
| Queue/clear name | `ready`, `complete`, `recovered` | Set next name; active capture is rejected |
| Internal prepare | `ready`, `complete`, `recovered` | `prepared`; reject invalid page before directory creation |
| Internal activate | `prepared` | `recording`, or failure if frames do not arrive |
| Pause | `recording` | `pausing` then `paused`, or `failed` |
| Resume | `paused` | New segment and `recording`, or `failed` |
| Stop | `recording`, `paused` | `stopping` then `complete` or `recovered`; finalization may fail |
| Cancel preparation | `prepared` | `ready`, manifest `cancelled-before-capture` |
| Internal recover | `failed`, `prepared`, with output | `recovered`, manifest `incomplete` |
| Close | Any state except prepared/recording/pausing/paused/stopping | Shutdown request; native UI can impose additional idle constraints |

Invalid transitions are errors, not idempotent successes. Future adapters must
inspect state and define their own retry contract rather than assume replay is safe.

## Interfaces and private state

Consumers and agents call the public CLI, optionally through a
[thin launcher](user-guide.md#consumer-integration):

```text
Consumer / agent -> consumer launcher -> Record Flow CLI -> Python service
Person -> native Dock/menu-bar controls -> Python service
                      |
                 Native microphone segments -> finalization
```

The launcher only locates the checkout and forwards commands, streams, and exit
status. It does not own browser capture, dependency installation, or authentication.
The native controller owns microphone selection, sample capture, and audio-segment
reports; it is not interchangeable with a raw service request. A person operates
the website. CLI access does not grant browser-automation or microphone authority.

The public CLI is documented in the [CLI reference](cli-reference.md).
There is no public start/audio-selection/recover CLI. Underscore-prefixed commands
and internal socket requests are not supported consumer interfaces.

The private Unix socket accepts newline-delimited JSON requests with a `command`.
Responses have an `ok` boolean with either `result` or `error`.
This is local implementation detail, not a versioned external API.
Internal commands include `prepare`, `activate`, `cancel-prepare`, `heartbeat`,
`check-session`, `set-flow`, `clear-flow`, `audio-failed`, `controller-lost`, and
`recover`, in addition to state control requests.

The default service root is `~/.local/state/record-flow/service/`. It contains
`control.sock`, `status.json`, `daemon.lock`, and `daemon.log`. The native controller
uses a companion controller lock. `XDG_STATE_HOME` overrides the parent private
state location. The app build embeds the service socket path; keep build and
runtime settings aligned.

Recordings remain in the checkout's ignored `recordings/`. The optional Codegen
adapter has its own private state/profile under `record-flow/codegen/`.
No `.env`, legacy cookies, or external authentication state is imported.
Do not inspect or publish private state as part of documentation or diagnostics.

## Compatibility and future interfaces

This delivery documents existing behavior without changing code, dependencies,
recording format, or control permissions. New directives must preserve explicit
capture intent, local privacy, state safety, and truthful partial-result reporting.

Future CLI development must bridge the native audio lifecycle before exposing coordinated
recording controls. Wrapping CLI `pause`/`resume`/`stop` alone is not sufficient.
See [future coordinated controls](cli-reference.md#future-coordinated-native-controls).

Proposed `list`, `inspect`, `actions`, and `gaps` directives should build on local
files without adding a database or separate service by default. Their data
contracts must retain evidence limits, bounded retrieval, explicit partial/unknown
results, and safe artifact resolution. Existing `verify` accepts directory paths;
do not misdescribe the CLI as an approved-root sandbox. Consumers should use the
public results rather than couple to socket messages or private status files.
CLI responses have no independent schema version today; saved-format versioning
does not imply response compatibility. Update reference, stories, and tests
together when implementing an interface change.
