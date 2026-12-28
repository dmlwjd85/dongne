/** One clock per pending decision, including folded panels, price checks and skill previews.
 * In a room only the host referee may resolve a timeout. Only a local game can pause it. */
export function decisionClock(render: (seconds: number | null) => void) {
  let deadline = 0;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let remaining: number | null = null;
  let expire: (() => void) | undefined;

  function stop() {
    clearTimeout(timer);
    deadline = 0;
    remaining = null;
    expire = undefined;
    render(null);
  }
  function tick() {
    clearTimeout(timer);
    const ms = deadline - Date.now();
    if (ms <= 0) {
      render(0);
      const done = expire;
      expire = undefined;
      done?.();
      return;
    }
    const seconds = Math.ceil(ms / 1000);
    render(seconds);
    timer = setTimeout(tick, ms - (seconds - 1) * 1000);
  }
  return {
    start(until: number, onTimeout?: () => void) {
      stop();
      if (!until) return;
      deadline = until;
      expire = onTimeout;
      tick();
    },
    left: () => remaining ?? (expire ? Math.max(0, deadline - Date.now()) : null),
    expired: () => !!deadline && remaining === null && Date.now() >= deadline,
    pause(on: boolean) {
      if (!expire) return;
      if (on && remaining === null) {
        remaining = Math.max(0, deadline - Date.now());
        clearTimeout(timer);
      } else if (!on && remaining !== null) {
        deadline = Date.now() + remaining;
        remaining = null;
        tick();
      }
    },
    stop,
  };
}
