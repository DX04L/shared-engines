import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const code = fs.readFileSync(new URL('./camera.v1.js', import.meta.url), 'utf8');
function fixture(getUserMedia, play = async () => {}) {
  const context = vm.createContext({ navigator: { mediaDevices: {getUserMedia} } });
  vm.runInContext(code, context);
  const canvas = {
    getContext: () => ({ drawImage() {} }),
    toBlob: (callback, type) => callback({type})
  };
  const video = {
    readyState: 2, videoWidth: 1920, videoHeight: 1080, srcObject: null,
    play, pause() {}, ownerDocument: {createElement: () => canvas}
  };
  return { video, canvas, session: context.CLCCameraV1.createSession(video) };
}

test('starts video without audio, bounds the capture, and releases tracks', async () => {
  let stopped = 0;
  const stream = {getTracks: () => [{stop: () => stopped++}]};
  const {session, video, canvas} = fixture(async constraints => {
    assert.equal(constraints.audio, false);
    assert.equal(constraints.video.facingMode.ideal, 'environment');
    return stream;
  });
  await assert.rejects(session.capture(), /尚未準備好/);
  assert.equal(await session.start(), true);
  assert.equal(video.srcObject, stream);
  assert.equal((await session.capture()).type, 'image/jpeg');
  assert.deepEqual([canvas.width, canvas.height], [1600, 900]);
  session.stop();
  assert.equal(stopped, 1);
  assert.equal(video.srcObject, null);
});

test('closing while permission is pending releases the late stream', async () => {
  let resolve, stopped = 0;
  const {session, video} = fixture(() => new Promise(accept => { resolve = accept; }));
  const pending = session.start();
  session.stop();
  resolve({getTracks: () => [{stop: () => stopped++}]});
  assert.equal(await pending, false);
  assert.equal(stopped, 1);
  assert.equal(video.srcObject, null);
});

test('playback errors release the acquired stream', async () => {
  let stopped = 0;
  const {session, video} = fixture(
    async () => ({getTracks: () => [{stop: () => stopped++}]}),
    async () => { throw new Error('play rejected'); }
  );
  await assert.rejects(session.start(), /play rejected/);
  assert.equal(stopped, 1);
  assert.equal(video.srcObject, null);
});
