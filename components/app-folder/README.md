# App Folder v1 — integration candidate
APP-FOLDER-001. Fixed 1×1 Samsung-inspired folder. No resizing or embedded widgets. Host owns authorization, persistence, actual App tiles and layout. Model tests: node --test components/app-folder/app-folder.test.cjs. Desktop drag detection/position preservation and actual Firebase integration remain acceptance gates. Touch long press and member management controls are implemented in the component; actual device behavior not verified. No production deploy until consumer regression tests pass.

Folder anchor is stable across member reorder. Original application IDs and launch tiles are retained; membership is separate from device layout. Candidate consumer integration is not a production acceptance claim.

Additional checks: 19 assertions exercised the committed folder model and desktop script with a mock DOM/GridStack. GridStack v10.3.1 source confirms drag event coordinate contract. Full real GridStack/browser and Firebase acceptance not established. Escape/cancel does not remove apps. Missing member records are retained rather than pruned during partial catalog loads.

Chromium component acceptance: desktop and mobile viewport/touch, rename, palette, add/reorder/remove, original anchor navigation, Escape, read-only, dissolve; all passed with actual source checksum verified. Consumer integration remains opt-in preview; no default deployment until full real GridStack and live persistence tests pass.

Picker v1.1 preview: long-press create (source fixed, multi-select with search), existing folder plus uses same picker, move to existing folder. One atomic membership action on Done; cancel has no writes. Eight model test cases executed in JS; no actual device or full GridStack regression claim.
