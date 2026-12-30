import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { cutScore, readScore } from './music-stream';

const song = (name: string) => new Uint8Array(readFileSync(`public/bgm/${name}.mp3`));

describe.each(['home', 'main'])('배경음악 %s', (name) => {
  it('토막 크기가 일정해서 잘라 풀 수 있다', () => {
    const s = readScore(song(name))!;
    expect(s.size).toBe(480);
    expect(s.start + s.frames * s.size).toBe(s.bytes.length);
    expect(s.length / s.rate).toBeGreaterThan(130);
  });
  it('조각마다 첫 소리가 이어질 자리를 안다', () => {
    const s = readScore(song(name))!;
    for (const from of [0, 480000, 960000]) {
      const { bytes, skip } = cutScore(s, from, from + 480000);
      const head = new Uint8Array(bytes);
      expect([head[0], head[1]]).toEqual([0xff, 0xfb]);
      const first = (bytes.byteLength / s.size) * 1152;
      expect(skip).toBeGreaterThanOrEqual(0);
      expect(first - skip).toBeGreaterThanOrEqual(480000);
    }
    const last = cutScore(s, s.length - 1000, s.length);
    expect((last.bytes.byteLength / s.size) * 1152 - last.skip).toBeGreaterThanOrEqual(1000);
  });
});

it('짜임새를 모르는 파일은 통째로 풀게 한다', () => {
  expect(readScore(new Uint8Array(4000))).toBeNull();
  expect(readScore(new Uint8Array(readFileSync('public/sfx/coin.mp3')))).toBeNull();
});
