# Dance and music adapter

This workstream needs an owner. The original dance and music scripts and audio are needed for the hardware adapter.

Read the shared brief and interface contract. Obtain the existing code and assets when available. Inventory callable entry points, dependencies, initial pose, duration, playback behavior, movement envelope, and cancellation support. Preserve existing choreography and music; do not rewrite it to fill missing information.

Implement Performance.dance(play_music) and Performance.stop using an injected shared robot instance. Only the designated music dog plays audio. Accept exclusive servo ownership from the coordinator; return completion after the real actions finish. Ensure supported stop APIs actually cancel playback/motion rather than merely cancelling an async wait.

## Independent tests and acceptance

With fake robot/audio drivers, verify one invocation per start, music enabled on only the designated peer, completion/failure reporting, and stop during playback/dance. Do not initialize hardware in imports or tests. Provide a standalone performance check and give the coordinator owner the adapter entry point, dependencies, and physical spacing requirements. Measure real duration/clearance and synchronization during class; do not claim the fake implementation verifies them.
