import { MAN } from './rules';
import type { GameState } from './types';

export const seasonNames = ['봄', '여름', '가을', '겨울'] as const;
export type SeasonIndex = 0 | 1 | 2 | 3;
export const seasonRules = [
  '홀수는 황사로 늦어지고, 짝수는 꽃가루 알레르기 약값을 내요.',
  '홀수는 홍수 수해 복구비를 내고, 짝수는 둑을 지켜 포상금을 받아요.',
  '풍년이에요! 홀수는 대풍, 짝수는 풍년 보너스를 받아요.',
  '홀수는 혹한으로 늦어지고, 짝수는 난방비 지원을 받아요.',
] as const;

// Each pair is [strong, weak]. A full cycle can repeat several times in one game.
export const climate: Record<string, readonly [SeasonIndex, SeasonIndex]> = {
  sejong: [2, 1], sunsin: [1, 0], yeongsil: [1, 3],
  heojun: [0, 2], jeongho: [3, 1], kimgu: [3, 0],
  gwansun: [0, 3], saimdang: [2, 3], seondeok: [1, 2],
};

export function affinityText(char?: string): string {
  const pair = char && climate[char];
  return pair ? seasonNames[pair[0]] + '에 강함 · ' + seasonNames[pair[1]] + '에 약함' : '';
}

// A lap already completed still counts after elimination, so time cannot reverse.
export function seasonLap(s: GameState): number {
  const laps = s.players.map(p => p.laps).sort((a, b) => b - a);
  return laps[1] ?? laps[0] ?? 0;
}
export function seasonOf(s: GameState): SeasonIndex {
  return (seasonLap(s) % 4) as SeasonIndex;
}

export interface WeatherEffect {
  name: string;
  cash: number;
  steps: number;
  affinity: '강점' | '약점' | '';
  text: string;
}

/** Shared by the odds preview, AI and referee. Never consumes a random number. */
export function forecast(s: GameState, seat: number, odd: boolean): WeatherEffect | null {
  const p = s.players[seat];
  if (!s.seasonEvents || s.round === 1 || p.oneDie || p.march || p.island || p.doubles >= 2 ||
      p.weatherLap === seasonLap(s)) return null;
  const i = seasonOf(s);
  const pair = p.char && climate[p.char];
  const strong = pair && pair[0] === i, weak = pair && pair[1] === i;
  const loss = strong ? 0 : weak ? 2 : 1;
  let name: string, money = 0, steps = 0;
  if (i === 0 && odd) { name = '황사'; steps = -loss; }
  else if (i === 0) { name = '알레르기 약값'; money = strong ? 0 : weak ? -5 : -3; }
  else if (i === 1 && odd) { name = '수해 복구비'; money = strong ? 0 : weak ? -9 : -6; }
  else if (i === 1) { name = '둑 지킴'; money = 2; }
  else if (i === 2) { name = odd ? '대풍' : '풍년'; money = (odd ? 10 : 6) + (strong ? 4 : weak ? -3 : 0); }
  else if (odd) { name = '혹한'; steps = -loss; }
  else { name = '난방 지원'; money = 2; }
  // Repairs and medicine never force a sale or put the player in debt.
  const cash = Math.max(money * MAN, -Math.max(0, p.cash));
  const affected = i === 0 || i === 2 || odd;
  const affinity = !affected ? '' : strong ? '강점' : weak ? '약점' : '';
  const change = steps ? steps + '칸' : cash ? (cash > 0 ? '+' : '') + cash / MAN + '만 원' :
    strong && odd && i !== 1 ? '면역' : '면제';
  return { name, cash, steps, affinity, text: name + ' ' + change };
}
