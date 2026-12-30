import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { eul, iga, uro } from './josa';
import { PACKS } from '../packs';

describe('조사', () => {
  it('받침을 보고 고른다', () => {
    expect([eul('굴산사지'), eul('안목해변'), iga('경포대'), iga('소금강')]).toEqual(['굴산사지를', '안목해변을', '경포대가', '소금강이']);
    expect([uro('한옥'), uro('신도시'), uro('서울'), uro('두루미 내려온 날')]).toEqual(['한옥으로', '신도시로', '서울로', '두루미 내려온 날로']);
  });
  it('괄호와 숫자, 알파벳으로 끝나도 읽는 소리를 따른다', () => {
    expect([eul('무인도(경포호)'), eul('당진1'), eul('DMZ'), uro('KTX 7')]).toEqual(['무인도(경포호)를', '당진1을', 'DMZ를', 'KTX 7로']);
  });
  it('기록 글에 을(를) 같은 꼴이 남지 않는다', () => {
    for (const file of ['engine.ts', 'skills.ts']) {
      expect(readFileSync(new URL(file, import.meta.url), 'utf8')).not.toMatch(/을\(를\)|\(으\)로|이\(가\)|은\(는\)|과\(와\)/);
    }
  });
  it('모든 칸과 명소 단계 이름은 한글이나 숫자, 알파벳으로 끝난다', () => {
    for (const { tiles } of Object.values(PACKS)) for (const t of tiles) for (const name of [t.name, ...(t.stageNames ?? [])]) expect(name).toMatch(/[0-9A-Za-z가-힣)]$/);
  });
});
