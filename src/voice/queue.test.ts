import { describe, expect, it, vi } from 'vitest';
import { AudioMix } from './audio';

/** 실제 소리 대신 "말하는 시간"만 흉내 내서 겹침·끊김을 본다 */
// 노드에서는 창이 없으니 첫 터치 대기만 흉내
(globalThis as unknown as { addEventListener: () => void }).addEventListener ??= () => {};
(globalThis as unknown as { removeEventListener: () => void }).removeEventListener ??= () => {};

function fakeMix() {
  const log: string[] = [];
  let talking = 0;
  const m = new AudioMix('/', []);
  m.voiceOn = true;
  (m as unknown as { playOne: (k: string) => Promise<void> }).playOne = async (k: string) => {
    talking += 1;
    if (talking > 1) log.push('겹침!');
    log.push(`시작 ${k}`);
    await new Promise((r) => setTimeout(r, 30));
    log.push(`끝 ${k}`);
    talking -= 1;
  };
  return { m, log };
}

describe('음성 차례 지키기', () => {
  it('말하는 중에 새 음성이 오면 끊지 않고 끝난 뒤에 이어서 말한다', async () => {
    const { m, log } = fakeMix();
    await Promise.all([m.say('a'), m.say('b')]);
    expect(log).toEqual(['시작 a', '끝 a', '시작 b', '끝 b']);
  });

  it('기다리는 줄은 하나만: 그 사이 또 오면 기다리던 것은 건너뛰고, 기다린 쪽도 멈춰 서지 않는다', async () => {
    const { m, log } = fakeMix();
    await Promise.all([m.say('a'), m.say('b'), m.say('c')]);
    expect(log).toEqual(['시작 a', '끝 a', '시작 c', '끝 c']);
  });
});

describe.each([
  ['대전','djn-arrive-35','성심당','djn-arrive-22'],
  ['천안 옛길','ca-arrive-32','천안삼거리','ca-arrive-35'],
  ['천안 먹거리','ca-arrive-35','천안호두과자','ca-season-spring'],
  ['천안 계절','ca-season-spring','성환','ca-arrive-32'],
])('%s 지역 안내', (_,key,word,next) => {
  it('한국어 기기 음성이 완료 신호를 누락해도 차례를 돌려주고 음소거하면 즉시 멈춘다', async () => {
    const synth = {
      getVoices: () => [{lang:'ko-KR', localService:true}],
      cancel: vi.fn(), speak: vi.fn(),
    };
    vi.stubGlobal('window', {speechSynthesis:synth});
    vi.stubGlobal('SpeechSynthesisUtterance', class { constructor(public text:string) {} });
    vi.useFakeTimers();
    try {
      const mix = new AudioMix('/', []);
      mix.voiceOn = true;
      const first = mix.say(key);
      expect(synth.speak.mock.calls[0][0].text).toContain(word);
      await vi.advanceTimersByTimeAsync(5500);
      await first;
      const second = mix.say(next);
      mix.stopVoice();
      await second;
      expect(synth.cancel).toHaveBeenCalledTimes(2);
    } finally {
      vi.useRealTimers();
      vi.unstubAllGlobals();
    }
  });
});
