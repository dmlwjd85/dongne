import { describe, expect, it } from 'vitest';
import { existsSync } from 'node:fs';
import { PACKS } from '../packs';

const models = import.meta.glob<Record<string,string>>('../packs/*/models.json', {eager:true, import:'default'});
function checkTile(key:string,frames=[-1,0,1,2,3]) {
  for(const frame of frames){
    const file='public/img/city/'+key+'-'+frame+'.webp';
    expect(existsSync(file),file).toBe(true);
  }
}
describe('지역별 입체 그림',()=>{
  it('공통 주거 건물과 세종대왕 4방향',()=>{
    checkTile('land');
    checkTile('land-north',[1,2,3]);
    expect(existsSync('public/img/city/foundation.webp')).toBe(true);
    for(const pose of ['front','front34','back','back34']){
      expect(existsSync('public/img/city/sejong-'+pose+'.webp')).toBe(true);
    }
  });
  for(const id of Object.keys(PACKS).filter(id=>id==='dangjin'||models['../packs/'+id+'/models.json'])){
    it(id+' 명소 이름과 단계별 그림',()=>{
      const map=models['../packs/'+id+'/models.json'];
      const names=PACKS[id].tiles.filter(t=>t.kind==='spot').map(t=>t.name);
      expect(Object.keys(map).sort()).toEqual(names.sort());
      expect(new Set(Object.values(map)).size).toBe(names.length);
      for(const key of Object.values(map))checkTile(id+'/'+key);
    });
  }
});
