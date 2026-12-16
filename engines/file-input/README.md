# File Input Engine v1

Candidate. Browser-native file picker, camera picker, scoped file drop and paste. Existing Photo Input owns photo-specific editing. Host supplies the controls and transport.

`CLCFileInputV1.mount({ input, chooseButton, cameraInput, cameraButton, dropZone, pasteTarget, isEnabled, accept, maxBytes, maxFiles, onFiles, onRejected, onDragChange })` returns an unbind function. See tests for examples. `onFiles(files, source)` receives native File objects in selection order. Sources are `picker`, `camera`, `drop` and `paste`. Rejections report `size`, `type` or `count`. Browser checks provide feedback. Each server applies its own validation and permissions. Upload progress, cancellation, and retries belong to the transport adapter. This initial candidate delegates those to the host.

Run `node --test engines/file-input/file-input.test.cjs`. First pilot: DX Quick Drop. Advanced adapters and mobile browser validation tracked in Ideas Incubator.
