"""Local interfaces shared by the PiDog team."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class VisionObservation:
    found: bool
    x_norm: float | None
    area_fraction: float
    observed_at: float  # Local monotonic time of source observation.


@dataclass(frozen=True)
class DistanceObservation:
    cm: float | None
    observed_at: float  # Local monotonic time of source observation.


class Vision(Protocol):
    async def observe(self, target_color: str) -> VisionObservation: ...


class Motion(Protocol):
    async def arm_listening(self) -> None: ...
    async def sound_direction(self, timeout_s: float) -> float | None: ...
    async def bark(self) -> None: ...
    async def orient(self, bearing_deg: float) -> None: ...
    async def distance(self) -> DistanceObservation: ...
    async def step_forward(self) -> None: ...
    async def stop(self) -> None: ...


class Performance(Protocol):
    async def dance(self, play_music: bool) -> None: ...
    async def stop(self) -> None: ...
