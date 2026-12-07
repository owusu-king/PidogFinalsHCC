import asyncio
import contextlib
import io
import json
import unittest
from demo import run_demo
from wire import Peer, ProtocolError


class DemoTests(unittest.IsolatedAsyncioTestCase):
    async def test_normal_both_dance_only_b_plays_music(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result, motions, performances = await run_demo()
        self.assertEqual(result, ["FINISHED", "FINISHED"])
        self.assertEqual([p.started for p in performances], [True, True])
        self.assertEqual([p.played_music for p in performances], [False, True])
        self.assertEqual(motions[0].steps, 1)
        self.assertEqual(motions[1].steps, 0)

    async def test_blocked_path_never_steps_or_dances(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result, motions, performances = await run_demo("blocked")
        self.assertEqual(result, ["STOPPED", "STOPPED"])
        self.assertEqual(motions[0].steps, 0)
        self.assertFalse(any(p.started for p in performances))
        self.assertTrue(all(m.stopped for m in motions))

    async def test_missing_target_never_approaches(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result, motions, performances = await run_demo("not-found")
        self.assertEqual(result, ["STOPPED", "STOPPED"])
        self.assertEqual(motions[0].steps, 0)
        self.assertFalse(any(p.started for p in performances))

    async def test_closed_connection_never_dances(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result, motions, performances = await run_demo("disconnect")
        self.assertEqual(result, ["STOPPED", "STOPPED"])
        self.assertFalse(any(p.started for p in performances))
        self.assertTrue(all(m.stopped for m in motions))


class FramingTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        accepted = asyncio.get_running_loop().create_future()
        self.server = await asyncio.start_server(
            lambda r, w: accepted.set_result((r, w)), "127.0.0.1", 0, limit=4096)
        port = self.server.sockets[0].getsockname()[1]
        self.reader, self.writer = await asyncio.open_connection("127.0.0.1", port)
        r, w = await accepted
        self.peer = Peer(r, w, "B", "A")

    async def asyncTearDown(self):
        self.writer.close()
        await self.writer.wait_closed()
        await self.peer.close()
        self.server.close()
        await self.server.wait_closed()

    def frame(self, seq=1, sender="A", encounter="demo-001"):
        return (json.dumps(dict(version=1, encounter_id=encounter, sender=sender,
                                seq=seq, type="HELLO", payload={})) + "\n").encode()

    async def test_partial_and_combined_frames_and_duplicate(self):
        frame = self.frame()
        self.writer.write(frame[:10])
        await self.writer.drain()
        pending = asyncio.create_task(self.peer.receive())
        await asyncio.sleep(0.01)
        self.assertFalse(pending.done())
        self.writer.write(frame[10:] + frame + self.frame(seq=2))
        await self.writer.drain()
        self.assertEqual((await pending)["seq"], 1)
        self.assertEqual((await self.peer.receive())["seq"], 2)

    async def test_wrong_peer_rejected(self):
        self.writer.write(self.frame(sender="B"))
        await self.writer.drain()
        with self.assertRaises(ProtocolError):
            await self.peer.receive()

    async def test_wrong_encounter_rejected(self):
        self.writer.write(self.frame(encounter="old"))
        await self.writer.drain()
        with self.assertRaises(ProtocolError):
            await self.peer.receive()

    async def test_non_string_event_rejected(self):
        msg = json.loads(self.frame())
        msg["type"] = []
        self.writer.write((json.dumps(msg) + "\n").encode())
        await self.writer.drain()
        with self.assertRaises(ProtocolError):
            await self.peer.receive()

    async def test_oversized_frame_rejected(self):
        self.writer.write(b"x" * 4100 + b"\n")
        await self.writer.drain()
        with self.assertRaises(ProtocolError):
            await self.peer.receive()


if __name__ == "__main__":
    unittest.main()
