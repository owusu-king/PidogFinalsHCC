"""Executable contract illustration: real local TCP, fake hardware only."""
import argparse
import asyncio
import contextlib
import time
from fakes import FakeMotion, FakePerformance, FakeVision
from wire import EncounterStopped, Peer, ProtocolError


async def encounter(peer, motion, vision, performance, scenario):
    try:
        await peer.send("HELLO")
        await peer.expect("HELLO")
        if peer.dog == "A":
            await motion.arm_listening()
            await peer.send("LISTEN_READY", attempt=1)
            # Hardware adapter has been capturing since arm_listening, not since CALL_DONE.
            direction = await motion.sound_direction(1.0)
            called = await peer.expect("CALL_DONE")
            if called.get("attempt") != 1 or direction is None:
                raise EncounterStopped("missing matching call/direction")
            await motion.orient(direction)
            obs = await vision.observe("blue")
            if not obs.found:
                # Teaching example aborts; final coordinator performs bounded retries.
                raise EncounterStopped("partner not found; search example budget exhausted")
            await peer.send("PARTNER_SEEN", target="B")
            for _ in range(2):
                reading = await motion.distance()
                if (reading.cm is None or time.monotonic() - reading.observed_at > 0.5
                        or reading.cm <= 20):
                    raise EncounterStopped("blocked or unknown path")
                # 80 cm and 20 cm are fictional simulation values, not hardware settings.
                if reading.cm <= 80:
                    break
                await motion.step_forward()
                if not (await vision.observe("blue")).found:
                    raise EncounterStopped("target lost during approach")
            else:
                raise EncounterStopped("approach budget exhausted")
            await motion.stop()
            await peer.send("ARRIVED")
            await peer.expect("PARTNER_SEEN")
            await peer.send("READY_DANCE")
            await peer.expect("READY_DANCE")
            start = time.time() + 0.1  # Shared host clock; hardware needs clock checks/lead time.
            await peer.send("START_DANCE", start_at_unix_s=start)
            await peer.expect("START_ACK")
        else:
            ready = await peer.expect("LISTEN_READY")
            if ready.get("attempt") != 1:
                raise ProtocolError("unexpected attempt")
            await motion.bark()
            await peer.send("CALL_DONE", attempt=1)
            await peer.expect("PARTNER_SEEN")
            await peer.expect("ARRIVED")
            if not (await vision.observe("red")).found:
                raise EncounterStopped("caller cannot see partner")
            await peer.send("PARTNER_SEEN", target="A")
            await peer.expect("READY_DANCE")
            await peer.send("READY_DANCE")
            proposed = await peer.expect("START_DANCE")
            start = proposed.get("start_at_unix_s")
            if type(start) not in (int, float) or not 0 < start - time.time() < 5:
                raise ProtocolError("invalid/expired start")
            await peer.send("START_ACK")
        await asyncio.sleep(max(0, start - time.time()))
        await performance.dance(play_music=peer.dog == "B")
        await peer.send("DANCE_FINISHED")
        await peer.expect("DANCE_FINISHED")
        return "FINISHED"
    except (EncounterStopped, ProtocolError, ConnectionError, asyncio.TimeoutError) as exc:
        print(f"{peer.dog}: STOPPED: {exc}", flush=True)
        with contextlib.suppress(Exception):
            await peer.send("STOP", reason=str(exc))
        return "STOPPED"
    finally:
        await motion.stop()
        await performance.stop()
        with contextlib.suppress(ConnectionError):
            await peer.close()


async def run_demo(scenario="normal"):
    loop = asyncio.get_running_loop()
    accepted = loop.create_future()

    def on_connection(reader, writer):
        if accepted.done():
            writer.close()
        else:
            accepted.set_result((reader, writer))

    server = await asyncio.start_server(on_connection, "127.0.0.1", 0, limit=4096)
    try:
        port = server.sockets[0].getsockname()[1]
        ar, aw = await asyncio.open_connection("127.0.0.1", port, limit=4096)
        br, bw = await asyncio.wait_for(accepted, 2)
        a = Peer(ar, aw, "A", "B")
        b = Peer(br, bw, "B", "A")
        motions = [FakeMotion("A", scenario == "blocked"), FakeMotion("B")]
        performances = [FakePerformance("A"), FakePerformance("B")]
        if scenario == "disconnect":
            await b.close()
        results = await asyncio.gather(
            encounter(a, motions[0], FakeVision(scenario != "not-found"), performances[0], scenario),
            encounter(b, motions[1], FakeVision(), performances[1], scenario))
        print("RESULT:", ", ".join(results), flush=True)
        return results, motions, performances
    finally:
        server.close()
        await server.wait_closed()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=["normal", "blocked", "not-found", "disconnect"], default="normal")
    args = parser.parse_args()
    result, _, _ = asyncio.run(run_demo(args.scenario))
    expected = "FINISHED" if args.scenario == "normal" else "STOPPED"
    raise SystemExit(0 if result == [expected, expected] else 1)
