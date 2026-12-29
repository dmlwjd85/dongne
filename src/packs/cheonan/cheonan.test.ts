import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { act, createGame, levelName, topLevel } from '../../engine/engine';
import { botAction } from '../../engine/ai';
import { guideLine } from '../../voice/audio';
import { cheonan as pack } from '.';
import { STORIES } from './tour';
import map from '../../living/ca/map.json';
import models from './models.json';
import stages from './stages.json';

const game = (seed = 7) => createGame([0,1,2,3].map(i => ({id:'p'+i,name:'p'+i,bot:true})),
  {pack:pack.id,seed,turnLimit:[15,20,30][seed%3]});

describe('천안편', () => {
  it('5개 생활권, 명소 12곳, 36칸의 안내와 지도 영역을 연결한다', () => {
    expect(pack.tiles).toHaveLength(36);
    expect([0,9,18,27].map(i=>pack.tiles[i].kind)).toEqual(['start','island','festival','travel']);
    expect(pack.groups).toHaveLength(5);
    for (const g of pack.groups.keys()) expect(pack.tiles.filter(t=>t.group===g)).toHaveLength(3);
    expect(Object.keys(models)).toHaveLength(12);
    expect(Object.keys(models)).toEqual(pack.tiles.filter(t=>t.kind==='spot').map(t=>t.name));
    expect(pack.tiles[pack.chanceMoveTo[8]].name).toBe('천안삼거리');
    expect(pack.tiles.filter(t=>t.waterfront)).toHaveLength(5);
    for (const [i,t] of pack.tiles.entries()) {
      const line = guideLine('ca-arrive-'+(t.kind==='chance'?2:i));
      expect(line?.text,t.name).toBeTruthy();
      if (t.kind==='chance'||t.kind==='tax') continue;
      expect(map.regions[String(i) as keyof typeof map.regions].zone,t.name).toMatch(/^M[\d,LMZ]+Z$/);
      if (t.price) expect(line?.text).toContain(t.name);
      if (t.kind==='spot') {
        expect(STORIES[i][1].t.length).toBeGreaterThan(8);
        const model = models[t.name as keyof typeof models];
        expect(existsSync('public/img/ca/r/'+model+'.webp')).toBe(true);
      }
    }
    for (const id of [0,9,17,26]) expect(existsSync('public/img/ca/t/corner-'+id+'.webp')).toBe(true);
  });
  it('천안호두과자의 각 단계는 별도 그림과 이름을 쓰고 최고 단계는 다른 명소와 같다', () => {
    const s = game();
    expect(pack.tiles[35].name).toBe('천안호두과자');
    expect(topLevel(s,35)).toBe(3);
    const levels=[0,1,2,3] as const;
    expect(levels.map(l=>levelName(s,35,l))).toEqual(stages[pack.tiles[35].name as keyof typeof stages]);
    expect(pack.tiles[32].name).toBe('천안삼거리');
    expect(levels.map(l=>levelName(s,32,l))).toEqual(stages[pack.tiles[32].name as keyof typeof stages]);
    expect(levelName(s,22,3)).not.toBe(levelName(s,35,3));
    const frames = levels.map(l=>readFileSync('public/img/city/cheonan/walnut-'+l+'.webp','base64'));
    expect(new Set(frames).size).toBe(4);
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
