# Markup Engine — Text Annotation v0.1.0 (candidate)

This is the text-selection layer of the existing Markup Engine. It does not replace the canvas ink model or Foliate's EPUB CFI/overlay engine.

## Contract

- **Shared interaction:** add/edit note, copy, optional read aloud and Pinky-L, highlight/delete; host extras follow the common order. The host maps `highlight` to Delete Highlight for an existing mark.
- **Shared markers:** highlighter, underline and squiggly; red, yellow, green, blue, violet and orange. The first five IDs preserve existing reader settings; orange is the hex `#fb923c` for backwards compatibility. Hosts retain user-customized and historic colors.
- **Shared menu geometry:** two-column labeled action grid, limited visible rows with scrolling, six swatches; the host handles viewport positioning, theme, accessibility/localization, and platform pointer selection.
- **Shared mutation planning:** `planTextAnnotationChanges(anchors, existingAnchors, intent)` yields `create`, `update`, `remove` or `keep` for opaque stable host anchor keys. Mixed selections add missing marks, fully marked selections toggle off, restyling preserves notes, adding a note preserves the existing marker; missing or duplicate anchors do not cause implicit destruction.
- **Host ownership:** DOM ranges, rotation/reflow/CFI resolution, endpoint drag handles, reading navigation, note records, permissions, synchronization, deletion/tombstones, and actual rendering remain in host adapters. Do not migrate user records or store personal data in Shared Engines.

A host implements the common menu and delegates annotation transitions to this module. In EPUB, the existing Foliate selection/annotation adapter owns ranges, overlays and booknote storage. In QT and group-study pages, the future DOM-offset adapter must preserve existing block indices, quotes, user storage and account scopes. Bible should reuse Cozy Reader's EPUB adapter when its ordinary EPUB UI has been approved. Do not create a separate Bible annotation implementation.

## Build-time vendoring

No npm dependencies, no runtime network, no React requirement. Copy `engine.mjs` and `engine.d.mts` at an explicit immutable revision to the consumer's local vendor directory, verify byte parity, and record the revision and blob hashes. Subsequent changes originate here, with each consumer updated and tested independently. Native UI/appearance can adapt to its site theme, not fork marker policy.

## Local acceptance

Run `node --test engines/markup/text-annotation/engine.test.mjs`. Covers action order/capabilities, styles and six colors, legacy palette compatibility, new/mixed/existing marks, restyling, note-preserving intent, invalid anchors and deduplication. This is a source-only candidate until each consumer passes its own runtime/device checks. No production rollout or data migration is implied.
