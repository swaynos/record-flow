# Record Flow validation

This document associates the [user stories](user-stories.md) with existing
evidence. It is not a claim that tests were rerun for each documentation edit.
Implementation status and verification scope are separate.

## Current verification summary

The evidence below was recorded on **2026-12-15**. The documentation update
does not run the application, tests, builds, or recording fixtures.

| Area | Recorded evidence | Limit |
| --- | --- | --- |
| Python regressions | 51 tests passed; final recorded run: 18.214 seconds | Includes mocks and headless local Chrome, not complete live UI acceptance |
| Native build | Built and locally signed | Not packaged installation or notarization acceptance |
| Error-level lint and patch checks | Passed in the implementation work | Not a fresh runtime test |
| Real microphone stream | 6.7 seconds; mono 48 kHz, 16-bit PCM; 321,600 sample frames | No speech audibility or paused narration review |
| Decode and validation | 79 audio frames reported by FFprobe; full separate FFmpeg audio decode; recorder and CLI `verify` passed | Stream integrity is not perceptual synchronization |
| Native fixture shutdown | Exit code 0; controller absent; socket removed | Disposable fixture, not all shutdown paths |
| Playwright Codegen | Parser/session evidence only | Main integration gate unpassed |

## User story coverage

These are source references and previously recorded results. References to tests
identify what can be checked; they do not imply a fresh execution.

| Story | Evidence source | Established scope and remaining limits |
| --- | --- | --- |
| US-001 | `SiteAgnosticTests` in [test_site_agnostic.py](../tests/test_site_agnostic.py); native fixture | Blank credential-free startup and browser health contracts; not every native startup path |
| US-002 | `test_automatic_dock_launch_clears_stale_name_without_starting_capture`, `test_explicit_cli_name_is_queued_for_dock_start` in [test_record_flow.py](../tests/test_record_flow.py) | Queued/automatic names; safe naming and separate-directory tests also exist |
| US-003 | Audio metadata/input-loss tests in [test_record_flow.py](../tests/test_record_flow.py); native microphone check | Concrete selection and real System Default stream; live selection lockout and OS indicator checks remain unverified for current acceptance |
| US-004 | `test_internal_page_rejected_before_creating_recording`; native microphone check | Supported-page requirement and actual Dock start; no claim of all sites |
| US-005 | `test_cross_origin_reload_redirect_spa_and_pause_reuse` | Real headless Chrome on two local origins; two unrelated public sites not demonstrated |
| US-006 | `test_two_flows_with_pause_privacy_video_and_structure`, `test_stop_while_paused_discards_events_across_next_flow` | Automated pause/event/media checks; real microphone pause exclusion/release unverified |
| US-007 | Cross-origin/pause test and two-flow test | Automated resume and event discard; live narrated resume/synchronization unverified |
| US-008 | Status/health tests in [test_record_flow.py](../tests/test_record_flow.py); [service source](../src/record_flow.py) | Status fields and ready-versus-live distinction; no independent OS microphone guarantee |
| US-009 | [test_microphone_stream.py](../tests/macos/test_microphone_stream.py), successful recorded run | Native Dock start, menu-bar stop, saved media, decoding; no pause or human playback in that run |
| US-010 | `openLastRecording` in [native source](../native/RecordFlow/main.swift); known fixture output | Finder/files implementation inspected; no built-in library/player or current paired playback review |
| US-011 | Validator tests and successful independent CLI `verify` in microphone run | Supported status, media, inventory, counts, hashes, permissions; not task success |
| US-012 | Two-flow and cross-origin reuse tests | Multiple validated outputs in one local-fixture browser session |
| US-013 | Browser closure, controller loss, unsupported navigation, and audio-loss tests | Partial preservation paths; no general repair API |
| US-014 | Native microphone fixture closure | Fixture exit code 0, absent controller and socket; CLI acknowledgement alone is weaker |
| US-015 | Recorded `doctor` and `_desktop-info`; [CLI source](../src/record_flow.py) | Local diagnostics and checkout-owned paths; `ready` excludes native-build and ignored-output checks |
| US-016 | [Format reference](recording-format.md), artifact/privacy/validator source | Documentary contract and filtering logic; no automatic media privacy or outcome review |
| US-017 | Local directory/manifest foundation only | Proposed `list`; no discovery CLI or acceptance evidence |
| US-018 | Manifest foundation only | Proposed `inspect`; no metadata CLI or acceptance evidence |
| US-019 | Action/snapshot file foundation only | Proposed `actions`; no CLI retrieval or accepted end-to-end reconstruction |
| US-020 | Gap metadata and validator foundation only | Proposed `gaps`; no comprehensive CLI coverage-report interface |

## Outstanding acceptance

The previously proposed broader live acceptance includes two recordings on
unrelated public websites in one session, cross-origin navigation, video-only
and narrated modes, local playback, paused-action/media exclusion, microphone
release, and clean shutdown. These checks remain unverified; they are not
authorized or required to be run as part of this documentation-only update.

In particular, the stream check does not establish speech audibility, paused
narration exclusion, perceptual synchronization, OS microphone-indicator behavior,
or complete coverage. Existing source/tests are not substitutes for those live claims.

## Verification procedures

For future authorized implementation verification, from the checkout root:

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

This suite includes headless disposable Chrome fixtures. It is not a native
desktop or real microphone acceptance run.

The opt-in native checks below require explicit authorization:

```sh
.venv/bin/python -B tests/macos/test_record_flow_ui.py
.venv/bin/python -B tests/macos/test_microphone_stream.py
```

The full native UI harness requires Accessibility, input-event, screen-capture,
and microphone permissions. It exercises real native controls and uses screenshots.
It has an independent capture watchdog. Outputs stay in ignored `.build/record-flow-ui-*`.

The short microphone check records real input on a disposable local page using
System Default, actual Dock start, and menu-bar stop. Close existing Record Flow
sessions first. It rebuilds the UI helper, validates files, fully decodes audio
without listening or transcription, and closes its fixture/controller.
It requires Accessibility, input-event, and microphone authorization, but takes
no desktop screenshots. It uses a separate watchdog and saves private evidence
under ignored `recordings/mic-check-*`. It does not test paused narration.

The normal recorder itself does not need desktop screen-capture permission.
Do not run either native harness merely to check documentation.

## Earlier documentation review — 2026-12-15

This is a documentation-only self-review, not an independent user study or
new product acceptance run.
It describes the previous documentation revision at `0ec3a59`, including a
now-retired interface proposal. Counts and reader checks below are historical;
the CLI-first revision has its own review below.

| Reader | Reading path and questions checked | Result |
| --- | --- | --- |
| New user | [README](../README.md) → [first recording](user-guide.md#first-recording) → [failure guidance](user-guide.md#failure-and-recovery). What is the utility for? What must I install? What starts capture? Where are files? How do I validate and close? | The purpose precedes installation. The procedure covers preparation, optional sign-in/audio, native start/pause/resume/stop, Finder, verification, paired media, reuse, and closure. No source reading is required. |
| Maintainer | [Architecture](architecture.md) → [format](recording-format.md) → [Codegen](codegen-prototype.md). Why Selenium? Is Chrome bundled? Which component records audio? Why Playwright? | Dependency responsibilities and source paths are explicit. Installed Chrome, native microphone handling, and the separate optional experiment are distinguished. Current and historical evidence are separate. |
| Future interface developer (prior proposal) | Stories → state reference → the then-proposed tool contracts → evidence semantics. What exists? What is missing? What requires human action? | Twenty stable stories mapped to capabilities and proposed tools. The native audio bridge, access rules, bounded retrieval, unknown outcomes, and missing APIs were identified rather than presented as implemented. The proposal is retained in Git history, not an active dependency. |

Static checks performed for this update:

- Resolve local Markdown links and section anchors. Check table widths and
  balanced code fences. Parse the three fenced JSON examples.
- Check all 20 unique story identifiers, required story fields, and evidence
  rows. Check all 14 unique proposed MCP tools and their story references.
  US-005 is deliberately human browser activity, not an agent navigation tool.
- Inspect the CLI parser with Python's AST: all 10 public commands and three
  named options have guide entries. Match nine native control/input labels.
- Check the six exact test-method references against parsed test source.
  No project module is imported and no test is executed by these checks.
- Compare manifest/event/snapshot names, clock units, readiness scope, native
  audio coordination, and the existing 100 ms alignment check with source.
- Run `git diff --check` and inspect the tracked/untracked change inventory.
  The update contains only Markdown documentation. `docs/migration.md` is excluded.

That earlier revision described unimplemented MCP work but did not implement it.
No runtime code, dependency, recording, or original source project is changed.
The earlier documentation was subsequently committed at `0ec3a59`; the review
itself did not execute a commit or publication.

## CLI-first documentation review — 2026-12-15

**Scope:** Markdown changes based on `0ec3a59`. This is static verification and
documentation-only self-review, not an independent user study, runtime test, or
live acceptance run. The former interface proposal is replaced by the
[CLI reference](cli-reference.md). Its useful user-facing requirements are
retained as proposed CLI capabilities, not implemented behavior.

### Contract checks

Source and Python AST inspection established:

- All ten public directives have reference entries. Six argument declarations
  cover three named options and the two commands' directory positionals.
  Required/repeatable Codegen options and private-command boundaries match source.
- The reference covers four preparation fields, thirteen base recorder fields,
  conditional recorder error/resume segment index, service enrichment, seventeen
  main validation fields, six Codegen result fields, eight Codegen validation
  fields, and nine diagnostic checks.
- The eight CLI JSON examples/excerpt groups use the source field sets. Excerpts
  are labeled; real invocations return individual objects.
- State preconditions, native microphone responsibilities, missing raw stop audio
  reports, exit/error behavior, and nine native labels agree with inspected source.
- The reference documents build output before preparation JSON, the 15-second
  socket timeout versus the worker's 40-second stop wait, and acknowledgement
  versus completion. These are existing limits, not new runtime findings.
- The embedded launcher passed `/bin/sh -n` on its extracted text. Its prerequisite
  checks, `cd`, quoted `"$@"`, and `exec` were inspected. The launcher was not
  executed and no consuming-project integration was run.

An initial audit assertion expected fourteen base recorder fields; AST inspection
showed thirteen. The audit was corrected and rerun successfully. No product
change or runtime test was needed to resolve that measurement error.

### Reading-path walkthroughs

| Reader | Path and questions | Self-review result |
| --- | --- | --- |
| Consuming-project developer | [README integration](../README.md#use-from-another-project) → [launcher and complete workflow](user-guide.md#consumer-integration) → [CLI contract](cli-reference.md). How do I locate the checkout/interpreter, forward names with spaces, interpret preparation, find/validate output, and close safely? | The copyable launcher checks prerequisites and forwards streams/status without installing or recording. Absolute path handling, human handoff, native audio controls, previous-result identity, partial/unavailable/unknown outcomes, error output, and shutdown acknowledgement are explicit. The consumer does not need source imports or socket knowledge. |
| Future CLI implementer | [US-017–US-020](user-stories.md#proposed-agent-assisted-capabilities) → [proposed directives](cli-reference.md#proposed-directives) → [format](recording-format.md) → [future acceptance](cli-reference.md#future-implementation-acceptance). What do I implement and how will I know it works? | Each of `list`, `inspect`, `actions`, and `gaps` has a proposed signature, story mapping, source foundations, effects/results, failure and acceptance requirements, and unresolved schema/budget decisions. `actions` preserves record order and clock meaning, exposes context/gaps, and cannot grant replay authority. None is advertised as executable. |

These checks establish documentary coverage, not a working new directive.
Future implementation still needs parser changes, actual bounded retrieval tests,
and a real CLI/consumer demonstration. Native control parity additionally needs
authorized live audio/browser verification.

Structural checks cover all twenty story definitions with eight required fields,
twenty evidence rows, and twenty CLI surface mappings. The four proposed evidence
directives are separated from the ten existing commands. Local links/anchors,
table widths, fences, JSON examples, final newlines, and exact referenced test
names are checked without importing project modules. The final delivery reports
the resulting counts and `git diff --check` result.

The change inventory contains Markdown only, including the replacement reference.
Runtime code, dependencies, data formats, private recordings, and other projects
are unchanged. `docs/migration.md` is absent in this checkout and remains outside
the delivery. No application, build, runtime test, browser, microphone, commit,
or publication is executed for this revision. Historical results and outstanding
live acceptance above remain unchanged.

## Recorded implementation evidence — site-agnostic recorder (2026-12-15)

**Status: automated checks and real microphone-stream validation pass;
broader human-reviewed acceptance remains unverified.**

The earlier application-specific results below are historical only. The broader
acceptance proposal called for two fresh recordings in one dedicated browser session on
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

An earlier full suite: `.venv/bin/python -B -m unittest discover -s tests -v`
passed **51 tests in 19.654 seconds**. This includes real headless Chrome on
two local origins, redirects, reloads, History API routes, pause across origins,
collector reinjection, and two validated outputs from the same browser session.
The previous 94-test count included the removed EA/Gmail adapter-only tests;
it is not the applicable site-independent baseline.

Final prerequisites: `doctor` returned `ready: true` and separately reported
the native app directory and ignored outputs as present. Its aggregate readiness
checks covered macOS, Chrome, and FFmpeg/FFprobe. `_desktop-info` reported the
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

Everything in this section describes the earlier implementation, including its
panel, authentication, meter, test counts, and intermediate failures. These
features and results are not the current product contract. They are retained
to preserve negative evidence and the reasons for previous changes.

**Date:** 2026-12-11  
**Status:** Automated checks and live meter/synchronization checks pass; live
Pause/Resume behavior remains unverified.

### Historical automated checks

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

### Historical live microphone acceptance — pending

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
