// ?fps=1 표시판 전용. 손을 댄 때부터 화면이 바뀔 때까지, 소리가 들릴 때까지 걸린 시간을 잰다.
// 사람은 0.1초 안에 돌아오는 반응을 바로 일어난 일로 느낀다.
const KEEP = 30, EVENTS = ['pointerdown', 'pointerup', 'click'];

/** 최근 것만 남겨 두고 '직전'과 '최근 가운데 가장 긴 것'을 보여 준다 */
export function recent(name: string, keep = KEEP) {
  const list: number[] = [];
  return {
    add(ms: number) { list.push(Math.round(ms)); if (list.length > keep) list.shift(); },
    toString: () => list.length ? `${name} ${list.at(-1)} ms (최근 최장 ${Math.max(...list)})` : `${name} -`,
  };
}

export function watchTouch(): () => string {
  const screen = recent('터치→화면'), sound = recent('터치→소리');
  let pressed = 0, lastEvent = 0;
  try {
    // 브라우저가 재 주는 값: 손을 댄 때부터 그 일을 처리하고 다음 화면을 그릴 때까지
    new PerformanceObserver(entries => {
      for (const e of entries.getEntries()) {
        if (EVENTS.includes(e.name) && e.startTime !== lastEvent) { lastEvent = e.startTime; screen.add(e.duration); }
      }
    }).observe({ type: 'event', durationThreshold: 16 } as PerformanceObserverInit);
  } catch { /* 이 브라우저는 재 주지 않는다 */ }
  addEventListener('pointerdown', e => { pressed = e.timeStamp; }, { capture: true, passive: true });
  if (typeof AudioBufferSourceNode === 'undefined') return () => String(screen);
  const start = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function (this: AudioBufferSourceNode, ...args: Parameters<typeof start>) {
    // 배경 음악은 앞날의 시각을 적어 예약하므로 뺀다. 0.7초가 넘으면 그 터치에 답한 소리가 아니다
    const passed = performance.now() - pressed;
    if (!args[0] && pressed && passed < 700) {
      const { baseLatency = 0, outputLatency = 0 } = this.context as AudioContext;
      sound.add(passed + 1000 * (baseLatency + outputLatency));
      pressed = 0;
    }
    return start.apply(this, args);
  };
  return () => `${screen} · ${sound}`;
}
