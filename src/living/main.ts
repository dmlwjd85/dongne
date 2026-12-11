/* 동네방네 당진편 · 살아 있는 판 (첫 화면)
 * 불러오는 순서가 중요하다: 규칙 엔진(dn) → 판 칸 좌표(geo) → 칸 그림 자리(art) → 지도 구역(regions) → 화면(app) */
import './repo.css';
import './app.css';
import './dn';
import './geo.js';
import './art.js';
import './regions.js';
import { initLite } from './lite';
initLite();
import './app.js';
import './home';
import { pwa } from '../pwa';

pwa.start(import.meta.env.BASE_URL);
