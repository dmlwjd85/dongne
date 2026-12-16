import './style.css';
import './ui/land-offer.css';
import { pwa } from './pwa';
import { installStaleGuard } from './stale';
import { App } from './ui/app';

installStaleGuard();
const app = new App(document.getElementById('app') as HTMLElement);
pwa.start(import.meta.env.BASE_URL);
pwa.onChange(() => app.refreshHome());
// 연출 시연: ?fxdemo=1 로 열면 콘솔·검수 스크립트에서 window.dongneFx(칸, 단계) 로 연출만 볼 수 있다 (판 상태는 안 바뀐다)
if (new URLSearchParams(location.search).has('fxdemo')) {
  (window as unknown as { dongneFx: App['demoFx'] }).dongneFx = (tile, level, kind) => app.demoFx(tile, level, kind);
}
