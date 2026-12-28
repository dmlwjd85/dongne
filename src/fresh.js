/**
 * 배포한 뒤 첫 접속부터 새 그림이 나오게 한다.
 *
 * 화면 코드는 늘 새로 받지만 그림은 새로 그려도 파일 이름이 같다. 그래서 이 화면보다 먼저 나온 서비스 워커가
 * 아직 맡고 있으면 기기에 넣어 둔 옛 그림을 내준다. 그림을 부르기 전에 새 서비스 워커로 바꾸고 옛 보관함을 지운다.
 * vite.config.ts가 이 함수를 index.html에 그대로 심는다.
 */
export async function fresh(build, limit = 6000) {
  try {
    const sw = navigator.serviceWorker, mine = 'dongne-' + build;
    if (!sw?.controller) return;
    const older = async () => (await caches.keys()).filter(k => k.startsWith('dongne-') && k < mine);
    if (!(await older()).length) return;
    await Promise.race([new Promise(done => setTimeout(done, limit)), (async () => {
      const reg = await sw.getRegistration();
      if (!reg) return;
      if (!reg.waiting && !reg.installing) await reg.update();
      const next = reg.installing || reg.waiting;
      if (!next) return;
      await new Promise(done => {
        const step = () => {
          if (next.state === 'installed') next.postMessage('skipWaiting');
          else if (next.state === 'activated' || next.state === 'redundant') done();
        };
        sw.addEventListener('controllerchange', done, { once: true });
        next.addEventListener('statechange', step);
        step();
      });
    })()]);
    await Promise.all((await older()).map(k => caches.delete(k)));
  } catch { /* 보관함을 쓸 수 없는 브라우저에는 옛 그림도 없다 */ }
}
