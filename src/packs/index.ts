import { dangjin } from './dangjin';
import type { RegionPack } from './types';

export const PACKS: Record<string, RegionPack> = { dangjin };

export function getPack(id: string): RegionPack {
  const pack = PACKS[id];
  if (!pack) throw new Error(`지역팩이 없어요: ${id}`);
  return pack;
}
