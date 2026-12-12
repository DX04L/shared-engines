# App Folder v1 — integration candidate
APP-FOLDER-001. Fixed 1×1 Samsung-inspired folder. No resizing or embedded widgets. Host owns authorization, persistence, actual App tiles and layout. Model tests: node --test components/app-folder/app-folder.test.cjs. Desktop drag detection/position preservation and actual Firebase integration remain acceptance gates. Touch long press and member management controls are implemented in the component; actual device behavior not verified. No production deploy until consumer regression tests pass.

Folder anchor is stable across member reorder. Original application IDs and launch tiles are retained; membership is separate from device layout. Candidate consumer integration is not a production acceptance claim.
