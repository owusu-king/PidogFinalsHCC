"""Deterministic events, not a physical or acoustic simulation."""
import asyncio
import time
from contracts import DistanceObservation, VisionObservation


class FakeVision:
    def __init__(self, found=True):
        self.found = found

    async def observe(self, target_color):
        return VisionObservation(self.found, 0.0 if self.found else None,
                                 0.15 if self.found else 0.0, time.monotonic())


class FakeMotion:
    def __init__(self, dog, blocked=False):
        self.dog = dog
        self.blocked = blocked
        self.steps = 0
        self.armed = False
        self.stopped = False
        self.commands = []

    def log(self, action):
        self.commands.append(action)
        print(f"{self.dog}: {action}", flush=True)

    async def arm_listening(self):
        self.armed = True
        self.log("sound detection armed")

    async def sound_direction(self, timeout_s):
        if not self.armed:
            raise RuntimeError("must arm before listening")
        self.armed = False
        return 90.0

    async def bark(self):
        self.log("default bark [simulated]")
        await asyncio.sleep(0.01)

    async def orient(self, bearing_deg):
        self.log(f"orient toward {bearing_deg} degrees [simulated]")

    async def distance(self):
        cm = 10.0 if self.blocked else (70.0 if self.steps else 100.0)
        return DistanceObservation(cm, time.monotonic())

    async def step_forward(self):
        if self.blocked:
            raise RuntimeError("blocked step requested")
        self.steps += 1
        self.log("one short step [simulated]")
        await asyncio.sleep(0.01)

    async def stop(self):
        self.stopped = True
        self.log("stop motion [simulated]")


class FakePerformance:
    def __init__(self, dog):
        self.dog = dog
        self.started = False
        self.played_music = False
        self.stopped = False

    async def dance(self, play_music):
        self.started = True
        self.played_music = play_music
        print(f"{self.dog}: dance [simulated]; music={play_music}", flush=True)
        await asyncio.sleep(0.02)

    async def stop(self):
        self.stopped = True
