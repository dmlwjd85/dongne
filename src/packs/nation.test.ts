import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { act, createGame, levelName, topLevel } from '../engine/engine';
import { botAction } from '../engine/ai';
import { nationTour } from './nation';
import { NATION } from './nationList';

/** 자료 하나로 만든 전국편 도시가 모두 지키는 것 */
describe('전국편 도시', () => {
  for (const [id, { pack, city }] of Object.entries(NATION)) {
    it(pack.name + ' 소개글 길이, 물가 칸, 이야기 두 편과 계절 명소', () => {
      const { STORIES, SEASON_SPOTS } = nationTour(city);
      for (const [i, t] of pack.tiles.entries()) {
        if (t.kind !== 'land' && t.kind !== 'spot') continue;
        expect(t.intro!.length, t.name).toBeGreaterThanOrEqual(20);
        expect(t.intro!.length, t.name).toBeLessThanOrEqual(86);
        if (t.kind === 'spot') {
          expect(STORIES[i], t.name).toHaveLength(2);
          expect(STORIES[i][1].t.length, t.name).toBeGreaterThan(8);
        }
      }
      expect(pack.tiles.filter((t) => t.sea || t.waterfront).length).toBeGreaterThanOrEqual(2);
      expect(SEASON_SPOTS).toHaveLength(4);
      for (const s of SEASON_SPOTS.flat()) expect(pack.tiles[s.tile].kind).toBe('spot');
      expect(topLevel(createGame([0, 1].map((n) => ({ id: 'p' + n, name: 'p' + n, bot: true })), { pack: id, seed: 1 }), 35)).toBe(3);
    });
    it(pack.name + ' 명소마다 인쇄면과 네 단계 그림이 모두 다르다', () => {
      const s = createGame([0, 1].map((n) => ({ id: 'p' + n, name: 'p' + n, bot: true })), { pack: id, seed: 1 });
      for (const [i, t] of pack.tiles.entries()) {
        if (t.kind !== 'spot') continue;
        const frames = [-1, 0, 1, 2, 3].map((l) => readFileSync(`public/img/city/${id}/${id}${i}-${l}.webp`, 'base64'));
        expect(new Set(frames).size, t.name).toBe(5);
        expect(new Set(([0, 1, 2, 3] as const).map((l) => levelName(s, i, l))).size, t.name).toBe(4);
        expect(existsSync(`public/img/${id}/r/${id}${i}.webp`), t.name).toBe(true);
      }
    });
    it(pack.name + ' 15·20·30턴 게임을 끝까지 마친다', () => {
      for (let seed = 1; seed <= 12; seed++) {
        let s = createGame([0, 1, 2, 3].map((n) => ({ id: 'p' + n, name: 'p' + n, bot: true })), { pack: id, seed, turnLimit: [15, 20, 30][seed % 3] });
        for (let k = 0; k < 8000 && !s.winner; k++) {
          const actor = s.pending!.actor, r = act(s, actor, botAction(s, actor));
          if (!r.ok) throw Error(r.error);
          s = r.state;
        }
        expect(s.winner).toBeTruthy();
      }
    });
  }
});
