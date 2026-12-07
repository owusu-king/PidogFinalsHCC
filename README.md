# PiDog encounter and dance

In class we used SunFounder PiDog V2 robots with Raspberry Pi 5 boards. The final project design has one robot call, the other locate and approach it, and both dance while one plays music. This repository contains the team design and a runnable Python prototype. The prototype exchanges messages over real local TCP and simulates sensing, movement, dance, and music.

## Final exam summary

Our project brings together sound, vision, movement, and communication between two PiDogs. We built on the course's custom dance exercise, which combined built-in PiDog movements into a Python routine. The design references SunFounder's Sound Direction Detect, Ball Track, Patrol, and Stop All Actions examples. [SunFounder Python examples](https://docs.sunfounder.com/projects/pidog/en/latest/python/play_with_python.html)

My contribution was partner vision. I worked on the camera side of the encounter so one dog could look for the other. The vision design uses a colored marker to identify the partner and reports a sighting to the coordinator. The runnable prototype in this repository uses simulated camera sightings. — King

## Team

| Person | Name | Workstream |
| --- | --- | --- |
| 1 | John | [Communications](agent-project/briefs/PERSON_1_COMMUNICATION.md) |
| 2 | King | [Partner vision](agent-project/briefs/PERSON_2_VISION.md) |
| 3 | Grace | [Coordinator and integration](agent-project/briefs/PERSON_3_COORDINATOR.md) |
| 4 | Peter | [Sound and movement](agent-project/briefs/PERSON_4_SOUND_MOVEMENT.md) |

The separate [dance and music adapter](agent-project/briefs/TASK_DANCE_MUSIC.md) still needs an owner and the original scripts and audio.

## Run the prototype

Use Python 3.10 or newer. The prototype uses the standard library. Run from the repository root. On systems that use `python3`, substitute it for `python`.

```sh
python agent-project/example/demo.py
python agent-project/example/demo.py --scenario blocked
python agent-project/example/demo.py --scenario not-found
python agent-project/example/demo.py --scenario disconnect
python -m unittest discover -s agent-project/example -p "test_*.py" -v
```

In the normal scenario, Dog A approaches the stationary Dog B, both simulate a dance, and only B simulates music. The last line is `RESULT: FINISHED, FINISHED`. In each failure scenario, both stop before dancing and print `RESULT: STOPPED, STOPPED`.

## Design and verification

- [Prototype source and tests](agent-project/example/)
- [Technical design](agent-project/SHARED_TECH_BRIEF.md)
- [Component and TCP interface contract](agent-project/INTERFACES.md)
- [Classroom hardware test plan](agent-project/CLASS_TEST_PLAN.md)
- [Validation record](agent-project/VALIDATION.md)

The repository demonstrates the local exchange and the four simulation scenarios. Physical deployment still requires robot hardware adapters, the original dance and music files, and validation on two PiDogs. The classroom video link is available separately for reviewers with access.
