import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { PACKS } from '../packs';
import { placeOf } from './places';
import { PACK_UI } from './packsel';
import { PITCH } from './pitch';

const models = import.meta.glob<Record<string,string>>('../packs/*/models.json', {eager:true, import:'default'});
type Area = { c: number[]; r: number; zone: string; district?: string };
const maps = import.meta.glob<{regions:Record<string,Area>}>('./*/map.json', {eager:true, import:'default'});

function asset(path: string) {
  expect(statSync('public/img/'+path).size,path).toBeGreaterThan(0);
}

function checkTile(key:string,frames=[-1,0,1,2,3]) {
  const seen = new Set<string>();
  for (const frame of frames) {
    const file = 'public/img/city/'+key+'-'+frame+'.webp';
    const data = readFileSync(file);
    // A transparent WebP has either an extended header (VP8X) or a lossless VP8L header.
    expect(data.toString('ascii',8,16),file).toMatch(/^WEBPVP8[XL]$/);
    const bits = data.readUInt32LE(21);
    const [w,h,alpha] = data.toString('ascii',12,16)==='VP8X'
      ? [data.readUIntLE(24,3)+1,data.readUIntLE(27,3)+1,!!(data[20]&16)]
      : [(bits&16383)+1,((bits>>>14)&16383)+1,!!(bits&(1<<28))];
    expect([w,h,alpha],file).toEqual([468,576,true]);
    const hash = createHash('sha256').update(data).digest('hex');
    expect(seen.has(hash),file+' 앞 단계와 동일한 그림').toBe(false);
    seen.add(hash);
  }
}

describe('지역별 입체 그림과 여행 지도',()=>{
  it('공통 주거 건물과 세종대왕 4방향',()=>{
    checkTile('land');
    checkTile('land-north',[1,2,3]);
    asset('city/foundation.webp');
    for(const file of ['chance','tax','busan/chance','busan/tax']) asset('city/'+file+'.webp');
    for(const pose of ['front','front34','back','back34']) asset('city/sejong-'+pose+'.webp');
  });

  it('전국 지도와 지역 선택 목록이 모든 판을 한 번씩 가리킨다',()=>{
    const ids = Object.keys(PACKS).sort();
    expect(Object.keys(PACK_UI).sort()).toEqual(ids);
    for(const id of ids) expect(placeOf(id),id+' places.ts 누락').toBeDefined();
    expect(new Set(Object.values(PACK_UI).map(ui=>ui.img)).size).toBe(ids.length);
  });

  for(const [id,pack] of Object.entries(PACKS)){
    const customMap = !['dangjin','chungnam'].includes(id);
    const icons = models['../packs/'+id+'/models.json'];
    const names = pack.tiles.filter(t=>t.kind==='spot').map(t=>t.name);

    it(id+' 대표 명소, 명소 순서와 단계별 그림',()=>{
      expect(icons,id+' models.json 누락').toBeDefined();
      expect(names).toContain(PITCH[id].picks[0][0]);
      // pt-board places the icons in file order, unlike the two original boards.
      if (customMap) expect(Object.keys(icons)).toEqual(names);
      else expect(Object.keys(icons).sort()).toEqual([...names].sort());
      expect(new Set(Object.values(icons)).size).toBe(names.length);
      for(const key of Object.values(icons)) checkTile(id+'/'+key);
    });

    it(id+' 전국 지도 핀, 모서리와 사계절 지도 조각',()=>{
      asset('destinations/'+id+'.webp');
      const ui=PACK_UI[id];
      expect(ui.corners).toHaveLength(4);
      expect(ui.mapNames).toHaveLength(4);
      const dir=ui.img.slice('img/'.length);
      for (const n of [0,9,17,26]) asset(dir+'t/corner-'+n+'.webp');
      for (const file of ['base.webp','base-s.webp']) asset(dir+file);
      for (const layer of ['base','gray','base-spring','base-summer','base-autumn','base-winter']) {
        for(let x=0;x<4;x++) for(let y=0;y<4;y++) asset(dir+'tiles/'+layer+'-'+x+y+'.webp');
      }
      if (!customMap) return;
      asset(dir+'source.txt');
      asset(dir+'home.webp');
      for(const key of Object.values(icons)) asset(dir+'r/'+key+'.webp');
      const map = maps['./'+dir+'map.json'];
      expect(map,id+' src/living/'+dir+'map.json 누락').toBeDefined();
      const {regions}=map;
      const tiles=pack.tiles.flatMap((t,i)=>t.kind==='chance'||t.kind==='tax'?[]:[i]);
      expect(Object.keys(regions).map(Number).sort((a,b)=>a-b)).toEqual(tiles);
      for (const i of tiles) {
        const r=regions[i], name=pack.tiles[i].name;
        expect(r.c,name).toHaveLength(2);
        expect(r.c.every(Number.isFinite),name).toBe(true);
        expect(r.r,name).toBeGreaterThan(0);
        expect(r.zone,name).toMatch(/^M.+Z$/);
        if(r.district) expect(r.district).toBe(name);
      }
    });
  }
});
