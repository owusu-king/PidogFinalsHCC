# Shared technical brief — PiDog encounter and dance

## Goal and constraints

The design uses two SunFounder PiDog V2 robots with Raspberry Pi 5 boards on the same local network. They discover their partner, meet, and dance to music played by one dog. The laptop prototype uses simulated sensors and actions.

Reuse SunFounder libraries and examples for playback, sound direction, vision, walking, turning, distance, and stopping. Reuse existing dance/music scripts that John can provide to the assigned owner; providing old code does not assign John this work. New work is limited to adapters, coordination, communication, and tests. Do not add unique-bark classification, a new movement engine, cloud services, a separate central server, SLAM, or arbitrary-room navigation.

## Initial encounter

Dog A is the searching dog and TCP connector. Dog B is the stationary caller, TCP listener, and music player. Both use the same default bark. These are configuration roles, not different codebases. A later milestone may swap searching roles.

1. Both connect and exchange IDs and supported protocol version. Validate the configured peer.
2. A arms sound detection before sending LISTEN_READY. B then barks once and reports CALL_DONE after playback finishes. A records a fresh sound-direction observation during that window, including while B is barking.
3. A uses the existing head movement/turn actions to orient toward the observation, then checks its camera for B's color patches.
4. If B is not visible, A may perform a bounded short step only with a fresh usable sound bearing and a fresh clear forward distance reading. Stop to listen/look again. Never walk indefinitely on a remembered bearing.
5. After color confirmation, A keeps checking target position and distance during short approach steps. Stop at the configured meeting distance. Unknown, stale, or invalid distance means stop. Blocked means stop/reassess; automatic detours are deferred.
6. A reports PARTNER_SEEN and ARRIVED. B can check A's color as it comes into view; both must have fresh visual confirmation before READY_DANCE. B stays still and can request a bounded head/body orientation through its movement adapter if needed.
7. Both confirm ready with adequate space for the existing dance. A proposes a scheduled start; B acknowledges. At the agreed start both dance; only B plays music. Searching and sound-trigger reactions are disabled during dance.
8. Both report DANCE_FINISHED and return to idle. Failures transition to STOPPED; no automatic replay.

Colored patches are an agreed demonstration identity convention, not general robot recognition. Same-colored room objects may cause false positives. Sound direction does not establish sound identity or distance. A quiet classroom and coordinated calling reduce interference but do not guarantee detection.

## System map and ownership

| System | Owner | Existing implementation | Integration work |
|---|---|---|---|
| TCP + message validation | John | Python standard library | Framing, peer/session validation, timeouts, connection handling |
| Coordinator | Grace | Small state machine | Sequence, state validation, readiness, cancellation, dance scheduling |
| Sound direction and playback | Peter | SunFounder ears and default bark | Arm/capture observation, timestamp it, bound listening window |
| Looking, turning, walking, stopping | Peter | SunFounder PiDog actions | One motion owner, short actions, completion, cancellation |
| Distance/obstacle checks | Peter | SunFounder Patrol distance and stop APIs | Freshness, invalid readings, monitoring during approach |
| Camera/partner color | King | SunFounder Vilib color detection | Stable observations, normalized position, lost/freshness handling |
| Dance/music | Owner pending | Existing scripts | Accept shared PiDog instance, completion, stop support, scheduled trigger |
| Simulation | Each owner within assigned component | Standard-library fakes supplied | Reproducible component and integration scenarios |

Only one application-owned `Pidog` instance per physical robot. Only the motion adapter issues servo commands. Dance receives exclusive motion ownership; vision never commands servos. Do not run standalone SunFounder examples alongside the integrated application. Adapt their functions instead.

## Milestones and dependencies

- M0: All assigned component owners read interface v1 and run the supplied simulation. No hardware dependency.
- M1: Each owner passes their standalone tests using fake collaborators. No dependency on another completed adapter.
- M2: Combine real TCP with fake sensors/actions. Then replace one fake adapter at a time.
- M3: Classroom: communication first, camera detection second; then default-bark direction, short movement/stop, and one encounter/dance.

Final integration depends on the required systems. Development does not: fake inputs/outputs replace missing components. Changes to shared interfaces must be agreed by all owners and reflected in the contract and example before use.

## Configuration still requiring evidence

Python and installed pidog/robot-hat/vilib versions; original dance/music files and entry points; peer IP and TCP port; school network permission for device-to-device traffic; each dog's patch color and placement; detection stability and maximum age; usable bark range; movement speed and step limit; clear-path and meeting distances; dance movement envelope and music duration.

All physical thresholds are class-tuned configuration. Do not copy the Patrol example's distance threshold as proof that the dogs have enough room to dance.

## Hardware design references

- Use sound bearings from the detector when a fresh sound event is available. [Sound Direction Detect](https://docs.sunfounder.com/projects/pidog/en/latest/python/py_b11_sound_direction.html)
- Reuse Vilib color observations and route head and body movement through the motion adapter. [Ball Track](https://docs.sunfounder.com/projects/pidog/en/latest/python/py_13_ball_track.html)
- Reuse distance checks and obstacle-stop behavior. [Patrol](https://docs.sunfounder.com/projects/pidog/en/latest/python/py_3_patrol.html)
- Use action completion and stop APIs while keeping the network event loop responsive. [Stop All Actions](https://docs.sunfounder.com/projects/pidog/en/latest/python/py_b5_stop_action.html)
- Use standard-library streams for TCP networking. [Python asyncio streams](https://docs.python.org/3/library/asyncio-stream.html)

Verify actual installed APIs before adapting examples; documentation and existing class scripts may use different import paths or signatures.
