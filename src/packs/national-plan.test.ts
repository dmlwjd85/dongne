import {readFileSync} from 'node:fs';
import {expect,it} from 'vitest';
import {PACKS} from '.';
import {MAN,SPOT_PRICE} from '../engine/rules';
import {roundMan} from '../engine/money';

// The planning sheets stay outside the game bundle. Keep one row per line,
// including quoted fields with a comma and escaped double quotes.
function records(sheet:string) {
  const lines = readFileSync('docs/전국-'+sheet+'-최종안.csv','utf8').trim().split(/\r?\n/);
  const fields = (line:string) => [...(line+',').matchAll(/(?:"((?:[^"]|"")*)"|([^",]*)),/g)]
    .map(([,quoted,plain])=>quoted===undefined ? plain : quoted.replaceAll('""','"'));
  const columns = fields(lines[0]);
  return lines.slice(1).map(line=>{
    const cells=fields(line);
    if(cells.length!==columns.length)throw Error('열 수 확인 '+line.slice(0,30));
    return Object.fromEntries(columns.map((key,i)=>[key,cells[i]]));
  });
}

it('전국 최종안 두 표와 제작한 판의 칸·가격이 일치한다',()=>{
  const cities=records('36칸'), tiles=records('칸별');
  const id='판 id';
  expect(new Set(cities.map(c=>c[id])).size).toBe(78);
  expect(cities).toHaveLength(78);
  expect(cities.some(c=>c[id]==='cheonan')).toBe(false);
  expect(tiles).toHaveLength(cities.length*36);
  for(const city of cities){
    const rows=tiles.filter(t=>t[id]===city[id]);
    expect(rows,city.시).toHaveLength(36);
    expect(rows.filter(t=>t.종류==='명소')).toHaveLength(12);
    expect(rows.filter(t=>t.종류==='땅')).toHaveLength(15);
    const pack=PACKS[city[id]];
    const lands=rows.filter(t=>t.종류==='땅').map(t=>Number(t['값(만 원)']));
    const inflation=Math.max(1,Math.round(lands.reduce((a,b)=>a+b,0)/lands.length/21*5)/5);
    if(city['작업 상태']!=='자료 검토 예정')expect(pack,city.시).toBeDefined();
    for(const [i,t] of rows.entries()){
      const label=city.시+' '+i+'번';
      const price=Number(t['값(만 원)']);
      expect([t.시도,t.시,t.칸],label).toEqual([city.시도,city.시,String(i)]);
      expect(city[i+'번'],label).toBe(t.이름+(t.종류==='땅'?' ('+price+')':''));
      if(t.종류==='명소')expect(price*MAN,label).toBe(roundMan(SPOT_PRICE*inflation));
      if(!pack)continue;
      const tile=pack.tiles[i];
      expect(tile.name,label).toBe(t.이름);
      expect(tile.price??0,label).toBe(price*MAN);
      if(tile.group!==undefined)expect(pack.groups[tile.group].name,label).toBe(t['생활권(색 묶음)']);
    }
  }
});
