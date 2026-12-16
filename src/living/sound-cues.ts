import type { AudioMix } from '../voice/audio';

interface Frame {
  run?: Animation;
  at?: number;
  current?: () => boolean;
  // A canvas frame already drawn inside the current animation callback.
  painted?: boolean;
}

// A DOM mutation and its first animation callback both precede paint. Let one
// frame with the cue pass before starting Web Audio. Never await this in the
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
        const ready = !run || (run.currentTime !== null && Number(run.currentTime) >= at);
        id = requestAnimationFrame(ready ? play : check);
      }
      id = requestAnimationFrame(painted ? play : check);
    });
  }
  return {
    after,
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
