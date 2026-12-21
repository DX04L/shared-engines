# Shared Markup Engine — 0.1 candidate
User-approved architecture (2026-12-10). A new common overlay, not a replacement for existing Hymn or Readest annotation. MIT upstream Konva 10.2.1 and Perfect Freehand 1.2.3 are pinned for evaluation; see https://github.com/konvajs/konva and https://github.com/steveruizok/perfect-freehand. No runtime CDN, no backend, no React requirement. Source-only candidate, not production ready.
 
## Contract
- One session per host document page and immutable logical page dimensions. The host owns page ID, revisions, navigation, persistence, permissions, layout and toolbar. Never include the original document in the annotation state. Default no persistence; snapshot/restore explicit for eBook. Hymn must discard on exit, never save ink to ChordPro, .hymn or Firebase.
- Model: pen/highlighter/line/arrow/rectangle/ellipse/text, whole-object erase, clear, undo/redo, bounded state. Overlay: Konva renders; Perfect Freehand provides pressure-aware pen outline. Pan disables pointer interception. For a host with rotated pages, mount inside the rotated page or implement inverse transform before release; rotation is not yet validated. Reflowable eBook needs a stable anchor mapping, not fixed coordinates alone. Existing Readest text annotations remain intact.
- Export: composite(baseCanvas) returns a new canvas; original untouched, transparent ink only. Host supplies a clean page render and file-save flow. Existing PDF/JPG paths remain unchanged. No UI or export toolbar inside this engine.
- Build with npm install then npm run build; npm test and npm run test:browser. CI installs pinned dependencies and generates bundle as an artifact. Before live vendoring require lockfile, license notices, browser/real-device verification, memory/performance budget, multi-touch/palm rejection, coordinate and export checks. Current tests are synthetic.
- Consumers: Hymn web first, desktop same adapter; eBook fixed-layout pilot separately, no replacement of current reader or migration of annotation data.

## Reflowable text annotations
- [Text Annotation Engine v0.1.0 candidate](text-annotation/README.md): common selection menu, text marker styles/palette and non-destructive mutation planning; separate from fixed-page ink. First intended consumer is Cozy Reader, then Bible, QT and group study through their existing host adapters.
