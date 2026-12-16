# User stories

These stories define the outcomes that Record Flow should provide. The Dock app,
CLI, and recording files are surfaces for these capabilities. The CLI is the
public programmatic interface for consuming applications and agents; see the
[directive specification](cli-reference.md) and
[surface coverage matrix](cli-reference.md#user-surface-coverage).
An implementation change must preserve the documented intent or explicitly
revise the contract.

## Status and vocabulary

- **Implemented:** The current product provides the capability.
- **Partial:** The current product provides only part of the intended capability.
- **Proposed:** Future work; not an available feature.

Verification is separate from implementation. Source inspection establishes what
the code attempts to do. Tests establish only the behavior they exercise.
See [validation evidence](record-flow-validation.md#user-story-coverage).
Acceptance criteria below are requirements, not claims that all live checks passed.

Use these terms consistently:

| Term | Meaning |
| --- | --- |
| Browser session | The dedicated Chrome environment |
| Workflow | The procedure a person demonstrates |
| Recording | The saved evidence of that demonstration |
| Capture | Collection of recording information |
| Viewport | The visible website area inside Chrome |
| Commentary | Optional microphone audio |
| Interaction | An observed browser action |
| Structure snapshot | A filtered representation of page structure |
| Capture gap | A reported limitation or missing portion of capture |
| Validation | Checks of saved files and metadata |
| Partial recording | A recording that did not complete successfully, or whose save is unconfirmed |

Technical names such as `flowName` keep their exact spelling.

## Session preparation

### US-001 — Prepare a browser session

**Intent:** As a user, I want a dedicated browser so that I can prepare a
demonstration without affecting my normal browser session.

- **Preconditions:** Install the prerequisites and native app.
- **Action and interface:** Run [`record`](cli-reference.md#record). See the [user guide](user-guide.md#first-recording).
- **Behavior:** Open Chrome at `about:blank` and open the Dock app. Reuse an
  available idle session without navigating it. Do not start capture.
- **Result:** A browser is available for navigation and optional user sign-in.
- **Failures and recovery:** Report browser or controller startup failure. Resolve
  missing prerequisites before retrying. Do not replace an active recording.
- **Acceptance:** A new session uses an isolated profile; no website credentials
  are required; reuse preserves the page; the result has `recordingStarted: false`;
  preparation produces no video or microphone recording.
- **Status:** Implemented. Startup contracts have automated evidence; the native
  fixture also demonstrates session availability. Not all startup paths have live review.

### US-002 — Name the next recording

**Intent:** As a user, I want a recognizable name so that I can find a recording.

- **Preconditions:** No recording is active or being saved.
- **Action and interface:** Run [`record --flow "Example workflow"`](cli-reference.md#record). Omit `--flow`
  to clear the queued name and use automatic timestamped names.
- **Behavior:** Queue a name for the next Dock start. Do not rename old recordings
  or start capture. Sanitize the name for storage.
- **Result:** The next recording has the selected display name and a unique directory.
- **Failures and recovery:** Reject empty, overlong, or sensitive names. Choose a
  safe name. Stop an active recording before changing its queued name.
- **Acceptance:** Accept 1–80 printable characters after whitespace normalization,
  subject to privacy and slug checks; consume the queued name once; never overwrite
  an existing recording; show the queued name in **New Recording — NAME**.
- **Status:** Implemented. Naming and non-overwrite contracts have automated evidence.

### US-003 — Select audio input

**Intent:** As a user, I want to choose whether and how to narrate a demonstration.

- **Preconditions:** The native app is idle.
- **Action and interface:** Use Dock **Audio Input**.
- **Behavior:** Offer **None — video only**, **System Default**, and named inputs.
  Remember the choice. Resolve the selected device at start and retain that device
  for resume. Disable selection while recording, paused, or saving.
- **Result:** The manifest identifies the requested mode and resolved microphone.
- **Failures and recovery:** Show an unavailable input rather than silently selecting
  another. Reconnect it or select a different input while idle.
- **Acceptance:** Video-only capture does not request microphone permission or save
  microphone files; microphone mode records its selection and device; input loss
  cannot silently convert a narrated recording to a successful video-only result.
- **Status:** Implemented. Metadata and failure tests exist. A real System Default
  stream passed; full current live selection/indicator acceptance remains unverified.

## Recording a workflow

### US-004 — Start when ready

**Intent:** As a user, I want an explicit start so that preparation is excluded.

- **Preconditions:** An idle browser is on a supported HTTP/HTTPS page.
- **Action and interface:** Choose Dock **New Recording**.
- **Behavior:** Prepare files, initialize optional microphone input, and activate
  capture. Show the temporary stop icon when startup succeeds.
- **Result:** A new recording is active.
- **Failures and recovery:** Reject unsupported pages before allocating capture.
  Report microphone denial or startup failure. Preserve partial evidence if capture
  started; cancellation before capture is not a saved recording.
- **Acceptance:** Session preparation alone cannot start capture; duplicate starts
  cannot create a concurrent recording; supported startup produces frames; failed
  startup is not reported as **Saved**.
- **Status:** Implemented. Automated startup checks and native microphone start evidence exist.

### US-005 — Demonstrate across websites

**Intent:** As a user, I want to record a procedure that visits more than one website.

- **Preconditions:** Capture is active in the original tab.
- **Action and interface:** Operate Chrome yourself, including links, reloads,
  redirects, and supported single-page routes.
- **Behavior:** Continue viewport capture and reinstall the interaction collector
  after navigation. Save filtered locations and supported interactions.
- **Result:** One recording covers supported parts of the multi-site workflow.
- **Failures and recovery:** An unsupported page can end capture with partial
  evidence. Frames and collector installation delays can reduce coverage.
- **Acceptance:** Supported cross-origin navigation does not require configuration
  or sign-in verification; retain ordered observed records; report known limitations
  rather than promising every website, tab, or frame is supported.
- **Status:** Implemented within documented limits. Real headless Chrome on two local
  origins has automated evidence; a two-public-site native demonstration is unverified.

### US-006 — Pause capture

**Intent:** As a user, I want to pause so that an activity is excluded.

- **Preconditions:** A recording is active.
- **Action and interface:** Choose Dock **Pause**.
  The existing [CLI `pause`](cli-reference.md#pause) lacks native audio coordination.
- **Behavior:** Stop the native audio segment, finish the browser segment, and enter
  the paused state. Exclude ordinary browser events during the pause.
- **Result:** The recording stays open without including the paused interval.
- **Failures and recovery:** Report pause failure. Do not perform sensitive work
  until the transition is complete. Use the OS microphone indicator to check access.
- **Acceptance:** Pause is available only while recording; completed pause writes
  a boundary; no ordinary paused actions enter the final action history; no paused
  video or microphone samples belong in assembled media.
- **Status:** Implemented. Automated event/media tests exist; current real microphone
  pause exclusion and release require live verification.

### US-007 — Resume the same recording

**Intent:** As a user, I want to resume so that I can continue one demonstration.

- **Preconditions:** The recording is paused. The original tab is supported.
- **Action and interface:** Hide private content, then choose Dock **Resume**.
  The existing [CLI `resume`](cli-reference.md#resume) lacks native audio coordination.
- **Behavior:** Discard queued paused events. Start new segments using the same
  recording and selected microphone device.
- **Result:** Capture continues in the existing output directory.
- **Failures and recovery:** Reject invalid state, unsupported page, or unavailable
  microphone. Report the error; do not silently switch devices.
- **Acceptance:** Keep the recording ID and device; close the pause interval; do
  not replay paused events; resume capture only through a valid transition.
- **Status:** Implemented. Automated pause/navigation/session tests exist; live
  narrated resume, playback, and synchronization remain unverified.

### US-008 — Check recording status

**Intent:** As a user, I want to know whether the recorder is ready, active, or finished.

- **Preconditions:** Use the Dock app, or a running service for CLI status.
- **Action and interface:** Inspect the Dock menu or run [`status`](cli-reference.md#status).
- **Behavior:** Report state, available output path, counts, audio information,
  queued name, and any reported error. Status must not start capture.
- **Result:** The user can distinguish ready, recording, paused, saved, and partial results.
- **Failures and recovery:** A disconnected service produces an error. Do not
  interpret stale files or a ready service as proof that the browser is live.
- **Acceptance:** Read-only status does not change recording state; distinguish
  service, recorder, and audio state; never present counts as proof of task success.
- **Status:** Implemented. Status and health contracts have automated evidence.

### US-009 — Stop and save

**Intent:** As a user, I want to save the available demonstration for later review.

- **Preconditions:** Capture is recording or paused.
- **Action and interface:** Click the temporary menu-bar **Stop and save recording** icon once.
  The existing [CLI `stop`](cli-reference.md#stop) does not provide native audio reports.
- **Behavior:** Stop the microphone, report audio segments, finalize media, and write
  the manifest, summary, and hashes. Wait for the result.
- **Result:** The Dock reports **Saved**, **Saved — video only**, or **Partial**.
- **Failures and recovery:** Preserve available files on failure. If saving cannot
  be confirmed, inspect status and output before any retry. Do not replay the workflow.
- **Acceptance:** Successful save removes the stop icon and exposes the directory;
  microphone mode needs audio; video-only mode has none; unconfirmed save is partial,
  not success; stopping while paused does not include paused actions.
- **Status:** Implemented. Native microphone start/stop/save and decoding passed;
  broader playback and pause acceptance remain unverified.

## Reviewing and managing recordings

### US-010 — Locate and review a recording

**Intent:** As a user, I want to find the files so that I can review or share them.

- **Preconditions:** A saved or partial result has an output path.
- **Action and interface:** Choose **Show recording in Finder**, or use
  `outputDirectory` from `status`. Open media in a suitable local player.
- **Behavior:** Locate the latest available result. Save video and commentary as
  separate files. Do not upload or transcribe them automatically.
- **Result:** The user can inspect available evidence on their own computer.
- **Failures and recovery:** Missing files or partial media may prevent playback.
  Keep the evidence and use `verify`; do not fabricate replacement output.
- **Acceptance:** Finder targets the reported result; `browser.mp4` is identified
  as video without embedded commentary; instructions explain external audio playback.
- **Status:** Implemented through Finder/files. No recording library or built-in
  paired player exists. Current paired playback has not been human-reviewed.

### US-011 — Validate a recording

**Intent:** As a user, I want to detect missing, damaged, or inconsistent files.

- **Preconditions:** A local recording directory and FFmpeg/FFprobe are available.
- **Action and interface:** Run [`verify "DIRECTORY"`](cli-reference.md#verify).
- **Behavior:** Check format/status, media, timestamps, counts, privacy patterns,
  permissions, artifact inventory, and hashes without rewriting output.
- **Result:** JSON with `valid: true`, or a nonzero exit and error.
- **Failures and recovery:** Reject incomplete or inconsistent data. Preserve the
  original directory. Investigate rather than editing a manifest to make it pass.
- **Acceptance:** Reject missing media and altered inventory/hashes; report
  `captureGaps`; distinguish file validity from content coverage and business success.
- **Status:** Implemented. Validator tests and an independent microphone recording
  CLI verification passed. Full audio decode was a separate smoke-check step.

### US-012 — Record another workflow

**Intent:** As a user, I want to reuse website state without setting up another browser.

- **Preconditions:** The previous result is saved or recovery has completed.
- **Action and interface:** Navigate as needed, then choose **New Recording** again.
- **Behavior:** Reuse the browser; allocate a different recording directory;
  reset event counts and segment state.
- **Result:** Separate recordings share an open browser session, not output files.
- **Failures and recovery:** Stop active capture first. If the browser is lost,
  close the idle service and prepare another session; sign in again if necessary.
- **Acceptance:** Preserve open-session website state; do not overwrite previous
  output or leak paused events into the next recording; do not promise persistence
  after browser closure.
- **Status:** Implemented. Two recordings in one browser have automated evidence.

### US-013 — Retain incomplete evidence

**Intent:** As a user, I want to identify failures and keep the evidence that survived.

- **Preconditions:** Capture or save failed, or the result is unconfirmed.
- **Action and interface:** Read the Dock error and `status`; locate available files.
- **Behavior:** Mark incomplete output and preserve available segments. The native
  controller can report segments for internal partial recovery.
- **Result:** Available evidence remains identifiable as partial.
- **Failures and recovery:** Recovery may lack media or fail itself. No public
  `recover` CLI or general file-repair procedure exists. Do not discard the directory.
- **Acceptance:** A browser, controller, or microphone failure cannot become a
  successful complete recording; recovery does not invent missing content; `verify`
  rejects incomplete status.
- **Status:** Partial. Automatic preservation paths and failure tests exist; arbitrary
  repair and a user-directed recovery interface are not provided.

### US-014 — Close the browser session

**Intent:** As a user, I want to release the dedicated browser when I finish.

- **Preconditions:** No recording is active, paused, starting, or saving.
- **Action and interface:** Choose **Close Browser Session**, or run [`close`](cli-reference.md#close).
- **Behavior:** Request service shutdown, close owned Chrome, and remove its socket.
  The Dock close path also ends the native controller.
- **Result:** The dedicated browser session ends. Recordings remain on disk.
- **Failures and recovery:** Reject close during capture. Stop and save first.
  A CLI response `state: closing` is acknowledgement, not proof of completed shutdown.
- **Acceptance:** Active output is not silently discarded; saved output stays intact;
  verified shutdown has no owned browser/service left. Quitting the Dock app alone
  must not be described as closing the browser service.
- **Status:** Implemented. The native microphone fixture verified controller exit,
  fixture exit code 0, and socket removal.

## Supporting capabilities

### US-015 — Check prerequisites

**Intent:** As a user, I want to detect setup problems before recording.

- **Preconditions:** The Python environment can import the recorder's dependencies.
- **Action and interface:** Run [`doctor`](cli-reference.md#doctor).
- **Behavior:** Report platform, Chrome path check, FFmpeg/FFprobe lookup, native
  build presence, ignored output, and permission guidance.
- **Result:** Diagnostic JSON and an exit status.
- **Failures and recovery:** Install missing requirements or build the native app.
  Missing Python dependencies can prevent `doctor` itself from starting.
- **Acceptance:** Document that `ready` depends only on macOS, Chrome,
  FFmpeg, and FFprobe; it is not a microphone test, native build validation, or
  guarantee of capture readiness.
- **Status:** Implemented within that diagnostic scope. Earlier `doctor` results
  are recorded evidence, not a fresh installation check.

### US-016 — Understand recorded information

**Intent:** As a user, I want to know what I will retain and possibly share.

- **Preconditions:** Read the documentation before capture or sharing.
- **Action and interface:** Read the [recording format](recording-format.md) and
  review local output, its summary, and validation report.
- **Behavior:** Explain artifacts, timing, redaction, capture gaps, and limitations.
- **Result:** The user can make an informed decision about use and sharing.
- **Failures and recovery:** Filtering can miss private information. Inspect media
  locally; do not assume a passed validator makes a recording safe to publish.
- **Acceptance:** Separate structured-data filtering from media privacy; distinguish
  an observed interaction, an observed page change, and an inferred task outcome.
- **Status:** Implemented through documentation and files, not an analysis interface.
  Documentary accuracy is checked against source; automatic content review is absent.

## Proposed agent-assisted capabilities

These stories do not grant permission to read private recordings. A future
CLI extension needs explicit user-authorized data access and bounded output.
See the [proposed directive contracts](cli-reference.md#proposed-directives).
No new directive below is available today. Existing native controls remain
the recording surface until [coordinated CLI controls](cli-reference.md#future-coordinated-native-controls)
are implemented and separately verified.

### US-017 — Discover recordings

**Intent:** As a user, I want an agent to find recordings so that I can select evidence.

- **Preconditions:** Future discovery directive and authorized local recording root.
- **Action and interface:** Proposed [`list`](cli-reference.md#proposed-list).
- **Behavior:** Return bounded recording identifiers and minimal metadata.
- **Result:** An agent can offer available evidence without opening media.
- **Failures and recovery:** Report unavailable roots and malformed manifests;
  preserve files; prevent access outside the approved root.
- **Acceptance:** Stable identifiers, bounded pagination, and explicit partial
  results; access scoped to the selected root; no automatic capture or media read.
- **Status:** Proposed. Local directories exist; no discovery CLI or acceptance evidence exists.

### US-018 — Inspect recording metadata

**Intent:** As a user, I want an agent to describe the evidence available for a recording.

- **Preconditions:** An authorized recording directory, discovered or selected by the user.
- **Action and interface:** Proposed [`inspect DIRECTORY`](cli-reference.md#proposed-inspect).
- **Behavior:** Return scoped manifest metadata and available artifact descriptions.
- **Result:** The agent can explain recorded scope, audio mode, and limitations.
- **Failures and recovery:** Report missing, malformed, or unsupported metadata
  without claiming completeness.
- **Acceptance:** No media or transcript in default results; bounded responses;
  incomplete metadata cannot be reported as validated output.
- **Status:** Proposed. Manifests exist; no inspection CLI exists.

### US-019 — Examine supported interactions

**Intent:** As a user, I want an agent to reconstruct the demonstrated procedure.

- **Preconditions:** Authorized structured-data access to a selected recording.
- **Action and interface:** Proposed [`actions DIRECTORY`](cli-reference.md#proposed-actions).
- **Behavior:** Return ordered, paged records with timing and relevant context.
- **Result:** The agent has evidence for a reconstruction, not executable authority.
- **Failures and recovery:** Expose missing history, unsupported fields, and read
  errors; do not execute page content or generated actions.
- **Acceptance:** Preserve order and timestamp meaning; bound responses; distinguish
  recorded actions from inferred steps; require separate permission for replay.
- **Status:** Proposed. Action files and snapshots exist; CLI retrieval and
  end-to-end reconstruction have not been implemented or accepted.

### US-020 — Identify missing evidence

**Intent:** As a user, I want an agent to separate known evidence from assumptions.

- **Preconditions:** Authorized access to a selected recording's metadata and checks.
- **Action and interface:** Proposed [`gaps DIRECTORY`](cli-reference.md#proposed-gaps),
  alongside metadata and validation.
- **Behavior:** Report declared gaps, incomplete states, truncated snapshots,
  unsupported coverage, and the limits of available validation.
- **Result:** An agent can qualify its account of the workflow.
- **Failures and recovery:** Missing diagnostics mean unknown coverage, not zero gaps.
  Return explicit uncertainty if files cannot be read.
- **Acceptance:** A zero declared-gap count cannot become a guarantee that every
  action was captured; successful validation cannot become proof of business success.
- **Status:** Proposed. Gap metadata exists; comprehensive CLI evidence reporting
  and outcome checks are not implemented.
