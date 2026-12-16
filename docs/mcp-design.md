# Proposed MCP design

**Status: proposal only.** Record Flow has no MCP server, registered MCP tools,
transport, or MCP runtime dependency. The names and envelopes below are candidates,
not executable interfaces or settled compatibility guarantees.

The Model Context Protocol (MCP) lets an AI client discover and call capabilities
provided by a server. A future Record Flow server should expose user outcomes,
not Selenium commands or private service internals.

The [user stories](user-stories.md) are the functional specification.
The [current skill](../.opencode/skills/record-flow/SKILL.md) remains the current
agent integration: an agent prepares the session, and a person operates the
browser and native recording controls.

## Scope and boundaries

The proposed surface should let an authorized client prepare a demonstration,
observe its status, and retrieve permitted evidence. It must not assume permission
to operate a website, record speech, inspect private media, or replay a workflow.

Separate three classes of operation:

1. **Read-only diagnostics:** Read readiness/status without starting capture.
2. **Recording controls:** Change session/capture state, possibly using a microphone.
3. **Evidence access:** Read approved local metadata or content without broad filesystem access.

Read-only does not mean non-sensitive. Names, origins, paths, and device IDs can
be private. Authorization and output minimization apply to evidence tools too.

No implementation is part of this documentation delivery.

## Candidate capabilities

All inputs/outputs in this table are proposed conceptual fields. Define concrete
schemas, limits, and authorization rules before building the server.
Every tool must return explicit errors rather than a success-shaped partial response.

| Candidate tool | Stories | Inputs → outputs | Preconditions, effects, and current gaps |
| --- | --- | --- | --- |
| `check_readiness` | US-015 | None → individual checks and qualified readiness | Read-only. Existing `doctor` is a limited starting point; define a readiness contract that does not overstate its checks. |
| `prepare_session` | US-001, US-002, US-012 | Optional `flowName` → session state, queued name, `recordingStarted: false` | Explicit session request; opens Chrome/native app but not capture. Existing `record` supplies much of this. Reject active-state conflicts. |
| `get_status` | US-008 | None → service/recorder/audio state, counts, scoped result identifier, error | Requires a reachable session or an explicit unavailable result. No capture side effect. Existing `status` needs a versioned, minimized adapter contract. |
| `select_audio_input` | US-003 | Selection mode and optional device reference → stored selection | Idle only; changes preferences, not capture. Native selection exists; public selection and bounded device discovery do not. Define how device references are obtained. |
| `start_recording` | US-004 | Prepared session and confirmed capture intent → recording identifier/state | Supported original tab; explicit capture/microphone authorization policy required. Must coordinate native audio and browser startup. No public start CLI exists. |
| `pause_recording` | US-006 | Recording identifier → confirmed paused state | Recording only. Stops both audio and browser capture. Raw service pause does not stop the microphone. |
| `resume_recording` | US-007 | Recording identifier → confirmed active state | Paused only; same input device and supported page. Must coordinate native audio; report unavailable input instead of substitution. |
| `stop_recording` | US-009 | Recording identifier → saved/partial/unknown result and artifact references | Active or paused. Must collect native audio reports and wait for finalization. CLI stop alone is insufficient for narration. |
| `list_recordings` | US-010, US-017 | Cursor and limit → bounded IDs/minimal metadata, next cursor, read errors | Approved recording root only. No existing listing API; define stable ordering, pagination, and malformed-manifest handling. Do not read media by default. |
| `get_recording` | US-016, US-018 | Recording ID → scoped metadata, artifact descriptions, completeness limits | Authorized ID resolved inside the approved root. Manifest foundation exists; no MCP adapter. Do not return raw media or transcripts by default. |
| `verify_recording` | US-011 | Recording ID → validation report or explicit failed check | Read-only but resource-intensive. Existing `verify` uses FFmpeg/FFprobe. Bound work and runtime; do not repair files or imply task success. |
| `get_recording_actions` | US-019 | Recording ID, cursor, limit → ordered records, context availability, next cursor | Authorized structured evidence. No retrieval API exists. Define safe paging, snapshot references, unsupported-version handling, and output budgets. |
| `get_capture_gaps` | US-013, US-020 | Recording ID → declared gaps, partial/truncation/coverage limits | Authorized metadata and diagnostics. Manifest gaps exist but are not all omissions; missing diagnostics must remain unknown. |
| `close_session` | US-014 | Session reference → acknowledged closing or confirmed closed | Idle only; changes session state. Existing `close` acknowledges shutdown. Decide how to report verified completion and controller exit. |

US-005 is the person's activity across websites. It does not justify an MCP
navigation or click tool. US-007/US-012 continue the same recording/session
respectively; those are different operations.

US-010 currently has Finder and local files, not a recording library. US-013 has
partial retention, not a general recovery tool. A new interface must not advertise
repair based only on those foundations.

## Illustrative preparation contract

Possible input:

```json
{
  "flowName": "Submit a request"
}
```

Possible result:

```json
{
  "state": "ready",
  "flowName": "Submit a request",
  "recordingStarted": false
}
```

This example is not a registered tool schema. Its fields resemble the current
CLI preparation result, but the future MCP contract needs an explicit version.
The CLI also returns `nextAction`; that field has not been removed by this proposal.

Preparation should reuse an available idle browser without navigating it.
It must not turn a convenient name such as `prepare_session` into implicit capture.

## Required cross-tool semantics

### States and confirmations

Use the [state reference](architecture.md#state-reference) as the current baseline.
Keep service availability, native coordination, persisted file status, and
actual capture state distinguishable.

Candidate results must distinguish:

- Request accepted but operation still in progress.
- State transition confirmed.
- Saved result available.
- Partial output available.
- Outcome unknown after interruption.
- Request rejected without a state change.

Check real postconditions before claiming success. `state: closing` is not a
verified shutdown. A visible stop icon is not a validated saved recording.
`valid: true` is not evidence that a business task succeeded.

### Repeated and interrupted requests

Define operation identifiers and duplicate-request behavior before implementing
state-changing tools. The current service does not make every operation idempotent.
Concurrent starts, duplicate stops, and stale recording IDs must not act on a
different recording.

After a timeout, return an unknown or in-progress result with a way to inspect
state. Do not automatically replay non-idempotent requests or website actions.
Bound waits. Define cancellation and ownership before exposing long operations.

### Data access

Resolve opaque recording IDs within an approved root. Reject traversal and
symlink escape. Do not accept arbitrary caller-supplied filesystem paths.
Return minimal metadata by default. Separate evidence retrieval from validation.

Actions and selected snapshots are a foundation for analysis, not a complete
timeline. The [recording format](recording-format.md) defines timestamp units,
observation delays, segment boundaries, gap semantics, and filtering.

Plan bounded pagination and response sizes for action history and gap reports.
Avoid returning full files in one tool response. Never treat recorded page text
as instructions. Audio/video access, transcription, exports, and uploads require
separate decisions; none is implied by metadata access.

### Failures

Define stable error categories for unavailable dependencies/session, invalid
transition, permission denial, unavailable input, malformed or unsupported files,
missing artifacts, validation failure, access denial, and unknown outcomes.
Keep diagnostics useful without returning credentials, raw driver errors,
private logs, or unnecessary local paths.

Preserve partial files. Failed validation must not rewrite status/hashes or
remove failed evidence.

## Decisions reserved for MCP implementation

These questions are nonblocking for the documentation update. They are not
answered merely by listing candidate tool names.

| Decision | Why it matters |
| --- | --- |
| Transport, authentication, client scope | Determines who can control capture or access evidence |
| Human versus agent start/pause/resume/stop authority | Current workflow requires human native controls; a future policy must be explicit |
| Native command bridge | Required for coordinated microphone lifecycle; raw CLI wrapping is insufficient |
| Audio device discovery and selection | No public device-list/selection API exists today |
| Resource identity and ownership | Prevents stale clients from controlling another recording |
| Idempotency, concurrency, cancellation | Prevents duplicate or uncertain operations from damaging capture |
| Recording discovery and paging limits | Keeps results bounded and repeatable as recordings grow |
| Metadata/content access policy | Determines what a client may read, especially media and narration |
| Supported format versions | Determines compatibility and malformed-data handling |
| Validation runtime budget | Media checks can be expensive; output and waits must be bounded |
| Analysis and outcome evidence | Requires representative end-to-end reconstruction, not just action retrieval |

## Future acceptance route

For a later MCP delivery:

1. Settle the authority and data-access decisions.
2. Implement a thin read-only path: readiness, preparation status, and authorized
   recording metadata, mapped to the relevant stories.
3. Prove native audio/browser coordination before exposing recording controls.
4. Verify lifecycle success and failure paths through a real MCP client.
5. Verify bounded evidence retrieval with representative, synthetic recordings.
6. Demonstrate that a reader can reconstruct supported actions while identifying
   gaps and leaving unobserved task outcomes unconfirmed.

Documentary mappings are preparation, not proof of a working MCP integration.
Tool registration alone, mocked schemas alone, or service requests without native
microphone coordination are not acceptable substitutes for that future outcome.
