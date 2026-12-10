import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { SFX_NAMES, soundsFor } from './sfx';

describe('효과음', () => {
  it('모든 소리 파일이 있다', () => {
    for (const n of SFX_NAMES) expect(existsSync(resolve(__dirname, `../../public/sfx/${n}.mp3`)), n).toBe(true);
  });
  it('사건마다 알맞은 소리, 같은 소리는 한 번만', () => {
    expect(soundsFor([{ type: 'dice', seat: 0, dice: [1, 2], double: false }, { type: 'move', seat: 0, from: 0, to: 3 }])).toEqual(['dice', 'step']);
    expect(soundsFor([{ type: 'build', seat: 0, tile: 1, level: 4 }])).toEqual(['landmark']);
    expect(soundsFor([{ type: 'festival', seat: 0, tile: 1 }])).toEqual(['drum']);
    expect(soundsFor([{ type: 'pay', seat: 0, amount: 1, to: 'bank' }, { type: 'toll', seat: 0, owner: 1, tile: 1, amount: 1 }])).toEqual(['pay']);
  });
});
