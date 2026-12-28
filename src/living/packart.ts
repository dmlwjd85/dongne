/* 고른 판의 그림으로 바꿔 끼우기. 당진편은 index.html·art.js·regions.js 에 적힌 그대로 쓰고,
 * 다른 판이면 칸 그림 자리(ART)·지도 구역(REGIONS)·판 바탕 그림을 그 판 것으로 바꾼다. (app.js 보다 먼저) */
import { PACKS } from '../packs';
import { packId, packUi } from './packsel';

const w = window as unknown as { ART: unknown; REGIONS: unknown; MAPLAND?: unknown; MAPFINE?: boolean; PACKART?: Record<string, { ART: unknown; REGIONS: unknown; LAND?: unknown }> };
// The bundle holds loader functions, never the coordinates of unselected cities.
const maps = import.meta.glob<{ regions: Record<string, object>; fine?: number }>('./*/map.json', {import:'default'});
export async function setupArt() {
  const load = maps['./'+packUi.img.split('/')[1]+'/map.json'];
  const cityMap = load ? await load() : undefined;
  const pa = cityMap ? {
    ART: w.PACKART!.chungnam.ART,
    REGIONS: Object.fromEntries(Object.entries(cityMap.regions).map(([key,r]) =>
      [key, {...r,name:PACKS[packId].tiles[Number(key)].name}])),
    LAND: undefined,
  } : w.PACKART?.[packId];
  w.MAPFINE = !!cityMap?.fine;
  if ((packId !== 'dangjin' || cityMap) && pa) {
    w.ART = pa.ART;
    w.REGIONS = pa.REGIONS;
    w.MAPLAND = pa.LAND;
    const name = PACKS[packId].name;
    document.title = `동네방네 · ${name}`;
    const sub = document.querySelector('h1 .sub');
    if (sub) sub.textContent = `${name} · 살아 있는 판`;
    const kick = document.querySelector('.hkick');
    if (kick) kick.textContent = packUi.kick;
    document.querySelector('#world>.base')?.setAttribute('aria-label', `동네방네 ${name} 판`);
  }
  const credit=document.createElement('a');
  credit.href=import.meta.env.BASE_URL+(cityMap?packUi.img:'img/sl/')+'source.txt';
  credit.target='_blank';
  credit.rel='noopener';
  credit.textContent='지도 출처 · 통계청 SGIS';
  document.querySelector('.hfoot')?.append(credit);
}
