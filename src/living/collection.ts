/* 전국 명소 컬렉션: 게임에서 이 기기의 사람이 직접 산 명소만 모은다.
 * 시티투어에서 말이 멈춘 칸에 찍는 여행 수첩 도장과는 따로 저장하고 서로 옮기지 않는다. */
import { SPOT_LEVEL_NAMES } from '../engine/rules';
import { PACKS } from '../packs';
import { PACK_UI } from './packsel';
import { cityState } from './points';
import './collection.css';

const KEY = 'dongne-collection';
export type Collection = Record<string, string[]>;
const models = import.meta.glob<Record<string, string>>('../packs/*/models.json', { eager: true, import: 'default' });

export const spotsOf = (id: string): string[] => PACKS[id].tiles.filter((t) => t.kind === 'spot').map((t) => t.name);
export const SPOT_TOTAL = Object.keys(PACKS).reduce((n, id) => n + spotsOf(id).length, 0);

/** 지금 있는 판의 명소만 남긴다 */
export function cleanCollection(raw: unknown): Collection {
  const v = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>;
  return Object.fromEntries(Object.keys(PACKS).flatMap((id) => {
    const got = v[id];
    const mine = Array.isArray(got) ? spotsOf(id).filter((name) => got.includes(name)) : [];
    return mine.length ? [[id, mine]] : [];
  }));
}
export const addSpot = (c: Collection, city: string, name: string): Collection | null =>
  PACKS[city] && spotsOf(city).includes(name) && !c[city]?.includes(name) ? { ...c, [city]: [...(c[city] ?? []), name] } : null;
export const countOf = (c: Collection): number => Object.values(c).reduce((n, list) => n + list.length, 0);

let memory: Collection = {}; // 저장이 막힌 사생활 보호 모드에서도 이번에 켠 동안은 모은다
export function collection(): Collection {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) return cleanCollection(JSON.parse(raw));
  } catch { /* 사생활 보호 모드이거나 망가진 기록 */ }
  return memory;
}
/** 산 명소를 적는다. 처음 모은 곳이면 true */
export function collect(city: string, name: string): boolean {
  const next = addSpot(collection(), city, name);
  if (!next) return false;
  memory = next;
  try { localStorage.setItem(KEY, JSON.stringify(next)); } catch { /* 사생활 보호 모드 */ }
  return true;
}

export function showCollection(first: string): void {
  const got = collection();
  const box = document.createElement('dialog');
  box.className = 'city-find spot-book';
  box.setAttribute('aria-label', '전국 명소 컬렉션');
  const rank = (id: string) => (id === first ? 0 : got[id] ? 1 : cityState(id) === 'open' ? 2 : 3);
  const cities = Object.keys(PACKS).sort((a, b) => rank(a) - rank(b));
  const page = (id: string) => {
    const icons = models[`../packs/${id}/models.json`], mine = got[id] ?? [], spots = spotsOf(id);
    return `<section><h3>${PACK_UI[id].region} <small>${mine.length} / ${spots.length}</small></h3><ul>${spots.map((name) => mine.includes(name)
      ? `<li class="got"><img loading="lazy" alt="" src="${import.meta.env.BASE_URL}img/city/${id}/${icons[name]}-${SPOT_LEVEL_NAMES.length - 1}.webp"><b>${name}</b></li>`
      : `<li aria-label="${name}, 아직 못 모은 명소"><i aria-hidden="true">?</i><b>${name}</b></li>`).join('')}</ul></section>`;
  };
  // 첫 화면에 보이는 도시만 먼저 만들어 바로 연다. 여든여섯 곳을 한꺼번에 만들면 누르고 0.7초 뒤에야 열린다
  box.innerHTML = `<header><h2>전국 명소 컬렉션 <b>${countOf(got)} / ${SPOT_TOTAL}</b></h2><button class="shut">닫기 ×</button></header>
    <div class="found"><p>게임에서 내가 직접 산 명소만 모여요. 시티투어에서 찍은 도장은 여행 수첩에 따로 있어요.</p>${cities.splice(0, 4).map(page).join('')}</div>`;
  const list = box.querySelector('.found')!;
  const more = () => {
    if (!box.isConnected || !cities.length) return;
    list.insertAdjacentHTML('beforeend', cities.splice(0, 8).map(page).join(''));
    setTimeout(more, 30);
  };
  box.querySelector<HTMLElement>('.shut')!.onclick = () => box.close();
  box.onclick = (e) => { if (e.target === box) box.close(); };
  box.onclose = () => box.remove();
  document.body.append(box);
  box.showModal();
  requestAnimationFrame(() => setTimeout(more));
}
