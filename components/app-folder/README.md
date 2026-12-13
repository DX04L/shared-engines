# App Folder v1 — integration candidate
APP-FOLDER-001. Fixed 1×1 Samsung-inspired folder. No resizing or embedded widgets. Host owns authorization, persistence, actual App tiles and layout. Model tests: node --test components/app-folder/app-folder.test.cjs. Desktop drag detection/position preservation and actual Firebase integration remain acceptance gates. Touch long press and member management controls are implemented in the component; actual device behavior not verified. No production deploy until consumer regression tests pass.

Folder anchor is stable across member reorder. Original application IDs and launch tiles are retained; membership is separate from device layout. Candidate consumer integration is not a production acceptance claim.

Additional checks: 19 assertions exercised the committed folder model and desktop script with a mock DOM/GridStack. GridStack v10.3.1 source confirms drag event coordinate contract. Full real GridStack/browser and Firebase acceptance not established. Escape/cancel does not remove apps. Missing member records are retained rather than pruned during partial catalog loads.

Chromium component acceptance: desktop and mobile viewport/touch, rename, palette, add/reorder/remove, original anchor navigation, Escape, read-only, dissolve; all passed with actual source checksum verified. Consumer integration remains opt-in preview; no default deployment until full real GridStack and live persistence tests pass.

Picker v1.1 preview: long-press create (source fixed, multi-select with search), existing folder plus uses same picker, move to existing folder. One atomic membership action on Done; cancel has no writes. Eight model test cases executed in JS; no actual device or full GridStack regression claim.

One UI v1.2 preview: fixed 16 cells per open page (4×4), 9 mini cells externally (3×3); dots and horizontal touch swipe; borderless name, header + before color, translucent connected panel, desktop popup/mobile full-screen dialog; no per-app ellipsis, right-click/hold exposes Move only. Dissolve remains in the outer folder menu. Actual desktop icon width supplied by host where available. Ten model cases passed; physical device/browser visual and live persistence not yet verified.

Follow-up: empty cells accept reorder to end of current member list; collapsed color is translucent too. The preceding revision passed 20 mocked DOM interactions (16 slots, page dots, touch pointer swipe, move-only menu, cross-page move, header actions, read-only and close); final follow-up syntax checked. Real browser sizing and Android gestures require acceptance.

One UI v1.3: no close X; outside click/Escape close. Folder pointer drag uses the same GridStack.Engine collision solver in float mode and nearest-free-cell recovery, with a 16-slot page bound; visual movement is live, drag ghost has no backing plate. Slots persist separately in membership record; legacy state migrates on first drag. Shared desktop App Entries management menu is reused inside modal (legacy portal fallback). Only backdrop behind dialog blurs; no added blur on folder controls or drag. Model cases (including mock GridStack adapter) passed; real GridStack/browser and physical-device tests remain pending.

Follow-up: avoid stacking FLIP animations, remove backing plate on preview desktop App drags as well; Widget drag styling unchanged. Initial v1.3 passed 16 mock DOM checks including real component's shared menu API, live collision preview, atomic drop, empty slot, cancel, outside click and Escape. Follow-up JS syntax checked. No real browser/device claim.

V1.4: desktop backdrop sharp, picker backdrop sharp on all devices, mobile expanded folder only blur. Host desktop App actions reused, excluding nested folder creation; transfer atomic, source singleton dissolves. Delete delegates to existing host confirmation. Model cases passed; real browser and deployment not verified.

V1.5: desktop popup-only frost via pseudo-element, outside desktop clear; mobile styles unchanged. Member context menu uses existing desktop App Entries manager and host base actions, with the same delete confirmation; no folder-specific move submenu. Drag out closes folder, delegates drop position or transfer target to host. All 15 existing model tests passed; actual browser frost and pointer feel unverified.

Apple-inspired gesture model: 60%/82% central activation widths and heights, 500/400 ms stable dwell, 160% approach guard, 220 ms edge delay, 10% icon-size jitter tolerance. These are web tuning defaults, not known iOS constants. Reference US11500516B2. Ten model assertions passed. Consumer integration and physical verification pending; preserve fallback actions until accepted.

V1.7: square-like merge plate (12% radius); open folder backdrop resolves visible external App via host geometry and supports direct pointer drag-in. Blank desktop click closes; non-drag App press keeps folder open; canceled/outside release leaves membership unchanged. Atomic addExternal saves nearest free slot, new page if full. Eight model assertions passed; browser/device deployment not yet verified.

Live merge preview: after existing dwell threshold, display the exact shared final folder thumbnail and default name, without an additional outline/plate. Hide source and original target visually while retaining layout and hit geometry; clear on leaving, cancellation or drop. No membership write until existing drop commit. Existing model tests passed; browser appearance remains to be checked.

Compact header: 56px target at typical label sizes, 44px control hit areas, 28px visible palette, title still 2x App label. LF document-capture shell bypassed cell click handler; consumer must dispatch clc-folder-launch before openApp and honor clcAllowAppLaunch. No navigation wait. 22 existing tests passed; browser/PWA verification pending.
