/* 고른 판의 그림으로 바꿔 끼우기. 당진편은 index.html·art.js·regions.js 에 적힌 그대로 쓰고,
 * 다른 판이면 칸 그림 자리(ART)·지도 구역(REGIONS)·판 바탕 그림을 그 판 것으로 바꾼다. (app.js 보다 먼저) */
import dj from './dj/map.json';
import ss from './ss/map.json';
import sc from './sc/map.json';
import pt from './pt/map.json';
import { PACKS } from '../packs';
import { packId, packUi } from './packsel';

const w = window as unknown as { ART: unknown; REGIONS: unknown; MAPLAND?: unknown; PACKART?: Record<string, { ART: unknown; REGIONS: unknown; LAND?: unknown }> };
// 대전·서산·순천·평택은 충남과 같은 액자·꼭짓점 배치를 쓰고 지도 구역은 자체 36칸 순서를 쓴다.
const maps = { daejeon: dj, seosan: ss, suncheon: sc, pyeongtaek: pt };
const cityMap = maps[packId as keyof typeof maps];
const pa = cityMap ? {
  ART: w.PACKART!.chungnam.ART,
  REGIONS: Object.fromEntries(Object.entries(cityMap.regions).map(([key,r]) =>
    [key, {...r,name:PACKS[packId].tiles[Number(key)].name}])),
  LAND: undefined,
} : w.PACKART?.[packId];
if (packId !== 'dangjin' && pa) {
  if(cityMap){
    const credit=document.createElement('a');
    credit.href=import.meta.env.BASE_URL+packUi.img+'source.txt';
    credit.target='_blank';
    credit.rel='noopener';
    credit.textContent='지도 출처 · 통계청 SGIS';
    credit.style.color='inherit';
    document.querySelector('.hfoot')?.append(credit);
  }
  w.ART = pa.ART;
  w.REGIONS = pa.REGIONS;
  w.MAPLAND = pa.LAND;
  const base = `${import.meta.env.BASE_URL}${packUi.img}${cityMap?'home':'base'}.webp`;
  // 판 바탕·흑백 층·솟는 조각(.cut)은 app.js가 그 판의 조각 그림(img/(판)/tiles)으로 채운다
  document.querySelectorAll<HTMLImageElement>('img.hboard').forEach((el) => { el.src = base; });
  const name = PACKS[packId].name;
  document.title = `동네방네 · ${name}`;
  const sub = document.querySelector('h1 .sub');
  if (sub) sub.textContent = `${name} · 살아 있는 판`;
  const kick = document.querySelector('.hkick');
  if (kick) kick.textContent = packUi.kick;
  document.querySelector('#world>.base')?.setAttribute('aria-label', `동네방네 ${name} 판`);
}
