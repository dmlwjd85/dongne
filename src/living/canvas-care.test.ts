import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { drop, lossCount, watchLoss } from './canvas-care';

// 태블릿의 그래픽 장치가 끊겼다 돌아오면 캔버스가 비어 있다. 모두 돌아온 뒤 한 번만 다시 그려야 한다
const canvas = () => new EventTarget() as unknown as HTMLCanvasElement;
const send = (c: HTMLCanvasElement, name: string) => c.dispatchEvent(new Event(name));

describe('그래픽 장치가 끊겼을 때', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });

  it('여러 캔버스가 따로 돌아와도 마지막 뒤에 한 번만 다시 그린다', () => {
    const heal = vi.fn();
    const watch = watchLoss(heal);
    const all = [canvas(), canvas(), canvas()].map(watch);
    const before = lossCount();
    all.forEach(c => send(c, 'contextlost'));
    expect(lossCount()).toBe(before + 1);
    send(all[0], 'contextrestored');
    vi.advanceTimersByTime(60);
    send(all[1], 'contextrestored');
    vi.advanceTimersByTime(60);
    send(all[2], 'contextrestored');
    expect(heal).not.toHaveBeenCalled();
    vi.advanceTimersByTime(200);
    expect(heal).toHaveBeenCalledTimes(1);
  });

  it('아직 그릴 수 없으면 조금 뒤에 다시 해 보고, 끝없이 되풀이하지는 않는다', () => {
    let ready = false;
    const heal = vi.fn(() => ready);
    const c = watchLoss(heal, { tries: 3 })(canvas());
    send(c, 'contextlost');
    send(c, 'contextrestored');
    vi.advanceTimersByTime(100);
    expect(heal).toHaveBeenCalledTimes(1);
    ready = true;
    vi.advanceTimersByTime(500);
    expect(heal).toHaveBeenCalledTimes(2);
    ready = false;
    send(c, 'contextlost');
    send(c, 'contextrestored');
    vi.advanceTimersByTime(60_000);
    expect(heal).toHaveBeenCalledTimes(2 + 4);
  });

  it('두 번째로 끊겨도 다시 세고 다시 그린다', () => {
    const heal = vi.fn();
    const c = watchLoss(heal)(canvas());
    const before = lossCount();
    for (let i = 0; i < 2; i++) {
      send(c, 'contextlost');
      send(c, 'contextrestored');
      vi.advanceTimersByTime(300);
    }
    expect(lossCount()).toBe(before + 2);
    expect(heal).toHaveBeenCalledTimes(2);
  });

  it('다 쓴 캔버스는 떼어 내고 크기를 0으로 만들어 메모리를 돌려준다', () => {
    const c = { width: 2048, height: 2048, remove: vi.fn() };
    drop(c as unknown as HTMLCanvasElement);
    expect(c.remove).toHaveBeenCalled();
    expect([c.width, c.height]).toEqual([0, 0]);
    expect(() => drop(undefined)).not.toThrow();
  });
});
