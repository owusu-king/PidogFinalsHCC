"""Newline-delimited JSON framing over TCP for the PiDog prototype."""
import asyncio
import json

TYPES = {"HELLO", "LISTEN_READY", "CALL_DONE", "PARTNER_SEEN", "ARRIVED",
         "READY_DANCE", "START_DANCE", "START_ACK", "DANCE_FINISHED",
         "HEARTBEAT", "STOP"}
MAX_BYTES = 4096


class ProtocolError(Exception):
    pass


class EncounterStopped(Exception):
    pass


class Peer:
    def __init__(self, reader, writer, dog, other, encounter="demo-001"):
        self.reader, self.writer = reader, writer
        self.dog, self.other, self.encounter = dog, other, encounter
        self.seq = self.last_received = 0
        self.lock = asyncio.Lock()

    async def send(self, kind, **payload):
        if kind not in TYPES:
            raise ProtocolError("unknown event")
        async with self.lock:
            self.seq += 1
            message = dict(version=1, encounter_id=self.encounter,
                           sender=self.dog, seq=self.seq, type=kind, payload=payload)
            raw = (json.dumps(message, allow_nan=False) + "\n").encode()
            if len(raw) > MAX_BYTES:
                raise ProtocolError("oversized event")
            self.writer.write(raw)
            await self.writer.drain()
        print(f"{self.dog} -> {self.other}: {kind}", flush=True)

    async def receive(self, timeout=2.0):
        async def read_valid():
            while True:
                try:
                    raw = await self.reader.readline()
                except (ValueError, asyncio.LimitOverrunError) as exc:
                    raise ProtocolError("oversized frame") from exc
                if not raw:
                    raise ConnectionError("peer disconnected")
                if len(raw) > MAX_BYTES or not raw.endswith(b"\n"):
                    raise ProtocolError("oversized or incomplete frame")
                try:
                    msg = json.loads(raw)
                except (ValueError, UnicodeError) as exc:
                    raise ProtocolError("invalid JSON") from exc
                if not isinstance(msg, dict):
                    raise ProtocolError("expected object")
                if (type(msg.get("version")) is not int or msg["version"] != 1
                        or msg.get("encounter_id") != self.encounter
                        or msg.get("sender") != self.other
                        or type(msg.get("seq")) is not int or msg["seq"] < 1
                        or not isinstance(msg.get("type"), str)
                        or msg["type"] not in TYPES
                        or not isinstance(msg.get("payload"), dict)):
                    raise ProtocolError("invalid envelope/peer/session")
                if msg["seq"] <= self.last_received:
                    continue  # Duplicate cannot trigger an action twice.
                self.last_received = msg["seq"]
                if msg["type"] == "STOP":
                    raise EncounterStopped(str(msg["payload"].get("reason", "peer stop")))
                return msg
        return await asyncio.wait_for(read_valid(), timeout)

    async def expect(self, kind):
        msg = await self.receive()
        if msg["type"] != kind:
            raise ProtocolError(f"expected {kind}, got {msg['type']}")
        return msg["payload"]

    async def close(self):
        self.writer.close()
        await self.writer.wait_closed()
