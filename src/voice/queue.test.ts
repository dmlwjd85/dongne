import { describe, expect, it } from 'vitest';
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
