/* 고른 판의 그림으로 바꿔 끼우기. 당진편은 index.html·art.js·regions.js 에 적힌 그대로 쓰고,
 * 다른 판이면 칸 그림 자리(ART)·지도 구역(REGIONS)·판 바탕 그림을 그 판 것으로 바꾼다. (app.js 보다 먼저) */
import { PACKS } from '../packs';
import { packId, packUi } from './packsel';

const w = window as unknown as { ART: unknown; REGIONS: unknown; MAPLAND?: unknown; PACKART?: Record<string, { ART: unknown; REGIONS: unknown; LAND?: unknown }> };
const pa = w.PACKART?.[packId];
if (packId !== 'dangjin' && pa) {
  w.ART = pa.ART;
  w.REGIONS = pa.REGIONS;
  w.MAPLAND = pa.LAND;
  const base = `${import.meta.env.BASE_URL}${packUi.img}base.webp`;
  document.querySelectorAll<HTMLImageElement>('img.base, img.hboard').forEach((el) => { el.src = base; });
  // 흑백 층: 그 판의 땅만 흑백(바다·다른 지역은 투명이라 처음부터 컬러)
  document.querySelector('#grayl image')?.setAttribute('href', `${import.meta.env.BASE_URL}${packUi.img}base-gray.webp`);
  const st = document.createElement('style');
  st.textContent = `.cut{background-image:url(${base})}`;
  document.head.appendChild(st);
  const name = PACKS[packId].name;
  document.title = `동네방네 · ${name}`;
  const sub = document.querySelector('h1 .sub');
  if (sub) sub.textContent = `${name} · 살아 있는 판`;
  const kick = document.querySelector('.hkick');
  if (kick) kick.textContent = packUi.kick;
  document.querySelector('img.base')?.setAttribute('alt', `동네방네 ${name} 판`);
}
