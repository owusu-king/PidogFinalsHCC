# Person 4 — sound and movement (Peter)

Peter's workstream covers the Motion adapter, default bark playback, direction observations, distance readings, and servo commands. See the [technical design](../SHARED_TECH_BRIEF.md) and [interface contract](../INTERFACES.md).

## Reuse first

Start with the owner's existing sound-response assignment if available, SunFounder's sound-direction example, preset movement actions, Patrol's distance/stop handling, and action completion APIs. Verify installed signatures/imports. Do not introduce a sound classifier or recreate servo trajectories.

## Deliverables

- arm_listening clears stale observations and starts capturing before LISTEN_READY is sent. sound_direction returns a fresh bearing observed while the peer calls, or None on timeout.
- bark plays the existing default bark and completes after playback/action finishes.
- orient converts source bearing into valid head/body movements. Check sign and reference frame on hardware; handle rear sources with a bounded existing body-turn action.
- distance returns a timestamped reading or explicit invalid value.
- step_forward executes one short configured action and monitors front range while moving. Unknown/invalid/stale range stops. Initial implementation stops when blocked; it does not plan detours.
- stop cancels queued search movement and invokes the supported stop API promptly, including when another action awaits completion.
- Hardware instance injection and exclusive ownership transfer for the assigned dance/music adapter. Use one shared Pidog instance per dog. Avoid calling vendor blocking completion waits on the network event loop.

## Ownership boundary

Suggested files: motion.py, fake_motion.py, tests/test_motion.py, tools/check_sound.py, tools/check_motion.py. Do not own TCP or camera detection. A fake camera event and manually triggered call substitute for those dependencies.

## Independent tests at home

Inject directions 0, 90, 180, 270 degrees and verify chosen action intent, without asserting untested physical rotation accuracy. Exercise no sound, old sound, invalid/stale distance, obstacle before movement, obstacle appearing during a step, stop during an action, and maximum search budget. Record commands to a fake driver. Assert blocked/unknown path never queues a forward action. Maintain fake mode without importing GPIO packages.

## Fast hardware acceptance

Existing bark/direction test; five calls and observed bearings. Check orientation sign and head/body limits. One short step on clear floor, then obstacle stop. Stop command works while moving. Log actual step displacement, latency, usable range, and tested speed; no invented centimeter-per-step conversion.

The sound detector reports direction, not bark identity. A quiet room and coordinated listening windows are operating assumptions. Vendor action cancellation/completion behavior must be verified; an async timeout alone cannot stop physical motion.
