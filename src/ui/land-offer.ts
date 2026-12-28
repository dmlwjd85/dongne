import { buyCost, houseCost, packOf, regularSalary, taxDue, tileOf, toll, won } from '../engine/engine';
import type { GameState } from '../engine/types';
import { esc } from './text';
import { realPrice } from './estate';

/** Use the new owner when pricing the toll, including a newly completed group. */
export function landQuotes(s: GameState, tile: number) {
  const owner = s.turn;
  const owners = s.owners.slice();
  return ([0, 1] as const).map(level => {
    const price = level === 0 ? buyCost(s, tile) : houseCost(s, tile);
    owners[tile] = { owner, level };
    const after = { ...s, owners };
    return { level, price, balance: s.players[owner].cash - price, rent: toll(after, tile),
      tax: packOf(s).taxLand ? taxDue(after, owner) : null };
  });
}

/** art: 땅 그림 이름 (img/city/ 아래). 고장만의 동네 그림이 있으면 그 이름 */
export function landOffer(s: GameState, tile: number, ui: 'living' | 'classic', art = 'land'): string {
  const player = s.players[s.turn];
  const lot = tileOf(s,tile);
  const quotes = landQuotes(s,tile);
  const row = packOf(s).market[lot.name];
  const basis = `${lot.basePrice ? '매입 할증 포함 · ' : ''}${row.landFactor ? '집터' : '아파트'} 실거래 ${row.sales.toLocaleString('ko-KR')}건, 1㎡에 ${row.median.toLocaleString('ko-KR')}만 원`;
  const short = quotes[0].balance < 0;
  const salary = regularSalary(s, s.turn);
  const paydays = Math.ceil(-quotes[0].balance / salary);
  const action = (option: 'land' | 'house' | 'skip') => ui === 'living'
    ? `data-a='${JSON.stringify({ type: 'buy', option })}'`
    : `data-act="buy" data-opt="${option}"${option === (short ? 'skip' : 'land') ? ' data-auto="1"' : ''}`;
  const cards = quotes.map(({ level, price, balance, rent, tax }) =>
    `<button type="button" class="lot-card" ${action(level ? 'house' : 'land')} ${balance < 0 ? 'disabled' : ''}>
      <span class="lot-art"><img alt="" src="img/city/${art}-${level}.webp"></span>
      <strong>${level ? '땅+한옥 사기' : '땅만 사기'}</strong>
      <span class="lot-row">받는 통행료 <b>${won(rent)}</b></span>
      ${tax !== null ? `<span class="lot-row" title="구매 후 세금 칸에서 낼 총액">예상 세금 <b>${player.char === 'sejong' ? '공법 면제' : won(tax)}</b></span>` : ''}
      <span class="lot-row">${balance < 0 ? `<b class="lot-short">${won(-balance)} 부족</b>` : `남는 돈 <b>${won(balance)}</b>`}</span>
      <span class="lot-total">총 <b>${won(price)}</b></span>
    </button>`
  ).join('');
  return `<div class="land-offer" role="group" aria-label="땅 구매 방법 선택">
    <div class="lot-head"><strong>${esc(lot.name)} · ${short ? '땅값' : '구매 선택'}</strong><span>보유 ${won(player.cash)}</span></div>
    <div class="lot-basis">${realPrice(row)} <small>${basis}</small></div>
    ${player.foreseen === tile ? `<div class="lot-discount">지기삼사 · ${lot.basePrice ? '기본가 반값, 할증액은 그대로' : '두 선택 모두 땅값 반값'}</div>` : ''}
    ${short ? `<div class="lot-saving">땅만 사려면 월급 ${won(salary)}을 <b>${paydays}번</b> 더 모아야 해요.</div>` : ''}
    <div class="lot-pair">${cards}</div>
    <button type="button" class="lot-skip" ${action('skip')}>${short ? '확인하고 지나가기' : '안 사기'}</button>
  </div>`;
}
