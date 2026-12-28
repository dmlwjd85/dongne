import { busan } from './busan';
import { gyeongju } from './gyeongju';
import { samcheok } from './samcheok';
import { gyeryong } from './gyeryong';
import { nonsan } from './nonsan';
import { asan } from './asan';
import { boryeong } from './boryeong';
import { gongju } from './gongju';
import { cheonan } from './cheonan';
import { seoul } from './seoul';
import { daejeon } from './daejeon';
import { seosan } from './seosan';
import { suncheon } from './suncheon';
import { pyeongtaek } from './pyeongtaek';
import { chungnam } from './chungnam';
import { dangjin } from './dangjin';
import { NATION } from './nationList';
import type { RegionPack } from './types';

/** 화면에서 고를 수 있는 판과 그 판의 화면 문구는 src/living/packsel.ts 의 PACK_UI 에 적는다. */
export const PACKS: Record<string, RegionPack> = { dangjin, chungnam, pyeongtaek, suncheon, seosan, daejeon, seoul, cheonan, gyeongju, busan, samcheok, gongju, boryeong, asan, nonsan, gyeryong,
  ...Object.fromEntries(Object.entries(NATION).map(([id, { pack }]) => [id, pack])) };

export function getPack(id: string): RegionPack {
  const pack = PACKS[id];
  if (!pack) throw new Error(`지역팩이 없어요: ${id}`);
  return pack;
}
