import { buyCost, houseCost, tileOf, toll, won } from '../engine/engine';
import type { GameState } from '../engine/types';
import { esc } from './text';

/** Use the new owner when pricing the toll, including a newly completed group. */
export function landQuotes(s: GameState, tile: number) {
  const owner = s.turn;
  const owners = s.owners.slice();
  return ([0, 1] as const).map(level => {
    const price = level === 0 ? buyCost(s, tile) : houseCost(s, tile);
    owners[tile] = { owner, level };
    return { level, price, balance: s.players[owner].cash - price, rent: toll({ ...s, owners }, tile) };
  });
}

export function landOffer(s: GameState, tile: number, ui: 'living' | 'classic'): string {
  const player = s.players[s.turn];
  const action = (option: 'land' | 'house' | 'skip') => ui === 'living'
    ? `data-a='${JSON.stringify({ type: 'buy', option })}'`
    : `data-act="buy" data-opt="${option}"${option === 'land' ? ' data-auto="1"' : ''}`;
  const cards = landQuotes(s, tile).map(({ level, price, balance, rent }) =>
    `<button type="button" class="lot-card" ${action(level ? 'house' : 'land')} ${balance < 0 ? 'disabled' : ''}>
      <span class="lot-art"><img alt="" src="img/city/land-${level}.webp"></span>
      <strong>${level ? '땅+한옥 사기' : '땅만 사기'}</strong>
      <span class="lot-row">받는 통행료 <b>${won(rent)}</b></span>
      <span class="lot-row">${balance < 0 ? `<b class="lot-short">${won(-balance)} 부족</b>` : `남는 돈 <b>${won(balance)}</b>`}</span>
      <span class="lot-total">총 <b>${won(price)}</b></span>
    </button>`
  ).join('');
  return `<div class="land-offer" role="group" aria-label="땅 구매 방법 선택">
    <div class="lot-head"><strong>${esc(tileOf(s,tile).name)} · 구매 선택</strong><span>보유 ${won(player.cash)}</span></div>
    ${player.foreseen === tile ? '<div class="lot-discount">지기삼사 · 두 선택 모두 땅값 반값</div>' : ''}
    <div class="lot-pair">${cards}</div>
    <button type="button" class="lot-skip" ${action('skip')}>안 사기</button>
  </div>`;
}
