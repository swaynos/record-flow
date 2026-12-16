# Record Flow validation

## Current acceptance — site-agnostic recorder (2026-12-15)

**Status: automated checks and real microphone-stream validation pass;
broader human-reviewed acceptance remains unverified.**

The earlier application-specific results below are historical only. The current
acceptance requires two fresh recordings in one dedicated browser session on
unrelated public websites, without sign-in, including active cross-origin
navigation. One recording must be video-only and one must contain microphone
narration. Both must pass `verify`, local playback and pause exclusion checks.
Dock controls, microphone release, session reuse and clean shutdown require
human observation. Narration remains private and is reviewed only by the user.
Codegen remains experimental and outside this acceptance gate.

Initial regression reproduction: the five new site-independent startup tests
failed before the repair (two failures and three errors): credential settings
and the login import remained, no generic browser factory existed, and session
health invoked EA authentication. After removing those dependencies, all 50
then-applicable automated tests passed in 34.016 seconds.

A new cross-origin/reload/redirect/SPA/pause/session-reuse integration test
initially failed its SPA event assertion: its post-reload readiness check used
an already-satisfied frame count and dispatched the action before collector
installation. The fixture now explicitly waits for the new document's collector.
The collector also now observes History API push/replace navigation.
Fresh complete regression and live results are recorded below as available.

The native application was rebuilt and signed successfully after generalizing
its browser-session terminology. Final live acceptance and source-removal
eligibility are **not established** by this build.

Latest full suite: `.venv/bin/python -B -m unittest discover -s tests -v`
passed **51 tests in 19.654 seconds**. This includes real headless Chrome on
two local origins, redirects, reloads, History API routes, pause across origins,
collector reinjection, and two validated outputs from the same browser session.
The previous 94-test count included the removed EA/Gmail adapter-only tests;
it is not the applicable site-independent baseline.

Final prerequisites: `doctor` returned `ready: true`, including the built native
app, Chrome, FFmpeg/FFprobe and ignored outputs. `_desktop-info` reported the
standalone project and `record-flow/service` state paths only. Error-level lint
passed for the runtime, capture package and changed Python tests. One earlier
lint invocation incorrectly inferred a real WebDriver method on a mock in the
new test; the assertion now targets the explicit mock. `git diff --check` passed.

### User-requested unattended microphone stream check

The user declined the manual test and explicitly requested that the agent record
audio and establish that it is a valid stream. No narration or private playback
review was required. The idle main session was closed; the opt-in
`tests/macos/test_microphone_stream.py` exercised the actual native app and capture
engine against a disposable local browser fixture, not a signed-in website.

The first attempt never started capture: the previously compiled UI helper still
referenced a legacy bundle identifier instead of `com.recordflow.app`. It
consequently reported no running controller. The smoke check now recompiles the helper from current sources before discovery. After
closing the idle controller, a fresh attempt passed without any UI interaction
from the user.

Evidence from the successful run:

| Check | Observed result |
| --- | --- |
| Recording | Disposable local fixture recording under ignored `recordings/` |
| Audio input | System Default (built-in microphone) |
| Dock start | New Recording clicked successfully |
| Menu-bar stop | Stop and save recording clicked successfully |
| Recording validator | `valid: true`; microphone audio; complete saved state |
| WAV codec | `pcm_s16le`, mono, 48,000 Hz, 16-bit |
| WAV size | 643,278 bytes |
| Audio duration / samples | 6.7 seconds / 321,600 sample frames |
| Independent FFprobe check | 79 decoded audio frames |
| Full FFmpeg decode | Passed with `-xerror`, no playback or transcription |
| Browser video | H.264, 2320 × 1252, 6.866667 seconds, 99 captured frames |
| Structured output | 2 actions, 2 snapshots |
| Capture gaps / pauses | 0 / 0 |
| Shutdown | Fixture exit code 0; controller absent; socket removed |

This establishes a valid, nonempty real microphone stream through the recorder.
An independent CLI `verify` invocation on the saved directory also returned
`valid: true`. The final regression rerun passed **51 tests in 18.214 seconds**;
error-level lint (including the new smoke check) and `git diff --check` passed.
The rebuilt UI helper reported `{"count":0,"processIDs":[]}` after shutdown.

It does not establish speech audibility, absence of paused narration, live
synchronization, OS microphone-indicator behavior, video-only controls, or
human-reviewed playback. The successful run had no pause. Two public-site live
recordings were not performed. Those broader acceptance claims remain unverified;
source removal remains blocked. No original source was removed.

## Historical validation before the site-agnostic correction

**Date:** 2026-12-11  
**Status:** Automated checks and live meter/synchronization checks pass; live
Pause/Resume behavior remains unverified.

## Automated checks

| Check | Result | Evidence |
| --- | --- | --- |
| Existing Python tests | PASS | `.venv/bin/python -B -m unittest discover -s tests -v` — 59 tests passed. |
| Native macOS panel build | PASS | `scripts/build-record-flow.sh` built and signed `.build/RecordFlow.app`. |
| Local prerequisites | PASS | `src/record_flow.py doctor` reports macOS, Chrome, FFmpeg, FFprobe, ignored recording output, and native app ready. |
| Python error/import lint | PASS | Pylint on `src/record_flow.py`, `src/recording`, and `tests/test_record_flow.py` — 10.00/10. |
| Patch formatting | PASS | `git diff --check`. |

The automated browser fixture verified two distinct recording directories on
one browser session; ordered dialog, checkbox, select, and navigation actions;
pause exclusion for page actions and edited text; URL query/fragment removal;
absence of supplied test credentials and typed text from structured output;
H.264 viewport video decode; and artifact hashes and permissions. Separate
failure tests cover authentication loss, browser closure, controller loss, and
partial-file recovery.

The controlled synchronization-boundary test accepts an 80 ms segment-start
offset and rejects 101 ms. It checks the acceptance logic with controlled
timestamps; it is **not** a live microphone synchronization result.

## Live microphone acceptance — pending

The dedicated authenticated browser and native control panel were opened with
the flow name **Microphone synchronization test**. The user tried the panel
once. Browser video and a local raw microphone segment were written, but the
recording was left **incomplete** because audio assembly resolved the segment
filename from the wrong directory. The raw files remain in the ignored local
recordings directory; they were not deleted or overwritten. The user also
reported that the microphone level was not visible in the panel.

A second live attempt saved H.264 video and PCM WAV audio, but the measured
segment-start offset was **318.4 ms**, so validation correctly rejected it.
The user reported that the percentage readout appeared but the graphical bar
did not illuminate; phrase audibility was not confirmed.

The audio-path failure and timestamp handling were fixed. The panel now uses
an explicitly green custom meter. The second attempt's negative offset showed
that audio had started about 318 ms before the first video frame; startup now
waits for that first frame before opening the microphone, including after
Resume. This reverses the earlier ordering and should bring the measured
offset within target, but still requires a live check. The second attempt is
not accepted as a completed synchronization test.

A third user-controlled run, **Microphone synchronization alignment test**,
was saved with H.264 video and PCM WAV audio. Validation rejected its
**2,123.4 ms** offset: microphone audio started after the first video frame.

A fourth run, **Microphone sensitivity and sync check**, passed validation:
3.2 seconds of H.264 video, microphone audio, 2 actions, 1 structure snapshot,
no capture gaps, and **81.46 ms** segment-start offset (within the 100 ms
target). The user reported that the dB-scale meter was more responsive but
too sensitive. Audio contents were not inspected.

The current native build moves the meter's lower threshold from -65 to
-58 dBFS, reducing room-noise response while keeping conversational speech
visible; recorded audio is unchanged. The user approved this middle setting.

A fifth run, **Microphone meter midpoint check**, passed validation: 3.47
seconds of H.264 video, microphone audio, 3 actions, 2 structure snapshots, and
a **78.91 ms** segment-start offset (within the 100 ms target). It reports one
`frame-dom-not-inspected` capture gap. The final run contains no pause interval,
so live Pause/Resume behavior was not verified. Audio contents were not
inspected, and audibility was not independently confirmed.

The browser-capture, microphone-file, privacy, and synchronization checks pass.
Do not mark full live acceptance complete until Pause/Resume and microphone
release behavior have been observed.
