import type { PackTile } from './types';

/**
 * 명소마다 자라는 네 단계의 이름을 칸에 붙인다. 이름은 그림을 빚은 장면 파일에서
 * scripts/diorama/stages.py가 뽑아 도시마다 stages.json에 적어 두므로 그림과 늘 맞는다.
 */
export const staged = (tiles: PackTile[], names: Record<string, string[]>): PackTile[] =>
  tiles.map((t) => (t.kind === 'spot' && names[t.name] ? { ...t, stageNames: names[t.name] as PackTile['stageNames'] } : t));
