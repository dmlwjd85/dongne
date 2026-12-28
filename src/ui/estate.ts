/* 실제 아파트 시세. scripts/city-level.py 가 국토교통부 실거래 자료에서 뽑은 src/living/estate.json 을 읽는다.
 * home: 전용 80~86㎡ 집 한 채의 가운데 값(만 원), 2026년 7~12월 계약 */
import data from '../living/estate.json';
import type { MarketRow } from '../packs/types';

const rows: Record<string, { unit: number; home: number; sales: number }> = data;

/** 만 원 단위를 "3억 200만 원"으로. 백만 원 아래는 어림한다 */
export function eok(man: number): string {
  const n = man >= 1000 ? Math.round(man / 100) * 100 : Math.max(1, Math.round(man / 10) * 10 || Math.round(man));
  const big = Math.floor(n / 10_000), rest = n % 10_000;
  return `${big ? `${big}억` : ''}${big && rest ? ' ' : ''}${rest ? `${rest.toLocaleString('ko-KR')}만` : ''} 원`;
}

/** 도시의 국민평형 시세와 전국 가운데 값에 견준 배수 */
export function cityHome(id: string): { home: number; times: number; sales: number } | null {
  const row = rows[id];
  return row ? { home: row.home, times: Math.round(row.home / rows.korea.home * 10) / 10, sales: row.sales } : null;
}

/** 땅 한 칸의 실제 시세 한 줄. 아파트 거래가 없는 칸은 집터 100평(330㎡)으로 어림한다 */
export const realPrice = (row: MarketRow): string => (row.landFactor
  ? `실제로는 집터 100평에 약 <b>${eok(row.median * 330)}</b>`
  : `실제로는 84㎡ 아파트가 약 <b>${eok(row.median * 84)}</b>`);
