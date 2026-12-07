# Interface contract v1.0

This file is the source of truth for all contributors and their coding assistants. `example/contracts.py` expresses the local boundaries. Sample values and thresholds are development defaults, not validated hardware settings.

## Local component interfaces

Use async methods so network and stop handling remain responsive. Existing blocking library calls need a controlled worker/adapter, not a blocked event loop. Cancelling an async task does not itself stop a servo thread: explicitly invoke the vendor stop API.

| Interface | Signature | Meaning |
|---|---|---|
| Vision | `observe(target_color) -> VisionObservation` | Latest camera observation; no servo side effects |
| Motion | `arm_listening() -> None` | Clear old sound events and begin collecting before peer barks |
| Motion | `sound_direction(timeout_s) -> float or None` | Fresh captured bearing; 0 front, 90 right, 180 rear, 270 left |
| Motion | `bark() -> None` | Existing default bark; complete after playback/action finishes |
| Motion | `orient(bearing_deg) -> None` | One bounded head/body orientation using existing actions |
| Motion | `distance() -> DistanceObservation` | Centimeters, or None for an invalid/unavailable reading |
| Motion | `step_forward() -> None` | One configured short action, with local distance/stop monitoring |
| Motion | `stop() -> None` | Stop active motion and queued search actions; idempotent |
| Performance | `dance(play_music: bool) -> None` | Invoke existing dance; exactly one dog plays existing music |
| Performance | `stop() -> None` | Stop dance and playback through supported APIs; idempotent |

`VisionObservation`: found bool, x_norm float or None, area_fraction float, observed_at float.
- x_norm: -1 left, 0 image center, +1 right, calculated from actual frame size.
- area_fraction: detected bounding-box area divided by image area; not a distance estimate.
- observed_at: local monotonic seconds of source frame capture, not time read from a cached dictionary.
- found means a stable recent match under configured rules. Repeated reads of the same old frame do not count as multiple detections. If the camera API lacks frame timestamps, the adapter must establish freshness from frame delivery, or mark data unavailable.
- On lost target, return found=False and x_norm=None. Color detection is not a confidence score or verified robot identity.

`DistanceObservation`: cm float or None, observed_at local monotonic seconds. Reject negative, nonfinite, stale, or otherwise invalid readings. Never interpret an invalid reading as clear space.

Sound direction is source bearing in robot coordinates. Head yaw uses the vendor's own sign and range conventions. Peter's motion adapter converts the bearing before commanding a servo.

Performance receives the existing shared robot handle through construction/injection; never creates a second Pidog. Neither vision nor the coordinator imports servo-control functions directly.

## TCP wire format

UTF-8 newline-delimited JSON, one object per line. Maximum 4096 bytes including newline. TCP is a stream: buffer partial reads and handle multiple lines per read. Prefer `asyncio` streams with a size limit. Serialize concurrent sends with a lock.

```json
{"version":1,"encounter_id":"demo-001","sender":"A","seq":1,"type":"HELLO","payload":{}}
```

- version: integer 1.
- encounter_id: operator-configured matching nonempty session string on both peers. Change for a fresh encounter; do not resume an old dance after reconnect.
- sender: configured A or B; reject your own ID and the wrong peer.
- seq: sender-local increasing positive integer. Deduplicate within an encounter; duplicate seq never reruns an action.
- type: one of the events below; reject unknown values.
- payload: object; validate event-specific fields, finite numbers, and allowed enum values.
- Sequence numbers and role/state checks are separate. A valid new sequence number cannot authorize an event in the wrong state.
- Local monotonic timestamps must not be compared across robots or used as shared start times.

| Event | Sender | Required payload | Meaning |
|---|---|---|---|
| HELLO | Both | `{}` | Match peer, session, version |
| LISTEN_READY | Searcher | `{"attempt":1}` | Detector is armed; caller may bark once for this attempt |
| CALL_DONE | Caller | `{"attempt":1}` | Bark playback finished; observation may already have occurred |
| PARTNER_SEEN | Both | `{"target":"B"}` or A | Local vision confirmed the expected target |
| ARRIVED | Searcher | `{}` | Stopped at meeting distance with a fresh visual match |
| READY_DANCE | Both | `{}` | Stationary, visual confirmation, scripts loaded, space checked |
| START_DANCE | A | `{"start_at_unix_s":123.0}` | Proposed future start, after both ready |
| START_ACK | B | `{}` | Schedule accepted with sufficient remaining lead time |
| DANCE_FINISHED | Both | `{}` | Own dance completed |
| HEARTBEAT | Both | `{}` | Liveness signal; does not change encounter state |
| STOP | Either | `{"reason":"blocked"}` | Abort current encounter; stop active actions/music |

Attempt is a positive integer bounded by configured search limit. CALL_DONE must match the currently armed attempt. Target must match configured partner. Accept START_DANCE once, only from A, only after both readiness confirmations. DANCE_FINISHED is accepted only after a start.

## State and recovery rules

CONNECTING → CALLING/SEARCHING → APPROACHING → READY → SCHEDULED → DANCING → FINISHED.
Any active state may transition to STOPPED due to disconnect, liveness timeout, invalid sensor input, blocked path, exhausted search budget, received STOP, or operator cancellation. STOP must be handled even while a motion/dance function is running. Do not block message reading behind action completion.

Only the searching dog walks. Caller remains stationary except bounded orientation. Each new forward step needs fresh range data and either fresh visual steering or a fresh direction from the active call. Maximum attempts, per-action duration, total search time, and lost-target time are bounded configuration.

Vision loss during approach stops forward motion and triggers reacquisition. Once both have arrived and begun the dance, visual loss alone is expected and does not restart searching. Network loss still aborts. Ultrasonic monitoring needs phase-aware interpretation; nearby dance poses must not trigger an automatic approach routine.

Send HEARTBEAT every 1 second and abort if no valid peer message arrives for 5 seconds (initial defaults). On disconnect or EOF, abort immediately when observed. Reconnect with bounded retries and require an explicit reset or fresh encounter with new recognition and readiness checks. Discard queued actions. Reconnection is part of John's communications workstream.

## Dance timing

For the hardware implementation, confirm both Pi system clocks are synchronized; A proposes a UTC Unix start time at least 3 seconds ahead. B rejects expired/too-soon schedules. A aborts if START_ACK has not arrived at least 1 second before start. Both continue liveness checks. A sends STOP on failed acknowledgment. Distributed failure can still produce a brief unmatched start; do not promise frame-accurate synchronization.

Measure start skew during integration; agree an acceptable tolerance for the existing choreography. If clocks cannot be verified, explicitly switch to immediate message-triggered starts and label synchronization approximate. Do not substitute independent “start in two seconds” timers and claim identical start times.

## Prototype coverage

The example validates framing, message envelopes, and peer, session, and sequence checks. It demonstrates normal, blocked, missing-target, and closed-connection cases. Background STOP handling, heartbeat, reconnection, continuous obstacle monitoring, search and reacquisition, clock checks, and full hardware integration remain part of the design.
