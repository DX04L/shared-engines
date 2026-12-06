# Pinky-L Assistant v1 — 共用 AI 引擎

ID: pinky-l-assistant; version: 1.0.0-candidate; status: extracted, syntax checked, not production accepted.
Source: [LinFamily@a3e3504f828dce82c626cf51f778832caf42f7a3](https://github.com/DX04L/LinFamily/tree/a3e3504f828dce82c626cf51f778832caf42f7a3) family/temp/index.html and functions/_lib/reading-ai.js. Extracted dynamic explanation only; fixed glossary, text, selection styling, account authorization and source-specific theology stay in each App. No data migration.

## Files
- assistant.v1.js / assistant.v1.css: dialog, selection entry (optional), dynamic explain/translate/chat, retry, bounded session history, voice meter/recording and native speech fallback, reply speech, one animated avatar in dialog. One instance per document.
- provider.v1.mjs: current Gemini server adapter for text and STT, no keys included; replace with another implementation of the same contract. TTS stays independent via host adapter.
- test.cjs: syntax and public contract checks. Not browser or live API acceptance.

## Integration (vendor at immutable revision; never runtime load private repo)
```js
const helper = PinkyLAssistant.mount({
  role: '小老師', // 小幫手、小秘書 etc.; Pinky-L brand remains
  selectionRoot: document.querySelector('.reading'), // optional; desktop can call open directly
  lookup: word => localGlossary[word] || null, // optional host-provided static explanation
  request: (payload, {signal, retry}) => siteApi(payload, {signal, retry}), // resolves {message}; errors may carry status
  transcribe: (blob, {mime,signal}) => siteSpeechApi(blob,{mime,signal}), // resolves {message}; optional
  ttsUrl: (text,lang) => siteTtsUrl(text,lang), // optional
  signIn: () => siteLogin(), // optional; host authorization remains authoritative
  createFace: () => CLCAssist.createFace({calmTalk:true}), // existing desktop avatar v21+
  avatarUrl: siteAvatarUrl, // optional fallback
  beforeAudio: () => stopReaderAudio(),
  preferenceKey: 'app-pinky-auto'
});
helper.open('selected text', optionalFixedExplanation);
// helper.close(), helper.stopAudio(), helper.destroy()
```

The host request adapter injects book/chapter/subject context and authentication. Do not transmit private content without consent; no anonymous API exposure or broadening Firestore access. No API keys in UI. No tools/actions from the chat engine. Desktop assistant shell (shared/widgets/assist) uses the same face contract; future desktop shortcut can open this engine as 小秘書 with an authorized host context, not copy separate code. Keep identity, actions and permissions separate. Role names configured per app, not separate models.

## Acceptance gates
- [x] Source extraction and syntax checks.
- [ ] LF preview adapter parity (fixed glossary and entire scripture unchanged; original fullscreen reading, selection, share/pull-refresh, dark mode; dynamic explain, multi-turn retry, translation, microphone, TTS, avatar).
- [ ] Mock adapter browser tests and real-device Chrome/Brave/iOS; authenticated live API and cancel/error; no source/voice persisted by default.
- [ ] Switch LF production after acceptance; eBook, QT, 小組教材, 國語, 數學 and desktop integrations follow one at a time. No production app changed by this extraction.

## Version 1.1 onboarding
Load `onboarding.v1.js`; call `PinkyLIntro.show({app,version,role,description,avatarUrl})`. Two actions only: 下次再提醒 (later) and 我知道了 (ack). Acknowledgement stores the existing seen flag for the app/version; Later or Escape leaves it eligible next entry. Both only close the introduction; no assistant launch, navigation, network request or cloud sync. Existing acknowledged versions remain acknowledged. Five persistence contract checks passed.

### 1.1.2 visual correction
Introduction uses the original Pinky-L blank-visor artwork plus fixed neutral eyes at the desktop avatar coordinates; no animation. Theme tokens resolve from each host (surface/card/paper, text/ink, border/line, pine/brand/main/accent), with optional `--pinky-intro-*` overrides. No hard-coded confirmation color. Existing seen keys and close-only actions unchanged.
