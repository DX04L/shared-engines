# Shared Confirmation Dialog v1
Adapted from Hymn System js/hymn-dialog.js and CSS (source blobs 25ae8b3af59df468eca78a96cc092ca7cf9cd39d, 840d8faa50fed22bf14d3c1e1bbbde331ef5bd61).
API: await CLCDialog.confirm(message,{title,ok,cancel,danger}); also alert and prompt. Native dialog with custom cross-platform visual styling, nested data-stack, Escape/backdrop cancel, safe default focus and restoration. No dependency or public data. Vendor at immutable revision; do not load from private repo at runtime. Quick Drop first consumer, manual mobile browser acceptance pending.
