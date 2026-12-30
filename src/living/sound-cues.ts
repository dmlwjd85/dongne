import type { AudioMix } from '../voice/audio';

interface Frame {
  run?: Animation;
  at?: number;
  current?: () => boolean;
  // A canvas frame already drawn inside the current animation callback.
  painted?: boolean;
}

// 소리는 내라고 한 뒤 audio.lag만큼 지나서 들리고(기기에 따라 0.03~0.15초), 화면은 그린 뒤 한두 장면 지나서 보인다.
// 그래서 첫 장면을 그리는 순간에 바로 소리를 내고, 정해진 때(at)가 있는 소리는 lag만큼 먼저 낸다.
// 장면을 하나 더 기다렸다 내면 약한 기기에서 그만큼 늦게 들린다. Never await this in the
// movement loop: a delayed device must not slow the pawn or hold the turn.
export function sceneCues(audio: AudioMix, generation: () => number, paused: () => boolean) {
  function after(node: Element, fire: (valid: () => boolean) => void | Promise<void>,
                 {run, at=0, current, painted=false}: Frame = {}) {
    const game = generation(), epoch = audio.revision;
    const valid = () => game === generation() && epoch === audio.revision && !paused() &&
      !document.hidden && node?.isConnected && (!current || current());
    if (!valid()) return Promise.resolve();
    return new Promise<void>(resolve => {
      let id = 0;
      const cancel = () => { cancelAnimationFrame(id); clearTimeout(timer); resolve(); };
      // Only a failsafe for suspended WebViews. A timeout must never *play* audio.
      const timer = setTimeout(cancel, at + 700);
      function play() {
        clearTimeout(timer);
        if (!valid()) return resolve();
        try { resolve(fire(valid)); }
        catch (error) { console.warn('소리를 건너뜁니다',error); resolve(); }
      }
      function check() {
        if (!valid() || run?.playState === 'idle') return cancel();
        const ready = !run || (run.currentTime !== null && Number(run.currentTime) >= at - audio.lag);
        if (ready) play();
        else id = requestAnimationFrame(check);
      }
      if (painted) play(); // 캔버스는 이미 이번 장면에 그렸다
      else id = requestAnimationFrame(check);
    });
  }
  return {
    after,
    /** 소리를 몇 ms 먼저 내야 화면과 함께 들리는가 */
    get lag() { return audio.lag; },
    fx(node: Element, name: string, rate=1, volume=1, frame?: Frame) {
      if (audio.voiceOn) void after(node, valid => audio.fx(name,rate,volume,valid),frame);
    },
    say(node: Element, key: string, frame?: Frame) {
      if (!audio.voiceOn) return Promise.resolve();
      audio.preload(key);
      return after(node, valid => audio.say(key,valid),frame);
    },
  };
}
