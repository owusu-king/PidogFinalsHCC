# Person 1 — communications (John)

John's workstream covers TCP transport, framed messages, protocol-envelope validation, peer and session identity, sequence deduplication, liveness, and reconnection. The transport exposes messages and connection status to the coordinator. See the [technical design](../SHARED_TECH_BRIEF.md) and [interface contract](../INTERFACES.md).

## Deliverables

- Two-peer TCP with newline-delimited JSON, size limits, version/ID/session checks, send serialization, sequence deduplication, bounded waits, heartbeat, and bounded reconnect handling.
- Agreed event names and payload validation as specified by the shared contract. The coordinator owns whether a valid event is allowed in the current encounter state.
- Incoming events and connected/disconnected/liveness status exposed without blocking movement or performance cancellation.
- A communication-only runner for two laptop processes or two Pis, independent of camera, servos, dance, and music.
- Logs with encounter ID, dog ID, message type, connection status, and reason for failure.

## Ownership boundary

Suggested files: transport.py, protocol.py, network_config.py, tools/check_network.py, tests/test_network.py. Coordinator, motion, vision, performance, and their integration remain outside this assignment unless explicitly reassigned.

The supplied full fake encounter is a shared baseline, not an assignment of its entire implementation to communications. Implement transport-compatible substitutes and report integration needs to the coordinator owner. Do not change the contract without team agreement.

## Independent tests

Run two peers with fake message producers/consumers. Cover exchange of both IDs, wrong peer/session/version, fragmented/combined frames, oversized and malformed frames, duplicate sequence numbers, send/read timeout, heartbeat loss, EOF, listener starting late, bounded reconnection, and no replay of old queued events after reconnect. No robot or other person's adapter is required.

## Acceptance

One documented launch command per role, exact configured port/address, clear connection status, no indefinite wait, and passing independent communication tests. Reconnection must surface that a fresh encounter is needed; it must not resume a dance by itself. Hardware mode is not required for laptop networking tests.
