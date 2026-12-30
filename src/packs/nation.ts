/* 전국편 도시의 판을 자료(city.json) 하나로 만든다.
 * 규칙, 승리 조건, 땅값 산식은 다른 도시와 같다. 도시마다 다른 것은 이름, 소개글, 그림, 자리뿐이다. */
import { inflate, roundMan } from '../engine/money';
import { SPOT_PRICE, MAN } from '../engine/rules';
import type { MarketRow, PackTile, RegionPack } from './types';
import type { PackUi } from '../living/packsel';
import type { Pitch } from '../living/pitch';
import { dangjin } from './dangjin';

type StoryKind = 'see' | 'old' | 'eat';
export type CityTile =
  | { kind: 'start' | 'island' | 'festival' | 'travel'; name: string; say: string }
  | { kind: 'chance' | 'tax' }
  | { kind: 'land'; name: string; group: number; intro: string; water?: 1 }
  | { kind: 'spot'; name: string; intro: string; old?: 1; stages: [string, string, string, string]; story: [StoryKind, string]; water?: 1 };

export interface City {
  id: string;
  region: string;
  /** 같은 이름의 도시가 또 있을 때 화면에 쓰는 이름 (경기 광주). 안내원 녹음의 글은 region 그대로다 */
  title?: string;
  /** 바다가 닿는 도시면 sea, 아니면 강·호수 칸 waterfront */
  coast?: 1;
  /** 땅값이 비싼 만큼 처음 돈과 월급, 명소 값도 커진다 (docs/regional-market.md) */
  inflation?: number;
  groups: [name: string, color: string][];
  tiles: CityTile[];
  /** 8번 찬스가 데려가는 명소 */
  chance8: number;
  titles: Record<string, string>;
  effect8: string;
  season: { tile: number; text: string }[][];
  ui: Pick<PackUi, 'mapNames' | 'splitAt' | 'shortNames'> & { corners: [string, string, string, string] };
  pitch: Pitch;
  spring: string;
  routes: [number, number, number, number];
  life: Record<string, [string, number, number]>;
}

const plain = { chance: '찬스', tax: '세금' } as const;

export function nationPack(city: unknown, market: Record<string, MarketRow>): RegionPack {
  const c = city as City, up = c.inflation ?? 1, water = c.coast ? 'sea' : 'waterfront';
  const tiles = c.tiles.map((t): PackTile => {
    if (t.kind === 'land') return { kind: 'land', name: t.name, group: t.group, price: market[t.name].price * MAN, intro: t.intro, [water]: !!t.water };
    if (t.kind === 'spot') return { kind: 'spot', name: t.name, intro: t.intro, historic: !!t.old, stageNames: t.stages, price: roundMan(SPOT_PRICE * up), [water]: !!t.water };
    if (!('name' in t)) return { kind: t.kind, name: plain[t.kind] };
    return { kind: t.kind, name: t.name };
  });
  return {
    market, id: c.id, name: `${c.title ?? c.region}편`, nickname: `${c.title ?? c.region}의 마블`, winGroups: 2,
    ...(up > 1 ? { inflation: up } : {}),
    groups: c.groups.map(([name, color]) => ({ name, color })),
    tiles,
    chanceMoveTo: { 8: c.chance8 },
    chance: dangjin.chance.map((k) => ({ ...k, title: c.titles[k.id] ?? k.title, effect: k.id === 8 ? c.effect8 : up > 1 ? inflate(k.effect, up) : k.effect })),
  };
}

export function nationUi(city: unknown): PackUi {
  const c = city as City, [start, island, festival, travel] = c.ui.corners;
  return {
    img: `img/${c.id}/`, region: c.title ?? c.region, kick: `${[...(c.title ?? c.region).replace(' ', '')].join(' ')} 편`,
    corners: [['출발', start], ['무인도', island], ['축제', festival], ['여행', travel]],
    islandLabel: `무인도(${island})`, festName: festival,
    mapNames: c.ui.mapNames, splitAt: c.ui.splitAt, shortNames: c.ui.shortNames, voice: `${c.id}-`,
  };
}

/** 관전 여행에서 읽어 주는 명소 이야기와 계절 명소 */
export function nationTour(city: unknown) {
  const c = city as City;
  return {
    STORIES: Object.fromEntries(c.tiles.flatMap((t, i) => t.kind === 'spot'
      ? [[i, [{ k: t.old ? 'old' as const : 'see' as const, t: t.intro }, { k: t.story[0], t: t.story[1] }]]] : [])),
    SEASON_SPOTS: c.season,
  };
}

/** 도착 안내와 봄 인사. 글을 고치면 그 줄만 다시 녹음한다 (docs/음성-음악.md) */
export function nationSay(city: unknown, key: string): string | undefined {
  const c = city as City, [, what, n] = key.match(/^[a-z]+-(arrive|season)-(\w+)$/) ?? [];
  if (what === 'season') return n === 'spring' ? c.spring : undefined;
  const t = what ? c.tiles[Number(n)] : undefined;
  if (!t) return undefined;
  if (!('name' in t)) return t.kind === 'chance' ? `${c.region} 여행 중에 찬스!` : '세금을 내는 날이에요.';
  if (t.kind === 'land') return `${t.name}에 도착했어요.`;
  if (t.kind === 'spot') return `${t.name}에 왔어요!`;
  return t.say;
}
