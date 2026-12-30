import { describe, expect, it } from 'vitest';
import { cameraMs, DICE_MS, livePace, purchaseRest, ROLL_RATE, stepMs } from './turn-pace';
import { walkPlan, type Point } from './pawn-walk';
import { purchaseMs } from '../ui/fx';

describe('직접 플레이의 연출 시간', () => {
  it('튜토리얼, 시티투어와 멀티 따라잡기 속도를 덮어쓰지 않는다', () => {
    expect(livePace('direct', 1)).toBe(true);
    for (const mode of ['auto', 'tutorial']) expect(livePace(mode, 1)).toBe(false);
    expect(livePace('direct', 4)).toBe(false);
  });
  it('주사위 소리의 마지막 충격과 화면 착지가 한 프레임 정도 안에 맞는다', () => {
    expect(DICE_MS).toBeCloseTo(1000 / 0.6);
    expect(stepMs(6,false)).toBeCloseTo(204 / 0.6);
    expect(stepMs(20,true)).toBeCloseTo(97.5 / 0.6);
    expect(cameraMs('lot',false)).toBeCloseTo(420 / 0.6);
    for (const start of [0, 8]) { // 첫 장면에서 바로 낸다 (sound-cues.ts)
      const end = start + 1350 / ROLL_RATE;
      expect(end).toBeGreaterThanOrEqual(DICE_MS);
      expect(end - DICE_MS).toBeLessThan(25);
    }
  });
  it('긴 이동도 중간 칸을 건너뛰지 않고 일정한 시간 안에 끝난다', () => {
    for (let n = 1; n <= 35; n++) {
      const jump = n > 12;
      const points: Point[] = Array.from({length:n+1}, (_,i)=>[i*100,0]);
      const plan = walkPlan(points, stepMs(n,jump), Array(n).fill(20))!;
      expect(plan.steps).toHaveLength(n);
      expect(plan.steps.at(-1)?.to).toEqual(points[n]);
      expect(plan.duration).toBeLessThan(2300 / .6);
      expect(plan.steps.every(s=>s.end - s.start >= (jump ? 60 : 160))).toBe(true);
    }
  });
  it('일반판의 카메라 전환은 0.84초 안에 마치고 태블릿의 이동 여유를 둔다', () => {
    for (const stage of ['region','lot','out'] as const) {
      expect(cameraMs(stage,true)).toBeGreaterThan(cameraMs(stage,false));
      expect(cameraMs(stage,true)).toBeLessThan(500 / .6);
    }
  });
  it('먼지와 망치질에 쓴 시간을 다시 기다리지 않고 완성 장면과 월급 안내를 보여 준다', () => {
    expect(purchaseRest(purchaseMs(1),1636 / .6,false)).toBe(550);
    expect(purchaseRest(purchaseMs(0),560,false)).toBeGreaterThan(800);
    expect(purchaseRest(purchaseMs(1),1636,true)+1636).toBeGreaterThanOrEqual(2200 / .6 - 1);
    expect(purchaseRest(purchaseMs(3),1636,false)).toBeGreaterThan(900);
    expect(purchaseRest(purchaseMs(2),5000,false)).toBe(550);
  });
});
