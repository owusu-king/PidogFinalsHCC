# Validation record

Rechecked on December 7, 2026 using Python 3.14.3 on Windows.

## Automated checks

Run `python -m unittest discover -s agent-project/example -p "test_*.py" -v` from the repository root. All nine tests passed. They cover encounter outcomes, fragmented and combined frames, duplicate sequence numbers, incorrect peer and encounter IDs, non-string event types, and oversized frames.

## Command-line scenarios

Each scenario ran over loopback TCP and exited successfully after producing its expected outcome.

| Scenario | Observed result |
| --- | --- |
| Normal | Both peers finished. Only B simulated playing music. |
| Blocked | Both stopped before stepping or dancing. |
| Target missing | Both stopped before approaching or dancing. |
| Disconnected | Both stopped before dancing. |

## Hardware validation

The checks used simulated components on one computer. Classroom networking, camera and bark detection, walking, obstacle stops, playback, and timing between two physical PiDogs require the [classroom hardware tests](CLASS_TEST_PLAN.md).
