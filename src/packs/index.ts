import { chungnam } from './chungnam';
import { dangjin } from './dangjin';
import type { RegionPack } from './types';

/** chungnam(충남편)은 칸·소개글·찬스만 있다. 그림과 음성이 준비될 때까지 화면에서는 고를 수 없다. */
export const PACKS: Record<string, RegionPack> = { dangjin, chungnam };

export function getPack(id: string): RegionPack {
  const pack = PACKS[id];
  if (!pack) throw new Error(`지역팩이 없어요: ${id}`);
  return pack;
}
