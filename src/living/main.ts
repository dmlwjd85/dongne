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
import './packart'; // 고른 판의 그림 자리로 바꿔 끼운다 (화면 코드보다 먼저)
import './app.js';
import './home';
import './empire.css';
import { pwa } from '../pwa';

if (!['tablet','play'].includes(import.meta.env.MODE)) pwa.start(import.meta.env.BASE_URL);
