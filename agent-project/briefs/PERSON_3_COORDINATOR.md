# Person 3 — coordinator and integration (Grace)

Grace's workstream covers the encounter state machine, system configuration, event ordering, sensor freshness, calling and listening turns, search and approach limits, readiness, dance scheduling, cancellation, and integration. See the [technical design](../SHARED_TECH_BRIEF.md), [interface contract](../INTERFACES.md), and [Python contracts](../example/contracts.py).

Use the communications owner's event/connection interface, Motion, Vision, and Performance adapters. Develop against fakes while these are unfinished. Readiness and stop messages must stay responsive during actions. Coordinate exclusive motion ownership for the performance adapter. The performance owner wraps existing dance/music; the coordinator invokes that adapter and does not rewrite choreography.

## Independent tests and acceptance

Cover a normal encounter; target missing/lost; blocked or invalid range; wrong-state events; timeout; STOP during step and dance; lost connection; duplicate start; failed/late start acknowledgment; and no automatic replay after reconnect. All are possible with fake collaborators. Supply one encounter runner and class integration instructions; physical acceptance remains separate.
