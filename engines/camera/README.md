# Camera Engine v1

`CLCCameraV1.createSession(video)` exposes `start({ facingMode })`, `capture({ maxEdge })` and `stop()`. Use a muted, playsinline video element and start from an explicit user action. Stop on dismissal, navigation and access revocation. `start` returns false when superseded. `capture` returns a JPEG Blob. The host owns its UI, file picker fallback, and persistence. The engine uses no microphone and performs no network requests of its own.

SR directory is the initial gated pilot. Existing Photo Input and QR attendance remain independent consumers until their contracts are verified. Run `node --test engines/camera/camera.test.mjs`.
