import { PLAY_RATE } from '../engine/rules';

/** Only direct play. Tour narration, practice and room catch-up keep their clocks. */
export const playMs = (ms: number) => ms / PLAY_RATE;

export function livePace(mode: string, speed: number) {
  return mode === 'direct' && speed === 1;
}

/** Average time per square. The walk planner still assigns time by screen distance. */
export function stepMs(count: number, jump: boolean) {
  if (jump) return playMs(Math.max(64, Math.min(148, 1950 / Math.max(1, count))));
  return playMs(Math.max(170, 246 - count * 7));
}

/** Give a slower compositor a few more frames to move the full board. */
export function cameraMs(stage: 'region' | 'lot' | 'out', tablet: boolean) {
  return playMs(({region: 320, lot: 420, out: 315})[stage] + (tablet ? 65 : 0));
}

/** The card and construction run together. Only dwell for the unread part, but
 * keep the newly revealed building visible before the camera pulls back. */
export function purchaseRest(total: number, shown: number, salary: boolean) {
  const budget = Math.max(salary ? 2200 : 0, total * .64);
  return Math.round(Math.max(playMs(330), playMs(budget) - shown));
}

export const DICE_MS = playMs(1000);
/** 구르는 소리는 주사위가 나타나는 첫 장면과 함께 시작해, 마지막 충격이 멈추는 때와 겹친다 */
export const ROLL_RATE = 1350 / (DICE_MS + 5);
