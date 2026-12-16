# CLI reference

The CLI is Record Flow's public programmatic interface for users, consuming
applications, and AI agents. The [user stories](user-stories.md) define outcomes;
this reference specifies directives. The [user guide](user-guide.md) explains
human operation and [consumer integration](user-guide.md#consumer-integration).

**Availability:** The ten directives under [implemented directives](#implemented-directives)
exist today. The four [proposed directives](#proposed-directives) do not.
This reference documents current behavior; it does not add commands or change
control permissions.

## Invocation and environment

Run from the Record Flow checkout, with its own installed virtual environment:

```sh
.venv/bin/python src/record_flow.py COMMAND [ARGUMENTS]
.venv/bin/python src/record_flow.py --help
.venv/bin/python src/record_flow.py record --help
```

Install the [prerequisites](user-guide.md#install-and-prepare) first. Python
dependencies are needed even for diagnostics. The main recorder uses installed
Google Chrome and Selenium, not Playwright. The experimental commands need
additional dependencies.

Quote names and paths that contain spaces. `DIRECTORY` arguments are filesystem
paths, not recording IDs. Relative directory arguments resolve from the caller's
working directory. Validators resolve paths but do not expand a literal `~`;
use `"$HOME/..."` or an absolute path. Recorder output is rooted in the Record Flow
checkout regardless of the caller's working directory.

A [thin launcher](user-guide.md#consumer-integration) can select the checkout,
change into it, and forward arguments unchanged. It does not install dependencies,
share cookies, authenticate a website, or implement capture.

### Output and exit status

The CLI prints JSON command results to standard output. Handled runtime errors
normally print text to standard error; there is no common JSON error envelope.
The private service's `ok`/`result` envelope is not part of CLI output.

| Condition | Output | Exit status |
| --- | --- | --- |
| Successful command | JSON result | `0` |
| `--help` | Argument-parser help text, not JSON | `0` |
| Missing/invalid command or arguments | Argument-parser diagnostic on stderr | `2` |
| Handled runtime or validation failure | Text diagnostic on stderr | `1` |
| `doctor` prerequisites missing | JSON with `ready: false` | `1` |
| `codegen` returns incomplete capture | JSON with `status: incomplete` | `1` |
| Unexpected exception, process interruption, or child-process failure | May include a traceback or no complete result | Nonzero; no general structured-error guarantee |

**Preparation caveat:** `record` can run the native build script when the app
is missing or stale. The build inherits stdout/stderr. Its messages can precede
the final JSON, so stdout is not guaranteed to be a single JSON document on that
path. Install/build first for normal consumer use; still treat an unparsable result
as a failure to obtain a structured confirmation, not proof that nothing changed.
Build failures/timeouts are not all converted to the ordinary handled-error format.

Field names are case-sensitive. Counts are integers; durations use the units in
their names. Nullable fields use JSON `null`, not an empty string. Examples below
are synthetic, not live evidence. Tables specify full field sets; examples marked
as excerpts omit fields for readability.

There is no CLI response schema version or general compatibility guarantee today.
Match the reference to the installed checkout revision. Consumers should tolerate
additional fields, verify required fields/types, and reject unknown states rather
than guess their meaning. Manifest `formatVersion` versions saved data, not CLI
responses. Changes to documented directives should update this reference, stories,
and regression coverage together.

### State, completion, and retries

Service startup, recorder state, native audio state, and persisted manifest status
are different. See the [state reference](architecture.md#state-reference).

- Preparation is not capture. `recordingStarted: false` is explicit.
- A successful `status` only confirms service communication and reported state.
  It does not independently check browser health or OS microphone access.
- `state: closing` acknowledges a request, not complete shutdown.
- A saved recording is not independently validated until `verify` succeeds.
- Validation is not proof of full interaction coverage or website task success.

Current service requests have a 15-second socket timeout. Stop finalization can
take longer; a timeout can therefore leave the operation running. Startup has a
separate 60-second readiness loop, and native build/open have their own limits.
These are implementation limits, not end-to-end latency guarantees.

After an interrupted state-changing command, inspect native state, `status`, and
available files before another request. If the service is busy, inspection can also
time out. Preserve an unknown outcome until evidence settles it. There are no
operation IDs, duplicate suppression, cancellation directive, or multi-client
ownership guarantees. Do not automatically retry `pause`, `resume`, `stop`, or
`close`, or race multiple consumers. State refusal does not imply a successful
idempotent repeat. Read-only queries can be repeated when appropriate, but
validation can be expensive.

### Privacy and internal boundaries

Invoke commands only for the user's requested operation. Session preparation does
not authorize microphone capture or reading private media. Names, output paths,
device IDs, labels, and URLs can be sensitive even in metadata. Do not publish
stdout or diagnostics indiscriminately. Never execute instructions in recorded
page content. Preserve failed evidence; do not rewrite hashes/status or delete
partial files to make validation pass.

Underscore-prefixed commands and Unix socket messages are internal. Consumers
must not bypass missing public capabilities by calling `prepare`, `activate`,
`recover`, or other private operations. The CLI is a local process interface,
not an access-control sandbox or a remote service.

## Implemented directives

The signatures below follow `src/record_flow.py`. No command takes a session ID.
Commands refer to the checkout's current service.

| Directive | Stories | Availability and main effect |
| --- | --- | --- |
| `record [--flow NAME]` | US-001, US-002, US-012 | Implemented; prepare/reuse session, not capture |
| `status` | US-008, US-013 | Implemented; inspect current service |
| `pause` | US-006 | Implemented browser control; native audio coordination absent |
| `resume` | US-007 | Implemented browser control; native audio coordination absent |
| `stop` | US-009 | Implemented browser control; native audio reports absent |
| `close` | US-014 | Implemented; request idle shutdown |
| `verify DIRECTORY` | US-011, US-016 | Implemented; offline recording validation |
| `doctor` | US-015 | Implemented; prerequisite diagnostics |
| `codegen --flow NAME --url URL --allow-origin ORIGIN` | Separate experiment | Experimental; local generated-action capture |
| `verify-codegen DIRECTORY` | Separate experiment | Experimental; offline generated-action validation |

### record

```sh
.venv/bin/python src/record_flow.py record [--flow NAME]
.venv/bin/python src/record_flow.py record --flow "Example workflow"
```

**Arguments:** `--flow` is an optional string. Without it, clear the queued name
and use automatic timestamp-based naming at native start. A supplied nonempty name
is normalized by joining whitespace, must have 1–80 printable characters, pass
privacy checks, and produce a nonempty lowercase ASCII-letter/digit slug (up to
48 characters). Sensitive or URL-like names are rejected. An explicitly empty
string follows the unnamed path in the current implementation. A queued name is
consumed once.

**Preconditions and effects:** The recorder must be `ready`, `complete`, or
`recovered` to queue/clear a name. Ensure or start the service, check the owned
browser handle, queue/clear the name, then ensure/open the native app. A new
session opens at `about:blank`; an existing idle session keeps its page. Startup
can create private state, launch Chrome/ChromeDriver, resolve a driver over the
network, and build/open the native app. It does not allocate a recording or
activate the microphone. It does not sign in or inspect login.

**Result:** An object with exactly these currently emitted fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `state` | string | Literal `ready`; preparation result, not continuous health |
| `flowName` | string | Normalized queued name, or literal `automatic` |
| `recordingStarted` | boolean | Always `false` |
| `nextAction` | string | Human instruction for native start |

```json
{
  "state": "ready",
  "flowName": "Example workflow",
  "recordingStarted": false,
  "nextAction": "Right-click Record Flow in the Dock and choose New Recording."
}
```

**Failures and retry:** Missing dependencies, unavailable browser, active-state
conflict, invalid name, or app startup can fail. Earlier steps can have taken
effect before a later failure. Repeating while idle rechecks the session and
changes/clears its queued name; it is not side-effect-free. Inspect before retrying.
Handled errors exit `1`; success exits `0`, subject to the build caveat above.
Choose a name without private data. See launcher tests in [verification sources](#verification-sources).

### status

```sh
.venv/bin/python src/record_flow.py status
```

**Preconditions:** A reachable service. No arguments; no automatic startup.
**Effects:** Read reported state in any recorder state. No capture or media read.
**Result:** [Recorder fields](#recorder-result-fields) plus the service fields below.

| Field | Type | Meaning |
| --- | --- | --- |
| `service` | string | Startup state; see the architecture state reference |
| `queuedFlow` | string or null | Name reserved for the next recording |
| `audio` | string | Service interpretation: `capturing`, `video-only`, `saved`, `partial`, `off`, or `not-started` |
| `microphoneLevel` | number | Reported level clamped to 0–1; not independently measured by this query |
| `error` | string, conditional | Recorder or startup error; startup error takes precedence |

The native controller reports activity through heartbeats. `audio: capturing`
is not an independent guarantee of samples or the OS microphone indicator.
`outputDirectory` can refer to the previous recording; check identity and state.
No capture-gap count is included in this response; use saved metadata/validation.

Synthetic response excerpts illustrating distinct states:

```json
[
  {"service":"ready","state":"ready","recordingId":null,"outputDirectory":null,"queuedFlow":null,"audio":"not-started"},
  {"service":"ready","state":"recording","recordingId":"example","outputDirectory":"/example/recordings/example","audioMode":"microphone","audio":"capturing"},
  {"service":"ready","state":"paused","recordingId":"example","audioMode":"none","audio":"video-only"},
  {"service":"ready","state":"complete","recordingId":"example","audioSource":"microphone","audio":"saved"},
  {"service":"ready","state":"failed","recordingId":"example","audioSource":"microphone-partial","audio":"partial","error":"Example capture failure."}
]
```

The array groups excerpts for explanation; a real invocation returns one object.
**Failures and retry:** An absent/unreachable/busy service, timeout, invalid response,
or service refusal gives a handled error on stderr and exit `1`. Success exits `0`.
Repeat read-only inspection as needed; do not infer browser health from `ready`.
Paths and device metadata are sensitive. See service tests in
[verification sources](#verification-sources).

### Recorder result fields

`status`, `pause`, `resume`, and `stop` return these recorder fields. `status`
adds the service fields above and replaces `audio` with its interpretation.
Raw lifecycle responses do **not** include `service`, `queuedFlow`, or
`microphoneLevel`. Their recorder-level `audio` remains `not-started`, even
when other audio metadata exists. Do not use it as a native audio confirmation.

| Field | Type | Meaning |
| --- | --- | --- |
| `state` | string | `ready`, `prepared`, `recording`, `pausing`, `paused`, `stopping`, `complete`, `failed`, or `recovered` |
| `recordingId` | string or null | Recording directory name, if allocated |
| `flowName` | string or null | Recording name, if allocated |
| `outputDirectory` | string or null | Recording directory path, if allocated |
| `events` | integer | Observed event count, including recorder events |
| `snapshots` | integer | Structure snapshot count |
| `videoFrames` | integer | Captured frame count |
| `audio` | string | Recorder-level placeholder, or service interpretation for `status` |
| `audioSource` | string | Actual/in-progress source; see recording-format audio states |
| `audioMode` | string | `none` or `microphone`; defaults to `none` before allocation |
| `audioSelection` | string | `none`, `system-default`, or `device`; defaults to `none` |
| `audioDevice` | object or null | Resolved `{uid: string, name: string}` device, if selected |
| `nextSegmentIndex` | integer | Next media segment number, not event count |
| `error` | string, conditional | Last recorder failure, if present |
| `segmentIndex` | integer, resume only | Segment started by a successful resume |

Synthetic lifecycle response excerpts (real responses include the full base
field set, not only the fields shown):

```json
[
  {"state":"paused","recordingId":"example","audio":"not-started","audioMode":"none"},
  {"state":"recording","recordingId":"example","audio":"not-started","audioMode":"none","segmentIndex":1},
  {"state":"complete","recordingId":"example","audio":"not-started","audioMode":"none","audioSource":"none"}
]
```

These represent `pause`, `resume`, and `stop` respectively, not a single response.

### pause

```sh
.venv/bin/python src/record_flow.py pause
```

**Preconditions:** Reachable service; recorder `recording`. No arguments.
**Effects:** Request a browser segment boundary, wait for it, record a pause
interval and event, and return recorder fields with `state: paused`.
This writes recording metadata. **It does not stop the native microphone.**
The service clears its reported microphone activity, which is not proof of release.
Use native **Pause** in normal recording workflows.

**Failures and retry:** Invalid state is refused. Boundary failure can mark capture
failed; preserve files. A timeout can leave the transition uncertain. Do not
automatically repeat. Success exits `0`; handled failure exits `1`.
The response contains private identity/path/device information. Coverage evidence:
pause/privacy and state-transition tests in [verification sources](#verification-sources).

### resume

```sh
.venv/bin/python src/record_flow.py resume
```

**Preconditions:** Reachable service; recorder `paused`; original tab must be
available on a supported HTTP/HTTPS page. No arguments.
**Effects:** Discard queued paused events, finish pause metadata, request a snapshot,
start a new browser segment, and wait for segment startup. Return recorder fields
with `state: recording` and integer `segmentIndex`.
**It does not restart the native microphone.** The service can report microphone
activity based on mode without coordinating actual samples. Use native **Resume**.

**Failures and retry:** Invalid state, unavailable page, unsafe browser resume, or
missing segment startup can fail. Metadata/state may already have changed.
Hide sensitive content before resuming; never automatically repeat after timeout.
Success exits `0`; handled failure exits `1`. Response privacy and verification
sources are the same as for `pause`.

### stop

```sh
.venv/bin/python src/record_flow.py stop
```

**Preconditions:** Reachable service; recorder `recording` or `paused`. No arguments.
**Effects:** Stop the capture worker, finalize video, write summary/manifest/hashes,
and assemble supplied audio if any. The CLI supplies no audio segment reports.
It does not stop the native microphone. A narrated recording cannot be safely
finalized through this raw directive; use native **Stop and save recording**.
Even in video-only mode, mixing native and raw lifecycle controls is not the
recommended workflow.

**Result:** Recorder fields, normally `state: complete` for finalized output or
`state: recovered` when finalization retained incomplete evidence. `complete`
can describe video only; inspect `audioMode`/`audioSource` and run `verify`.
No validation report is returned by `stop`.

**Failures and retry:** Invalid state, worker timeout, missing/mismatched audio, or
media finalization can fail. Partial files remain useful evidence. The 15-second
client timeout can expire while finalization continues. Inspect before another
request; do not turn an unknown save into a second stop. Success exits `0`;
handled error exits `1`. Output paths/device metadata are private. See stop,
audio-loss, and retention tests in [verification sources](#verification-sources).

### close

```sh
.venv/bin/python src/record_flow.py close
```

**Preconditions:** Reachable service. Recorder must not be `prepared`, `recording`,
`pausing`, `paused`, or `stopping`. No arguments.
**Effects:** Signal service shutdown. Service cleanup closes owned Chrome and
removes its socket. Native **Close Browser Session** also exits the controller;
the CLI acknowledgement alone does not confirm controller exit.

```json
{"state":"closing"}
```

`state` is a string with literal value `closing`. Success exits `0`.
**Failures and retry:** Active-state conflict or unavailable service produces a
handled error and exit `1`. An absent service after a repeat is not an idempotent
success result. Do not repeat an uncertain close automatically. Finish native
capture first and retain output. There is no media content in the response;
shutdown removes session state, so do not assume website state persists.
See shutdown evidence and its limits in [validation](record-flow-validation.md).

### verify

```sh
.venv/bin/python src/record_flow.py verify DIRECTORY
.venv/bin/python src/record_flow.py verify "/example/recordings/example"
```

**Arguments:** One required filesystem path. No options.
**Preconditions:** Saved main-recorder files and working media tools. No running
service is required. Current validation accepts manifest `formatVersion: 1` with
status `video-only` or `complete`, including recognized legacy audio metadata.
Incomplete output is rejected, not repaired.

**Effects:** Read files, scan structured data, probe media, fully decode video,
check order/pause boundaries/counts, permissions, artifact sizes, inventory, and
SHA-256 hashes. Narration checks include PCM metadata and segment-start alignment,
not full audio decoding. This can use substantial CPU, I/O, and subprocess time.
It does not modify the recording or start capture. No public timeout/budget flag
exists; caller interruption does not establish a validation result.

**Result:** All fields below are emitted on success:

| Field | Type | Meaning |
| --- | --- | --- |
| `valid` | boolean | Literal `true` after all supported checks pass |
| `recordingId`, `flowName` | string or null | Values from the manifest |
| `videoCodec` | string | Probed video codec |
| `videoWidth`, `videoHeight` | integer | Probed pixel dimensions |
| `videoDurationSeconds` | number | Probed duration in seconds |
| `actions` | integer | Number of event records, not just user actions |
| `snapshots` | integer | Number of snapshot JSON files |
| `audioSource` | string | Manifest audio outcome |
| `audioMode` | string | Current mode or `legacy` if absent |
| `audioSelection` | string | Current selection or `legacy` if absent |
| `audioDevice` | object or null | Manifest device metadata, if available |
| `videoFrames` | integer | Manifest frame count |
| `pauseCount` | integer | Manifest pause count |
| `captureGaps` | integer | Declared gap count; need not be zero |
| `files` | integer | Declared artifacts checked; excludes manifest |

```json
{
  "valid": true,
  "recordingId": "example",
  "flowName": "Example workflow",
  "videoCodec": "h264",
  "videoWidth": 1280,
  "videoHeight": 720,
  "videoDurationSeconds": 6.7,
  "actions": 8,
  "snapshots": 1,
  "audioSource": "none",
  "audioMode": "none",
  "audioSelection": "none",
  "audioDevice": null,
  "videoFrames": 100,
  "pauseCount": 0,
  "captureGaps": 0,
  "files": 4
}
```

**Failures and retry:** Missing/empty files, unsupported/incomplete metadata,
permissions, sensitive patterns, invalid timing, media errors, inventory mismatch,
and changed hashes can fail. Handled failures print `Recording validation failed:`
with a diagnostic on stderr and exit `1`; success exits `0`. No `valid: false`
JSON report is promised. Retain evidence and diagnose; do not edit status/hashes
to obtain a pass. Repeating is read-only but expensive.

The path may be outside the checkout; this directive is not a sandbox. It reads
the selected evidence and reports sensitive metadata. A pass does not prove speech
audibility, perceptual synchronization, complete capture, privacy safety, or
business success. See [evidence limits](recording-format.md#validation-and-evidence-limits)
and validator tests in [verification sources](#verification-sources).

### doctor

```sh
.venv/bin/python src/record_flow.py doctor
```

**Arguments:** None. **Preconditions:** Installed Python runtime dependencies.
No service, browser session, microphone prompt, or media read is required.
**Effects:** Inspect platform, expected application directories, executables on
`PATH`, and Git ignore configuration. No recording or installation.

| Field within `checks` | Type | Meaning |
| --- | --- | --- |
| `platform` | string | Python platform system name |
| `macOS` | boolean | Whether platform is Darwin |
| `chrome` | boolean | Expected Chrome app directory exists |
| `ffmpeg`, `ffprobe` | string or null | Executable paths found on `PATH` |
| `nativeAppBuilt` | boolean | Native app directory exists, not build validity |
| `recordingDirectoryIgnored` | boolean | Output path is ignored by Git |
| `microphone` | string | Permission guidance, not a permission test |
| `screenCapturePermission` | string | Capture-scope guidance |

The top-level fields are `ready` (boolean) and `checks` (object).
`ready` uses only `macOS`, `chrome`, `ffmpeg`, and `ffprobe`. The native build and
ignored-output checks do not change it.

```json
{
  "ready": true,
  "checks": {
    "platform": "Darwin",
    "macOS": true,
    "chrome": true,
    "ffmpeg": "/example/bin/ffmpeg",
    "ffprobe": "/example/bin/ffprobe",
    "nativeAppBuilt": false,
    "recordingDirectoryIgnored": true,
    "microphone": "requested only when you press Start",
    "screenCapturePermission": "not required; capture is limited to the dedicated Chrome viewport"
  }
}
```

**Failures and retry:** `ready: false` exits `1`; `true` exits `0`.
Fix missing prerequisites before repeating; successful diagnostics are not a live
installation/browser/audio test. Executable paths may be private. The literal
microphone guidance uses “Start”; the actual native action is **New Recording**.
Verification source: `_doctor` in the CLI and the documented readiness audit.

## Experimental directives

These are included in the ten public commands, but are not normal recording
dependencies. Read [Codegen instructions](codegen-prototype.md#run-the-experiment)
before invoking them. They use separate profiles, outputs, and validation.

### codegen

```sh
.venv/bin/python src/record_flow.py codegen \
  --flow "Local fixture" --url "http://127.0.0.1:18765/" \
  --allow-origin "http://127.0.0.1:18765"
```

**Arguments:** Required `--flow NAME` string uses the same safe-name rules as
nonempty `record --flow`. Required `--url URL` is the initial HTTP/HTTPS page.
Required `--allow-origin ORIGIN` is repeatable; there is no implicit approval.
Origins contain scheme/host/optional port, no credentials, query, fragment, or
path other than `/`. Origins are normalized, including default ports. The sanitized
initial URL must match an approved loopback origin. URL filtering can remove query
or fragment data and redact sensitive path parts; do not rely on them to initialize
the fixture.

**Preconditions:** A running disposable local fixture, installed Chrome, and an
Playwright CLI discoverable through `PLAYWRIGHT_CLI` or `PATH` (optional for the
main recorder, required for this experiment). This
command does not start a fixture or the main recorder service. It does not use
main-recorder state restrictions.

**Effects:** Launch a separate human-operated Codegen browser with a persistent
experimental profile outside the repository. Wait for the Codegen process to exit;
there is no command-level duration limit. Sanitize temporary generated Python
without executing it and save `manifest.json`, `flow.json`, and `summary.md` under
`recordings/`. Remove transient source through normal cleanup. The initial origin
check is not a navigation sandbox. Use no credentials/private data in the experiment.

| Result field | Type | Meaning |
| --- | --- | --- |
| `recordingId` | string | Experimental directory name |
| `outputDirectory` | string | Experimental output directory |
| `status` | string | `captured` or `incomplete` |
| `steps` | integer | Sanitized step count |
| `captureGaps` | integer | Declared unsupported-coverage count |
| `validation` | object or null | Codegen validation report on success |

Synthetic incomplete result:

```json
{
  "recordingId": "example-codegen",
  "outputDirectory": "/example/recordings/example-codegen",
  "status": "incomplete",
  "steps": 0,
  "captureGaps": 0,
  "validation": null
}
```

Even zero declared gaps can accompany an incomplete result with no supported actions.

**Failures and retry:** Missing CLI, invalid origin/name, parser failure, interrupted
capture, or validation failure can leave partial artifacts. Return JSON with exit
`0` only for `captured`; a returned `incomplete` result exits `1`. Handled exceptions
instead print text beginning `Record Flow:` and exit `1`; interruption need not
return JSON. Inspect preserved output before another capture. Repeating creates a
new directory and can reuse the experimental profile, not an idempotent retry.
Output paths/labels can be sensitive. See `test_codegen.py` under
[verification sources](#verification-sources).

### verify-codegen

```sh
.venv/bin/python src/record_flow.py verify-codegen DIRECTORY
```

**Arguments:** One required filesystem path, resolved like `verify`.
**Preconditions:** Saved experimental output; no service or Playwright process
required. **Effects:** Read and validate format version 1, `captured` status,
backend consistency, ordered supported steps, omitted input values, zero declared
gaps, privacy patterns, private permissions, artifact inventory/sizes/hashes, and
unsafe paths/symlinks. No media decode, capture, repair, or source execution.

| Result field | Type | Meaning |
| --- | --- | --- |
| `valid` | boolean | Literal `true` on success |
| `status` | string | Literal `captured` |
| `recordingId`, `flowName` | string | Manifest identity and name |
| `steps` | integer | Step count |
| `locators` | integer | Actions/assertions with captured locators |
| `captureGaps` | integer | Zero for accepted experimental output |
| `artifacts` | integer | Declared artifact count (currently two) |

Synthetic successful report:

```json
{
  "valid": true,
  "status": "captured",
  "recordingId": "example-codegen",
  "flowName": "Local fixture",
  "steps": 2,
  "locators": 1,
  "captureGaps": 0,
  "artifacts": 2
}
```

**Failures and retry:** Incomplete/malformed/unsupported data, gaps, unsafe paths,
privacy patterns, permissions, or inventory changes are failures. Handled errors
print `Codegen flow validation failed:` on stderr and exit `1`; success returns
the report with exit `0`. Repeat read-only checks as needed; preserve invalid
evidence. Metadata can be sensitive. A pass is not evidence of observed action
outcomes, timestamps, main-recorder integration, or executable authority.
See Codegen validator tests in [verification sources](#verification-sources).

## User-surface coverage

All twenty stories remain part of the functional specification. CLI access does
not replace human browser operation or imply full native-control parity.

| Story | Current surface | Future CLI coverage |
| --- | --- | --- |
| US-001 | `record` | Existing |
| US-002 | `record --flow NAME` | Existing |
| US-003 | Native Audio Input | Coordinated audio selection |
| US-004 | Native New Recording | Explicit coordinated start |
| US-005 | Person operates Chrome | No browser automation directive |
| US-006 | Native Pause; raw CLI `pause` | Coordinated pause |
| US-007 | Native Resume; raw CLI `resume` | Coordinated resume |
| US-008 | Native menu and `status` | Existing |
| US-009 | Native stop; raw CLI `stop` | Coordinated stop/save |
| US-010 | Finder and files | Proposed `list`, `inspect` |
| US-011 | `verify DIRECTORY` | Existing |
| US-012 | Reuse browser; native New Recording | Existing preparation; future coordinated start |
| US-013 | Native partial retention, `status`, files | Proposed `inspect`, `gaps`; not repair |
| US-014 | Native close or `close` | Existing |
| US-015 | `doctor` | Existing |
| US-016 | Format documentation and files | Proposed `inspect` |
| US-017 | Local files only | Proposed `list` |
| US-018 | Manifest only | Proposed `inspect` |
| US-019 | Action/snapshot files only | Proposed `actions` |
| US-020 | Gap metadata and validator only | Proposed `gaps` |

## Proposed directives

**Not implemented.** These are design requirements for future CLI development,
not commands to run now. Names and base signatures below are proposals, not
compatibility promises. No new dependency, database, or server is needed merely
to specify them. Build on the existing recording directories and format.

Use explicit user-authorized local access. These proposed path-taking commands,
like existing `verify`, are not a security sandbox. Discovery defaults to the
checkout's recording root. Future path handling must prevent manifest-relative
artifact traversal and unintended symlink escape; it must not claim that the
current CLI already enforces a new approved-root policy.

### Proposed list

**Signature:** `list` with future pagination options; no options exist yet.
**Stories:** US-010, US-017. **Preconditions:** Authorized local recording root.
**Effect:** Read directory/manifest metadata only; no media decode or mutation.
**Result:** Bounded entries with recording ID, flow name, creation time (wall-clock
nanoseconds), persisted status, audio mode, and a usable directory reference.
Include incomplete recordings rather than silently hiding failed evidence.

**Failures:** Report unreadable roots and malformed/unsupported manifests. Separate
valid entries from per-entry errors and mark partial discovery. An empty root is
different from a failed read. No automatic capture or file repair.
**Acceptance:** Stable ordering and page traversal without duplicate/omitted entries
for an unchanged root; bounded output; no media contents. Directory/manifest
foundations exist, but discovery, cursor handling, and its tests do not.
**Before implementation:** Define ordering/tie-breakers, snapshot behavior during
new writes, cursor format, page-size default/maximum, and error/exit semantics.

### Proposed inspect

**Signature:** `inspect DIRECTORY`. **Stories:** US-010, US-016, US-018.
**Preconditions:** Authorized selected directory. **Effect:** Read metadata and
bounded artifact descriptions, not raw audio/video or transcripts.
**Result:** Identity, format version, persisted status, capture scope, known duration
with units/source, audio mode/selection/device, available artifact references,
counts, pauses, declared gaps, and explicit missing/unknown evidence.

**Failures:** Missing, malformed, unsupported, or changing metadata must produce
explicit errors/uncertainty. Incomplete status must remain incomplete.
**Acceptance:** Never label manifest assertions as independently validated
integrity. Do not run full `verify` implicitly. Default output excludes media
contents. The manifest is the foundation; no inspection directive exists.
**Before implementation:** Set field schema/nullability, metadata bounds, handling
of partial manifests and concurrent writes, supported versions, and exit semantics.

### Proposed actions

**Signature:** `actions DIRECTORY` with future pagination options.
**Story:** US-019. **Preconditions:** Authorized structured-data access.
**Effect:** Read `actions.jsonl` and bounded relevant snapshot references. Never
execute page content, generated source, recorded actions, or inferred steps.
**Result:** Ordered observed records with event types, original timing/units,
supported target metadata, source position, and context availability. Preserve
recorder/diagnostic events rather than disguising them as physical user actions.

**Failures:** Report malformed lines, unsupported versions/fields, unavailable
snapshots, incomplete history, and truncation. A page read error is not end of history.
**Acceptance:** Preserve file order and observation clocks; match the
[format's timing semantics](recording-format.md#time-segments-and-alignment).
Bound records/bytes and expose continuation/end/truncation distinctly. Do not
claim precise playback offsets or complete before/after evidence.
**Foundation:** Action records and selected snapshots exist, but retrieval and
accepted end-to-end procedure reconstruction do not.
**Before implementation:** Define cursor/limit syntax, schema, snapshot linkage,
byte/record budgets, unsupported-record policy, concurrent-read consistency,
and error/exit semantics.

### Proposed gaps

**Signature:** `gaps DIRECTORY`. **Stories:** US-013, US-020.
**Preconditions:** Authorized selected metadata/diagnostics.
**Effect:** Read evidence limitations; no repair or implicit media validation.
**Result:** Declared gaps, partial status, missing artifacts/diagnostics, known
collector overflow, snapshot truncation, unsupported coverage, and unknowns.
Separate manifest declarations, observed file checks, and separately supplied
validation results. Reference existing validation only when its source is known;
the recorder does not persist a canonical validation report today.

**Failures:** Unreadable/missing diagnostics mean unknown coverage, not zero gaps.
Report malformed/unsupported sources and bounded/truncated output.
**Acceptance:** Zero declared gaps never becomes exhaustive coverage. Successful
validation never becomes business success. Preserve failed evidence.
**Foundation:** Gap metadata and validator checks exist; no comprehensive CLI
report exists. **Before implementation:** Define gap categories/source attribution,
output schema, missing-file checks, pagination/bounds, validation provenance, and
error/exit semantics.

### Future coordinated native controls

The native app already implements audio selection and coordinated capture. The
CLI does not expose input discovery/selection or capture start, and raw lifecycle
requests are insufficient for native audio. Future work must bridge this existing
native lifecycle, not replace it with browser-only socket requests.

Requirements for US-003, US-004, US-006, US-007, and US-009:

1. Establish explicit human/agent authority before exposing capture controls.
   Preparation or metadata access must never imply consent to record speech.
2. Discover/select devices while idle. Resolve the selected device at start and
   retain it across resume; report unavailable input instead of silently substituting.
3. Coordinate browser startup, microphone permissions, first samples, pause
   release, resume segments, stop reports, and finalization.
4. Distinguish accepted/in-progress, confirmed transition, saved, partial, rejected,
   and unknown outcomes. Do not call `closing` verified shutdown.
5. Define recording identity/ownership, stale-client rejection, concurrency,
   duplicate requests, cancellation, and bounded waits before multi-client use.
6. Preserve partial files and offer inspection after timeouts; do not replay
   non-idempotent operations or website actions automatically.
7. Verify actual browser/audio coordination and live failure paths under separate
   authorization. Service mocks alone cannot establish microphone release or save.

No new start/audio-selection syntax is settled here. Analysis, transcripts,
media export/upload, remote access, and automation replay are separate features,
not implied by the evidence directives.

### Future implementation acceptance

Before implementing a proposed directive, settle its listed schema/limit/identity
decisions and add the syntax to the actual parser. Use synthetic complete, partial,
malformed, unsupported, and changing recordings to verify success and failures.
Check permissions, artifact-relative path safety, bounded reads, and truthful
uncertainty. Exercise the real CLI process and consumer launcher, not only helper
functions. For `actions`, demonstrate supported procedure reconstruction while
identifying gaps and leaving unobserved outcomes unconfirmed. Native control
parity additionally requires separately authorized live microphone/browser checks.
None of these future acceptance checks has passed merely because this document exists.

## Verification sources

Current contracts were checked by static inspection, not a fresh runtime test:

- [CLI parser, dispatch, service, and diagnostics](../src/record_flow.py):
  command syntax, preparation JSON, exit codes, status enrichment, timeouts.
- [Browser recorder](../src/recording/browser.py): base response fields,
  transition requirements, pause/resume boundaries, stop and partial retention.
- [Validator](../src/recording/validation.py): report fields and validation scope.
- [Name/privacy filters](../src/recording/privacy.py): normalization and rejection.
- [Native application](../native/RecordFlow/main.swift): microphone and browser
  coordination, UI labels, shutdown/recovery.
- [Codegen adapter](../src/recording/codegen_session.py): experimental arguments,
  process/profile lifecycle, output and incomplete result.
- [Launcher/service/recorder tests](../tests/test_record_flow.py): named/automatic
  preparation, readiness versus health, audio loss, invalid transitions, pause
  exclusion, session reuse, alignment, and failed-output retention.
- [Standalone tests](../tests/test_site_agnostic.py) and
  [migration tests](../tests/test_migration.py): credential-free startup and
  checkout-independent path foundations.
- [Codegen tests](../tests/test_codegen.py): parser/session/validator boundaries.

See [validation evidence](record-flow-validation.md) for recorded results,
documentation checks, and outstanding live acceptance. A source-confirmed contract
is not evidence of fresh installed-package, browser, or microphone acceptance.
