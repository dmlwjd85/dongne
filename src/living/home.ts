/* 홈 화면 (시안 D · 밤의 판)
 * 주소에 장면·방식이 없으면 app.js가 판을 멈춰 두고(window.__dn.atHome) 여기서 고를 때까지 기다린다.
 * 위 띠의 "처음 화면" 단추로 언제든 돌아온다. */
import './home.css';
import { pwa, BUILD } from '../pwa';

interface Dn {
  atHome?: boolean;
  start(mode: 'direct' | 'auto'): void;
  stop(): void;
}
interface Mix {
  voiceOn: boolean;
  bgmOn: boolean;
  setTrack(name: string): void;
}

const w = window as unknown as { __dn: Dn; DN: { audio: Mix } };
const $ = (id: string) => document.getElementById(id) as HTMLElement;
const home = $('home');
const audio = w.DN.audio;

function sound(): void {
  $('hVoice').textContent = audio.voiceOn ? '음성 켬' : '음성 끔';
  $('hBgm').textContent = audio.bgmOn ? '음악 켬' : '음악 끔';
}

function app(): void {
  $('hInstall').hidden = !pwa.canInstall;
  $('hIos').hidden = !pwa.iosHint;
  const u = $('hUpdate') as HTMLButtonElement;
  u.textContent = { none: '업데이트 확인', checking: '확인하는 중…', latest: '최신 버전이에요', ready: '새 버전으로 바꾸기' }[pwa.update];
  u.disabled = pwa.update === 'checking';
  u.classList.toggle('primary', pwa.update === 'ready');
}

function show(): void {
  home.hidden = false;
  audio.setTrack('home');
  sound();
  ($('home').querySelector('.go.primary') as HTMLElement).focus({ preventScroll: true });
}

home.addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest<HTMLElement>('[data-go]');
  if (!b) return;
  home.hidden = true;
  w.__dn.start(b.dataset.go === 'direct' ? 'direct' : 'auto');
});
$('homeBtn').addEventListener('click', () => {
  w.__dn.stop();
  show();
});
// 소리 단추는 위 띠 단추를 그대로 눌러서 두 곳 표시가 늘 같게 한다
$('hVoice').addEventListener('click', () => { $('voiceBtn').click(); sound(); });
$('hBgm').addEventListener('click', () => { $('bgmBtn').click(); sound(); });
$('hInstall').addEventListener('click', () => void pwa.install());
$('hUpdate').addEventListener('click', () => void pwa.applyOrCheck());
$('hVer').textContent = `버전 ${BUILD}`;
pwa.onChange(app);
app();

if (w.__dn.atHome) show();
