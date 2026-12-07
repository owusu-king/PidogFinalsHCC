# Person 2 — partner vision (King)

King's workstream covers camera lifecycle, partner color detection, observation stability and freshness, patch setup, and camera tests. See the [technical design](../SHARED_TECH_BRIEF.md) and [interface contract](../INTERFACES.md).

## Deliverables

- Vision.observe(target_color) returns the agreed VisionObservation. Use real frame dimensions to normalize x and bounding-box area.
- Stable found/lost rules based on distinct fresh frames, with configurable duration/count and maximum age. Do not repeatedly read cached detection values and call that fresh confirmation.
- Handle no match, camera unavailable, wrong color, multiple same-colored objects, target leaving frame, and moving-head frames. If multiple objects cannot be resolved with the installed API, document this and require a controlled clear scene rather than claiming identity.
- A camera-only test showing/logging selected color, found/lost, x position, area, and observation age, plus optional frame capture for home debugging.
- Repeatable input tests from saved detection observations; webcam/recorded-frame testing only through supported tooling. The laptop fake path must work without vilib, GPIO, or a Pi camera.
- Front, side, rear patch placement recommendation based on the short classroom test.

## Reuse and boundaries

Use the detection portion of SunFounder's Ball Track example. The vision adapter reports observations to Grace's coordinator. Peter's motion adapter handles walking and head control.

Color patches are the chosen demonstration convention. No QR/ArUco or general robot recognition unless color proves unsuitable and both teams agree to change scope. Do not treat area as physical distance; the ultrasonic adapter supplies front distance.

Suggested owned files: vision.py, fake_vision.py, tests/test_vision.py, tools/check_camera.py. Do not change network schema or motion behavior independently.

## Independent acceptance

Recorded/synthetic observation tests cover centered/left/right targets, missing target, unstable one-frame flash, cached/stale result, camera failure, and reacquisition. Verify found/lost transitions and normalized outputs. Hardware check: partner patch front/side/rear, selected distance, head scan, both robot cameras. Capture failed frames and exact settings to debug at home.

No network or other person's completed code is needed: the standalone tool prints the same observation the coordinator will consume.
