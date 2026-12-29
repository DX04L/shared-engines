# Export Engine — v1.0.0 candidate

**Canonical:** `DX04L/shared-engines/engines/export` (stable ID `export-core`). The single browser print/download engine for future LF, DX, YA, SR, Hymn and other document hosts. Build-time vendor `export.v1.js` at an immutable commit/blob; never fetch this private repository at runtime. Host adapters define content, paper layout, permissions, filenames, UI and storage. No site-specific Firebase, identity, branding or data dependencies.

## One prepared paper layout

Create clean, paginated print DOM once, with explicit paper size and margins. Keep interactive sticky headers, absolute editing controls, placeholders and scroll containers out of the prepared paper. When the display is fitted by CSS transform, supply its **untransformed content** as well as its fixed-size paper element. The engine removes the fit transform only during capture, measures content, renders it proportionally into the exact output canvas, and restores the original styles. It detects blank images, releases each large canvas immediately, and tries lower resolutions on capture/encoding failures. It does not capture the on-screen scrolling viewport or upload document contents.

| Operation | v1 interface | Output |
|---|---|---|
| Print | `print(root,{paper,landscape,marginMm,pageSelector})` | Native print dialog; root is direct body child, caller removes it when finished |
| JPG | `jpg(pages,{name,rootId,dpi,quality,onProgress,save})` | 400 DPI default, iOS 300 DPI default, 300/240 fallback; single JPG or ZIP of separately named pages |
| PDF | `pdf(pages,{paper,landscape,marginMm,name,dpi,onProgress,save})` | One JPEG-backed PDF page per prepared paper; default 300 DPI |
| Word | `word(blocks,{paper,landscape,marginMm,name,font,save})` | Genuine editable DOCX paragraphs, headings, tables and merged cells; not a fake .doc or image in Word |
| Low-level | `capturePage({page,content},{rootId,dpi,quality})` | JPEG Blob, DPI, exact pixel dimensions |

A paper descriptor is `{page,content?,name?,onclone?}`; if no fitted content is needed, omit `content`. The prepared paper's dimensions should represent the printable content area (paper minus physical margins); PDF adds the chosen margin. Paper names include A3, A4, A5 and Letter or explicit mm dimensions. Word uses the same paper/margin parameters but an explicit semantic block model from the same document data: Word reflows editable content and is not guaranteed pixel-identical to JPG/PDF.

```js
const pages = [...paperRoot.children].map((page,i) => ({
  page, content: page.firstElementChild, name: 'report_' + (i+1)
}));
await CLCExport.jpg(pages, { rootId: paperRoot.id, name: 'report', dpi: 400 });
await CLCExport.pdf(pages, { rootId: paperRoot.id, paper: 'A4', marginMm: 5, name:'report' });
await CLCExport.print(paperRoot, { paper:'A4', marginMm:5, pageSelector:'.clc-export-page' });
await CLCExport.word([
  {type:'paragraph', heading:1, text:'Report'},
  {type:'table', rows:[[{text:'Heading', columnSpan:2}], ['Name', 'Role']]}
], { name:'report', paper:'A4' });
```

All download formats accept `save(blob,name)` for native/share-link/ZIP adapters. The default browser download uses an object URL and revokes it later. A PWA or embedded host may provide a user-clickable link adapter (as Hymn does). Pages are sequential to bound memory. The dependencies are pinned lazy-loaded browser libraries: html2canvas 1.4.1, JSZip 3.10.1, jsPDF 2.5.2, docx 8.5.0; hosts may supply already loaded instances. No server/API or paid AI service.

## Provenance, adoption and protection

- Previous `canvas.mjs` / `export.test.mjs` v0.1 APIs stay unchanged for existing Hymn/Markup code, including the original extraction from DX04L/hymn-system@30fb0aff826567eb9b6edd972136397f4fea340a.
- v1 references current Hymn System @5dead10e89d7452c58a796efbbe8ad668d12ae6e `js/hymn-lyrics-export.js` (prepared print pages, PDF/JPG rendering) and `js/hymn-download.js` (single/ZIP/link downloads), plus SR Serve @b8a501f305f3fdfe332e190a9e5a4c63f2e28205.
- SR Serve is the first v1 JPG integration. Existing working SR PDF and print code remain untouched in the initial bugfix; migrate with parity tests, then Hymn/other hosts incrementally. Hymn-specific editable PDF attachments and PPT remain product adapters; no production Hymn change in this round.
- Browser smoke with synthetic documents verifies exact JPG dimensions, top/bottom content, multi-file ZIP, two-page PDF, editable DOCX table and native print invocation/cleanup. Native print dialog, physical device fidelity, Word pagination/typography and legacy consumer equivalence still require real-device acceptance before broader rollout.

## Reproducible checks

`node --test engines/export/export.test.mjs engines/export/export-v1.test.cjs`

`SR_EXPORT_VENDOR=/path/to/pinned-cdn-files node engines/export/export-v1.browser.cjs` (Playwright, sharp, JSZip; optional CHROMIUM_PATH / SR_SINGLE_PROCESS). Vendor directory: html2canvas.min.js, jszip.min.js, jspdf.umd.min.js, docx.umd.js. Use the fixed URLs in `export.v1.js`. Consumer checks actual real-layout regressions independently from generic engine tests.
