import { PACKS } from '../packs';
import { PACK_UI } from '../living/packsel';
import { seosan } from '../packs/seosan';
import { suncheon } from '../packs/suncheon';
import { pyeongtaek } from '../packs/pyeongtaek';
import { existsSync, statSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import L from './lines.json';
import { arriveLine, chungnamArrival, buyLine, gradeOf, guideLine } from './audio';
import { dangjin } from '../packs/dangjin';
import { chungnam } from '../packs/chungnam';
import { CHARACTERS } from '../characters';

const syllables = (t: string) => t.replace(/[^가-힣0-9A-Za-z]/g, '').length;

describe('더빙 대본', () => {
  // 서산의 '동문1동'처럼 녹음 대본에서 띄어쓰기와 번호를 발음대로 쓸 수 있다.
  const spoken = (text:string) => text.replace(/\s/g,'').replace(/([1-9])동/g,(_,n)=>'영일이삼사오육칠팔구'[Number(n)]+'동');
  for (const [id,pack] of Object.entries(PACKS)) {
    if (id==='dangjin'||id==='chungnam') continue; // 두 원판의 녹음 번호는 아래에서 별도 검증한다.
    it(id+' 봄 인사와 모든 도착 대본이 그 지역의 칸에 맞는다',()=>{
      const prefix=PACK_UI[id].voice;
      expect(prefix).toBeTruthy();
      expect(guideLine(prefix+'season-spring')?.text.trim()).toBeTruthy();
      for (const [i,t] of pack.tiles.entries()) {
        const key=prefix+'arrive-'+(t.kind==='chance'?2:i);
        const text=guideLine(key)?.text.trim();
        expect(text,key).toBeTruthy();
        if (t.kind==='land'||t.kind==='spot') expect(spoken(text!),key).toContain(spoken(t.name));
      }
    });
  }
  it('36칸 모두 도착 안내가 있고 5초 안에 읽힐 길이다', () => {
    dangjin.tiles.forEach((_, i) => {
      const l = arriveLine(i);
      expect(l, `arrive-${i}`).not.toBeNull();
      expect(syllables(l!.text)).toBeLessThanOrEqual(24);
    });
  });
  it('서산편의 봄 시작과 36칸 안내 음성을 모두 재생할 수 있다',()=>{
    const keys=seosan.tiles.map((t,i)=>'ss-arrive-'+(t.kind==='chance'?2:i));
    keys.push('ss-season-spring');
    for(const key of keys){
      expect(guideLine(key)?.text,key).toBeTruthy();
      expect(statSync('public/voice/'+key+'.mp3').size,key).toBeGreaterThan(8000);
    }
  });
  it('순천편 36칸과 무인도 상황별 안내가 배포 파일에 있다',()=>{
    const keys=suncheon.tiles.map((t,i)=>'sc-arrive-'+(t.kind==='chance'?2:i));
    for(const cue of ['double','triple','fare','ticket','free','wait'])keys.push('island-'+cue);
    keys.push('sc-season-spring');
    for(const key of keys){
      expect(guideLine(key),key).not.toBeNull();
      expect(statSync('public/voice/'+key+'.mp3').size,key).toBeGreaterThan(8000);
    }
  });
  it('평택편 36칸 안내와 더블, 건축 소리가 실제 배포 파일에 있다',()=>{
    for (const [i,t] of pyeongtaek.tiles.entries()){
      const l=guideLine('pt-arrive-'+(t.kind==='chance'?2:i));
      expect(l,t.name).not.toBeNull();
      if(t.kind==='land'||t.kind==='spot')expect(l!.text).toContain(t.name);
      expect(existsSync('public/voice/'+l!.key+'.mp3')).toBe(true);
    }
    for(const cue of ['sfx/hammer','sfx/double','voice/double','voice/salary-double','voice/cn-seohae','voice/dj-steel','voice/summer-rain','voice/pt-season-spring']){
      expect(existsSync('public/'+cue+'.mp3'),cue).toBe(true);
    }
  });
  it('충남편도 36칸 모두 도착 안내가 있고, 땅·명소는 칸 이름이 들어간다', () => {
    chungnam.tiles.forEach((t, i) => {
      const l = chungnamArrival(i);
      expect(l, `cn-arrive-${i}`).not.toBeNull();
      expect(syllables(l!.text)).toBeLessThanOrEqual(24);
      if (t.kind === 'land' || t.kind === 'spot') expect(l!.text).toContain(t.name);
    });
  });
  it('안내 멘트에 그 칸 이름이 들어간다 (땅·명소)', () => {
    dangjin.tiles.forEach((t, i) => {
      if (t.kind !== 'land' && t.kind !== 'spot') return;
      expect(arriveLine(i)!.text).toContain(t.name);
    });
  });
  it('모든 캐릭터에 등급별 구매 대사 6개가 있다', () => {
    for (const c of CHARACTERS) {
      for (const g of ['land', 'spot', 'hanok', 'apt', 'newtown', 'trade'] as const) {
        const l = buyLine(c.id, g);
        expect(l, `${c.id}-${g}`).not.toBeNull();
        expect(syllables(l!.text)).toBeLessThanOrEqual(24);
      }
    }
    // 대사는 캐릭터보다 먼저 준비될 수 있다(새 캐릭터 목소리를 미리 녹음). 대사가 있는 캐릭터는 모두 6등급이 다 있어야 한다.
    for (const id of Object.keys(L.chars)) expect(Object.keys(L.chars[id as keyof typeof L.chars]).sort(), id).toEqual(['apt', 'hanok', 'land', 'newtown', 'spot', 'trade']);
  });
  it('막판 대축제·승리 경고 멘트가 있다', () => {
    for (const k of ['finale', 'threat-spots', 'threat-mono', 'threat-top', 'season-spring', 'season-summer', 'season-autumn', 'season-winter']) {
      const l = guideLine(k);
      expect(l, k).not.toBeNull();
      expect(syllables(l!.text)).toBeLessThanOrEqual(24);
    }
  });
  it('구매 연출을 대사 등급으로 바꾼다', () => {
    expect(gradeOf('buy', 'land', 0)).toBe('land');
    expect(gradeOf('buy', 'land', 1)).toBe('hanok');
    expect(gradeOf('build', 'land', 3)).toBe('newtown');
    expect(gradeOf('buy', 'spot', 0)).toBe('spot');
    expect(gradeOf('trade', 'land', 2)).toBe('trade');
  });
});
