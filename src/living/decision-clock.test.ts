import { afterEach, describe, expect, it, vi } from 'vitest';
import { decisionClock } from './decision-clock';

afterEach(() => vi.useRealTimers());
describe('남은 선택 시간', () => {
  it('로컬은 잠시 멈춘 시간만 제외하고 다음 선택으로 넘어가면 이전 만료를 취소한다', () => {
    vi.useFakeTimers();
    const render = vi.fn(), expired = vi.fn(), clock = decisionClock(render);
    clock.start(Date.now()+30000, expired);
    expect(render).toHaveBeenLastCalledWith(30);
    vi.advanceTimersByTime(11000);
    clock.pause(true);
    vi.advanceTimersByTime(45000);
    expect(clock.left()).toBe(19000);
    expect(clock.expired()).toBe(false);
    clock.pause(false);
    expect(render).toHaveBeenLastCalledWith(19);
    vi.advanceTimersByTime(18999);
    expect(expired).not.toHaveBeenCalled();
    vi.advanceTimersByTime(1);
    expect(expired).toHaveBeenCalledOnce();
    clock.start(Date.now()+30000, expired);
    clock.stop();
    vi.advanceTimersByTime(30000);
    expect(expired).toHaveBeenCalledOnce();
    expect(render).toHaveBeenLastCalledWith(null);
  });
  it('방에서는 화면을 멈춰도 심판의 마감 시각을 지키고 로컬 행동을 보내지 않는다', () => {
    vi.useFakeTimers();
    const render = vi.fn(), clock = decisionClock(render);
    clock.start(Date.now()+8100);
    expect(render).toHaveBeenLastCalledWith(9);
    clock.pause(true);
    vi.advanceTimersByTime(8100);
    expect(clock.expired()).toBe(true);
    expect(render).toHaveBeenLastCalledWith(0);
  });
});
