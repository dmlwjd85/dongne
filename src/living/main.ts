/* 동네방네 당진편 · 살아 있는 판 (첫 화면)
 * 불러오는 순서가 중요하다: 규칙 엔진(dn) → 판 칸 좌표(geo) → 칸 그림 자리(art) → 지도 구역(regions) → 화면(app) */
import './repo.css';
import './app.css';
import './gfx-boot'; // 화면 코드(app.js)보다 먼저: '화면 가볍게' 모드를 정해 둔다
import './dn';
import './geo.js';
import './art.js';
import './regions.js';
import './cn/art.js';
import { setupArt } from './packart';
import { setupControls } from './app.js';
import { setupHome } from './home';
import './empire.css';
import './atlas.css';
import '../ui/land-offer.css';
import { pwa } from '../pwa';

setupArt().then(() => {
  setupControls();
  setupHome();
  if (!['tablet','play'].includes(import.meta.env.MODE)) pwa.start(import.meta.env.BASE_URL);
}).catch(error => {
  console.error(error);
  const retry = document.createElement('div');
  retry.className = 'load-failed';
  retry.innerHTML = '<p>지도를 불러오지 못했어요. 연결을 확인해 주세요.</p><button>다시 시도</button> <a href="?pack=dangjin">당진편 열기</a>';
  retry.querySelector('button')!.onclick = () => location.reload();
  document.body.append(retry);
});
