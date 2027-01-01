# Human Body Illustration Engine (V1 candidate)

Reusable 3D WebGL2 holographic body illustration, extracted from Vital-X. Original source: DX04L/LinFamily@fcdebc0407486f41cf787c74c93168bce096cb09, health/figure/. This is a schematic UI engine, not an anatomical model, clinical visualization, or patient representation.

- Stable ID: human-body-illustration; version 1.2.0-candidate.
- Source: `body3d.src.js`, `organs.js`, `organ-palette.js`. Restores the original 3D organ colours and material strengths. Only the translucent skin surface uses a brighter cyan glass shader; opaque skin stays unchanged. Colour never indicates medical status.
- API: `await createBody(host,{data,meta,fit=1.16})` takes consumer-provided model URLs and optional framing factor (smaller fits larger; LF uses 1.07) and returns canvas, view, spin, layer, organ, skin, anchor, onframe, dispose and onlost. Host owns dimensions, data, auth, loading indicator, controls, accessibility and failure-only fallback. Reveal the canvas after the first successful onframe, not simply after the module imports.
- Dependencies: Three.js 0.185.0 (MIT), WebGL2, DecompressionStream, ResizeObserver, requestAnimationFrame; esbuild 0.25.12 for build-time bundling. The existing generic MakeHuman hm08 (CC0) model data and metadata remain supplied by the consumer; no real personal data or rendering snapshots.
- Build: `npm install --no-save three@0.185.0 esbuild@0.25.12`, then `npx esbuild body3d.src.js --bundle --minify --format=esm --outfile=body3d.v1.js`. Vendor at an immutable source revision; no runtime private-repo requests.
- Test: `node --test test.mjs` (requires Three.js). Local build and geometry/material checks passed; actual WebGL appearance and device acceptance pending. Initial consumer: LF Vital-X, with its host-specific drawer/health controls retained locally.

Model metadata supplies height, cam.pos, quantization s/lo, meta offsets for pos/cr/idx/edge/fib/fine/face/grid/epos/eidx, anchors (top, ear, nose, notch, crotch, chin, slices); the accompanying binary can be gzip-compressed. Do not infer health information from the model.
