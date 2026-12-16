/* CLC File Input v1 | source: DX04L/shared-engines */
(function (global) {
  'use strict';

  function transferFiles(transfer) {
    const files = Array.from(transfer?.files ?? []);
    if (files.length) return files;
    return Array.from(transfer?.items ?? [])
      .filter(item => item.kind === 'file')
      .map(item => item.getAsFile())
      .filter(Boolean);
  }

  function mount({
    input, dropZone, pasteTarget = dropZone, cameraInput, chooseButton, cameraButton,
    isEnabled = () => true, accept = input?.accept, maxBytes = Infinity,
    maxFiles = input && !input.multiple ? 1 : Infinity,
    onFiles, onRejected = () => {}, onDragChange = () => {}
  }) {
    const types = String(accept ?? '').toLowerCase().split(',').map(type => type.trim()).filter(Boolean);
    const listeners = new AbortController();
    const listen = (element, event, handler) =>
      element?.addEventListener(event, handler, { signal: listeners.signal });

    function submit(files, source) {
      if (!isEnabled(source)) return;
      const accepted = [];
      const rejected = [];
      for (const file of files) {
        const mime = file.type.toLowerCase();
        const name = file.name.toLowerCase();
        if (file.size > maxBytes) rejected.push({ file, reason: 'size' });
        else if (types.length && !types.some(type => {
          if (type.startsWith('.')) return name.endsWith(type);
          if (type.endsWith('/*')) return mime.startsWith(type.slice(0, -1));
          return mime === type;
        })) rejected.push({ file, reason: 'type' });
        else if (accepted.length >= maxFiles) rejected.push({ file, reason: 'count' });
        else accepted.push(file);
      }
      if (rejected.length) onRejected(rejected, source);
      if (accepted.length) return onFiles(accepted, source);
    }

    function bindPicker(picker, button, source) {
      listen(button, 'click', () => { if (isEnabled(source)) picker?.click(); });
      listen(picker, 'change', () => {
        const files = Array.from(picker.files);
        picker.value = '';
        submit(files, source);
      });
    }

    bindPicker(input, chooseButton, 'picker');
    bindPicker(cameraInput, cameraButton, 'camera');
    listen(dropZone, 'dragover', event => {
      const transfer = event.dataTransfer;
      if (!Array.from(transfer?.types ?? []).includes('Files')) return;
      event.preventDefault();
      const allowed = isEnabled('drop');
      transfer.dropEffect = allowed ? 'copy' : 'none';
      onDragChange(allowed);
    });
    listen(dropZone, 'dragleave', event => {
      if (!event.relatedTarget || !dropZone.contains(event.relatedTarget)) onDragChange(false);
    });
    listen(dropZone, 'drop', event => {
      const files = transferFiles(event.dataTransfer);
      if (files.length || Array.from(event.dataTransfer?.types ?? []).includes('Files')) {
        event.preventDefault();
        event.stopPropagation();
      }
      onDragChange(false);
      submit(files, 'drop');
    });
    listen(pasteTarget, 'paste', event => {
      if (event.defaultPrevented || event.target?.isContentEditable ||
          event.target?.closest?.('input, textarea') || !isEnabled('paste')) return;
      const files = transferFiles(event.clipboardData);
      if (!files.length) return;
      event.preventDefault();
      submit(files, 'paste');
    });
    return () => listeners.abort();
  }

  const api = Object.freeze({ mount, transferFiles });
  if (typeof module === 'object' && module.exports) module.exports = api;
  else global.CLCFileInputV1 = api;
})(globalThis);
