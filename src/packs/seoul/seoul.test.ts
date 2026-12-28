import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { act, baseToll, buyCost, createGame, marchCost, sejongCost, sellValue, taxDue, groupTollRate, levelName, salaryOptions, toll, topLevel } from '../../engine/engine';
import { botAction } from '../../engine/ai';
import { guideLine } from '../../voice/audio';
import { seoul as pack } from '.';
import { STORIES } from './tour';
import map from '../../living/sl/map.json';
import models from './models.json';
import market from './market.json';
import { cardInfo } from '../../ui/fx';
import { landQuotes } from '../../ui/land-offer';

const game = (seed = 7) => createGame([0,1,2,3].map(i => ({id:'p'+i,name:'p'+i,bot:true})),
  {pack:pack.id,seed,turnLimit:[15,20,30][seed%3]});

describe('서울편', () => {
  it('5개 생활권, 명소 12곳, 36칸의 안내와 지도 영역을 연결한다', () => {
    expect(pack.tiles).toHaveLength(36);
    expect([0,9,18,27].map(i=>pack.tiles[i].kind)).toEqual(['start','island','festival','travel']);
    expect(pack.groups).toHaveLength(5);
    for (const g of pack.groups.keys()) expect(pack.tiles.filter(t=>t.group===g)).toHaveLength(3);
    expect(Object.keys(models)).toHaveLength(12);
    expect(Object.keys(models)).toEqual(pack.tiles.filter(t=>t.kind==='spot').map(t=>t.name));
    expect(pack.tiles[pack.chanceMoveTo[8]].name).toBe('반포대교');
    expect(pack.tiles.filter(t=>t.waterfront)).toHaveLength(5);
    for (const [i,t] of pack.tiles.entries()) {
      const line = guideLine('sl-arrive-'+(t.kind==='chance'?2:i));
      expect(line?.text,t.name).toBeTruthy();
      if (t.kind==='chance'||t.kind==='tax') continue;
      expect(map.regions[String(i) as keyof typeof map.regions].zone,t.name).toMatch(/^M[\d,LMZ]+Z$/);
      if (t.price) expect(line?.text).toContain(t.name);
      if (t.kind==='spot') {
        expect(STORIES[i][1].t.length).toBeGreaterThan(8);
        const model = models[t.name as keyof typeof models];
        expect(existsSync('public/img/sl/r/'+model+'.webp')).toBe(true);
      }
    }
    for (const id of [0,9,17,26]) expect(existsSync('public/img/sl/t/corner-'+id+'.webp')).toBe(true);
  });
  it('실거래가 순서와 게임 가격, 중앙 지도와 테두리의 지명이 일치한다', () => {
    const lots = pack.tiles.filter(t => t.kind === 'land');
    const ranked = Object.entries(market).sort(([,a],[,b]) => a.median - b.median);
    expect(lots.map(t => t.name)).toEqual(ranked.map(([name]) => name));
    expect(lots.reduce((sum,t) => sum + (t.basePrice ?? t.price!), 0)).toBe(3330000);
    expect(ranked.reduce((sum,[,r]) => sum + r.sales, 0)).toBe(41263);
    const total = ranked.reduce((sum,[,r]) => sum + r.median, 0);
    for (const [name, {tile,median,price}] of ranked) {
      const t = pack.tiles[tile];
      expect(t.name).toBe(name);
      expect(t.basePrice ?? t.price).toBe(price*10000);
      expect(map.regions[String(tile) as keyof typeof map.regions]).toMatchObject({district:name});
      expect(Math.abs(price - median * 333 / total)).toBeLessThan(1);
    }
  });

  it.each([[29,250],[31,280],[34,320]])('%i번 땅은 저축해야 매입하고 세금 칸에서 정가의 10%를 낸다', (tile,man) => {
    const price = man * 10000;
    const s = game();
    expect(s.players.every(p => p.cash < price)).toBe(true);
    expect(buyCost(s, tile)).toBe(price);
    const arrive = (cash: number) => {
      Object.assign(s.players[0], {bot:false,cash,pos:tile-3});
      s.forced = [[1,2]];
      const r = act(s,0,{type:'roll'});
      if (!r.ok) throw Error(r.error);
      expect(r.state.pending).toMatchObject({kind:'buy',tile,actor:0});
      return r.state;
    };
    const short = arrive(price - 10000);
    for (const option of ['land','house'] as const)
      expect(act(short,0,{type:'buy',option}).ok).toBe(false);
    const skip = act(short,0,{type:'buy',option:'skip'});
    if (!skip.ok) throw Error(skip.error);
    expect(skip.state.owners[tile]).toBeNull();
    expect(skip.state.players[0].cash).toBe(price - 10000);
    expect(skip.state.pending?.actor).toBe(1);
    const paid = act(arrive(price),0,{type:'buy',option:'land'});
    if (!paid.ok) throw Error(paid.error);
    expect(paid.state.players[0].cash).toBe(0);
    expect(taxDue(paid.state,0)).toBe(price/10);
    const tax = game();
    tax.owners[tile] = paid.state.owners[tile];
    tax.players[0].pos = 27;
    tax.forced = [[1,2]];
    const charged = act(tax,0,{type:'roll'});
    if (!charged.ok) throw Error(charged.error);
    expect(charged.state.taxPool).toBe(price/10);
    expect(charged.state.players[0].cash).toBe(tax.players[0].cash-price/10);
  });

  it('매입 할증은 할인하지 않으며 서울 땅과 건물 평가액을 합산한 뒤 한 번만 세금을 반올림한다', () => {
    const s = game();
    s.players[0].foreseen = 34;
    expect([sejongCost(s,34), buyCost(s,34), marchCost(s,34)]).toEqual([3110000,2980000,2940000]);
    s.owners[34] = {owner:0,level:0};
    expect(sellValue(s,34)).toBe(1600000);
    s.owners[34].level = 1;
    expect(taxDue(s,0)).toBe(340000);
    s.owners[1] = {owner:0,level:0};
    s.owners[35] = {owner:0,level:0};
    expect(taxDue(s,0)).toBe(360000);
    s.players[0].char = 'sejong';
    expect(taxDue(s,0)).toBe(0);
  });

  it('서울의 모든 땅은 같은 기본 배율로 시작하고 월급 증축 대상이 된다', () => {
    const s = game();
    const lots = pack.tiles.flatMap((t,i) => t.kind === 'land' ? [i] : []);
    for (const i of lots) {
      expect(groupTollRate(s,i)).toBe(1);
      expect(cardInfo(pack,s,i).tollNote).not.toContain('2배');
      s.owners[i] = {owner:0,level:0};
    }
    expect(salaryOptions(s,0).map(x => x.tile)).toEqual(lots);
  });

  it.each([[29,17,51,97,122],[31,19,56,100,124],[34,23,67,106,126]])(
    '고가 땅 %i번의 단계별 안내와 실제 통행료가 일치한다', (i, ...fees) => {
      const s = game();
      for (const level of [0,1,2,3] as const) {
        expect(baseToll(s,i,level)).toBe(fees[level]*10000);
        s.owners[i] = {owner:1,level};
        expect(cardInfo(pack,s,i).toll).toBe(fees[level]*10000);
        s.players[0].pos = i-3;
        s.forced = [[1,2]];
        const r = act(s,0,{type:'roll'});
        if (!r.ok) throw Error(r.error);
        expect(r.state.events.find(e=>e.type==='toll')).toMatchObject({amount:fees[level]*10000});
      }
    });

  it('송파·서초·강남을 한 명이 모두 소유할 때만 독점 배율을 한 번 적용한다', () => {
    const s = game();
    const tiles = [29,31,34];
    expect(tiles.map(i => pack.tiles[i].name)).toEqual(['송파구','서초구','강남구']);
    const rents = () => tiles.map(i => toll(s,i) / 10000);
    s.owners[34] = {owner:0,level:0};
    expect(rents()).toEqual([0,0,23]);
    s.owners[29] = {owner:0,level:0};
    expect(rents()).toEqual([17,0,23]);
    s.owners[31] = {owner:1,level:0};
    expect(rents()).toEqual([17,19,23]);
    expect(cardInfo(pack,s,34).tollNote).toBe('');
    s.owners[31] = {owner:0,level:0};
    expect(rents()).toEqual([34,37,45]);
    for (const i of tiles) expect(cardInfo(pack,s,i).tollNote).toBe('같은 색 독점 2배');
    s.owners[29] = null;
    expect(rents()).toEqual([0,19,23]);
    expect(cardInfo(pack,s,34).tollNote).toBe('');
  });

  it('강남구를 사서 독점할 때만 땅과 한옥 견적에 2배를 반영한다', () => {
    const s = game();
    const quote = () => landQuotes(s,34).map(q => q.rent / 10000);
    expect(quote()).toEqual([23,67]);
    s.owners[29] = {owner:0,level:2};
    expect(quote()).toEqual([23,67]);
    s.owners[31] = {owner:0,level:1};
    expect(quote()).toEqual([45,99]);
    expect(s.owners[34]).toBeNull();
  });

  it('남산서울타워의 각 단계는 별도 그림과 이름을 쓰고 최고 단계는 다른 명소와 같다', () => {
    const s = game();
    expect(pack.tiles[35].name).toBe('남산서울타워');
    expect(topLevel(s,35)).toBe(3);
    const levels=[0,1,2,3] as const;
    expect(levels.map(l=>levelName(s,35,l))).toEqual(['남산 전망대','소나무 산책길','사랑의 자물쇠','케이블카 야경']);
    expect(levelName(s,22,3)).toBe('랜드마크');
    const frames = levels.map(l=>readFileSync('public/img/city/seoul/namsan-'+l+'.webp','base64'));
    expect(new Set(frames).size).toBe(4);
  });
  it('15·20·30턴 게임을 각각 10판씩 끝낸다', () => {
    for (let seed=1;seed<=30;seed++) {
      let s=game(seed);
      for (let k=0;k<8000&&!s.winner;k++) {
        const actor=s.pending!.actor;
        const r=act(s,actor,botAction(s,actor));
        if (!r.ok) throw Error(r.error);
        s=r.state;
      }
      expect(s.winner).toBeTruthy();
    }
  });
});
