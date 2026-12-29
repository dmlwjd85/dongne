import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { act, createGame, levelName, topLevel } from '../../engine/engine';
import { botAction } from '../../engine/ai';
import { guideLine } from '../../voice/audio';
import { busan as pack } from '.';
import { STORIES } from './tour';
import map from '../../living/bs/map.json';
import models from './models.json';
// @ts-expect-error 화면 쪽 순수 함수(자바스크립트)
import { citySkin as skinOf } from '../../living/city-skin.js';
import stages from './stages.json';

const citySkin = skinOf as (id: string) => { room: string; land?: (tile: { group?: number }) => string } | undefined;

const game = (seed = 7) => createGame([0,1,2,3].map(i => ({id:'p'+i,name:'p'+i,bot:true})),
  {pack:pack.id,seed,turnLimit:[15,20,30][seed%3]});

describe('부산편', () => {
  it('5개 생활권, 명소 12곳, 36칸의 안내와 지도 영역을 연결한다', () => {
    expect(pack.tiles).toHaveLength(36);
    expect([0,9,18,27].map(i=>pack.tiles[i].kind)).toEqual(['start','island','festival','travel']);
    expect(pack.groups).toHaveLength(5);
    for (const g of pack.groups.keys()) expect(pack.tiles.filter(t=>t.group===g)).toHaveLength(3);
    expect(Object.keys(models)).toHaveLength(12);
    expect(Object.keys(models)).toEqual(pack.tiles.filter(t=>t.kind==='spot').map(t=>t.name));
    expect(pack.tiles[pack.chanceMoveTo[8]].name).toBe('자갈치시장');
    expect(pack.tiles.filter(t=>t.sea)).toHaveLength(6);
    for (const [i,t] of pack.tiles.entries()) {
      const line = guideLine('bs-arrive-'+(t.kind==='chance'?2:i));
      expect(line?.text,t.name).toBeTruthy();
      if (t.kind==='chance'||t.kind==='tax') continue;
      expect(map.regions[String(i) as keyof typeof map.regions].zone,t.name).toMatch(/^M[\d,LMZ]+Z$/);
      if (t.price) expect(line?.text).toContain(t.name);
      if (t.kind==='spot') {
        expect(STORIES[i][1].t.length).toBeGreaterThan(8);
        const model = models[t.name as keyof typeof models];
        expect(existsSync('public/img/bs/r/'+model+'.webp')).toBe(true);
      }
    }
    for (const id of [0,9,17,26]) expect(existsSync('public/img/bs/t/corner-'+id+'.webp')).toBe(true);
  });
  it('12개 명소의 네 단계 이름과 미소유부터 최고 단계까지의 그림이 다르다', () => {
    const s = game();
    const levels=[0,1,2,3] as const;
    expect(pack.tiles[35].name).toBe('해운대해수욕장');
    expect(topLevel(s,35)).toBe(3);
    expect(levels.map(l=>levelName(s,35,l))).toEqual(stages[pack.tiles[35].name as keyof typeof stages]);
    // 금정산성은 동래읍성의 성벽, 범어사의 산과 겹쳐 2026-12-24 재검수에서 뺐다. 금정구 소개글에 남긴다.
    expect(pack.tiles[28].name).toBe('해동용궁사');
    expect(pack.tiles[21].intro).toContain('금정산성');
    for(const [i, tile] of pack.tiles.entries()) {
      if(tile.kind!=='spot') continue;
      const id = models[tile.name as keyof typeof models];
      const frames = [-1,...levels].map(l=>readFileSync(`public/img/city/busan/${id}-${l}.webp`,'base64'));
      expect(new Set(frames).size,tile.name).toBe(5);
      expect(new Set(levels.map(l=>levelName(s,i,l))).size,tile.name).toBe(4);
    }
  });
  it('바다 위 테마: 생활권마다 다른 동네 그림과 바다 배경이 모두 있다', () => {
    const skin = citySkin('busan')!;
    const lands = pack.tiles.flatMap((t,i)=>t.kind==='land'?[i]:[]);
    for (const i of lands) {
      const key = skin.land!(pack.tiles[i]);
      expect(key).toBe('busan/home'+pack.tiles[i].group);
      for (const l of [-1,0,1,2,3]) expect(existsSync(`public/img/city/${key}-${l}.webp`),key+' '+l).toBe(true);
    }
    for (const r of [0,1]) for (const c of [0,1,2,3]) expect(existsSync('public/'+skin.room+`-${r}${c}.webp`)).toBe(true);
    expect(existsSync('public/img/bs/t/corner-9-pit.webp')).toBe(true);
    // 테마를 적지 않은 고장은 원래 모습 그대로다
    for (const id of ['dangjin','chungnam','pyeongtaek','suncheon','seosan','daejeon','seoul','cheonan','gyeongju']) expect(citySkin(id)).toBeUndefined();
  });
  it('15·20·30턴 게임을 각각 10판씩 끝낸다', () => {
    for (let seed=1;seed<=30;seed++) {
      let s=game(seed);
      for (let k=0;k<8000&&!s.winner;k++) {
        const actor=s.pending!.actor;
        const r=act(s,actor,botAction(s,actor));
        if (!r.ok) throw Error(r.error);
        s=r.state;
      }
      expect(s.winner).toBeTruthy();
    }
  });
});
