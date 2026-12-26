/**
 * 캐릭터 기술 (2026-12-12 사용자 확정안).
 * 캐릭터마다 늘 켜진 작은 기술 하나와, 한 판에 한 번 쓰는 필살기 하나.
 * 필살기는 출발칸을 한 바퀴 지난 뒤부터 쓸 수 있다.
 * 규칙은 engine.ts 가 처리하고, 여기는 이름·설명과 언제 무엇을 고르는지만 적는다.
 */
import { MAN } from './rules';

/** 필살기를 어떻게 고르나: none 그냥 씀 · tile 칸 하나 · tiles 칸 두 개까지 · sum 주사위 합 · roll 쓰면서 바로 굴림 · toll 통행료 낼 때 */
export type UltPick = 'none' | 'tile' | 'tiles' | 'sum' | 'roll' | 'toll';

export interface Skill {
  passive: string;
  passiveText: string;
  ult: string;
  ultText: string;
  pick: UltPick;
}

export const HEOJUN_REFUND_MAX = 200 * MAN;
export const HEOJUN_REFUND_RATE = 2;

export const SKILLS: Record<string, Skill> = {
  sejong: { passive: '공법', passiveText: '세금 칸에서 세금을 내지 않아요.', ult: '4군 6진 개척', ultText: '가지 않고도 판 위 빈 땅·명소 2곳을 골라 20% 싸게 바로 사요.', pick: 'tiles' },
  sunsin: { passive: '거북선', passiveText: '해안과 지정된 강·호숫가 땅은 흥정과 태풍에서 안전해요.', ult: '명량', ultText: '남의 땅에 걸렸을 때 통행료를 내는 대신 그만큼을 은행에서 받아요.', pick: 'toll' },
  yeongsil: { passive: '앙부일구', passiveText: '주사위 홀짝을 노리면 맞힐 확률이 올라요(65% → 72.5%).', ult: '자격루', ultText: '내 땅·명소 최대 두 곳을 증축비 70% 할인으로 한 단계씩 올려요.', pick: 'tiles' },
  heojun: {
    passive: '동의보감', passiveText: '무인도는 1차례 짧고, 안개·매운 고추에 걸리지 않아요.',
    ult: '기사회생',
    ultText: `첫 바퀴부터 허준이 다른 사람에게 실제로 낸 통행료를 모두 더해요. 은행에서 그 합계의 ${HEOJUN_REFUND_RATE}배를 받아요(최대 ${HEOJUN_REFUND_MAX / MAN}만 원).`,
    pick: 'none',
  },
  jeongho: { passive: '발로 그린 지도', passiveText: '여행 칸에 서면 기다리지 않고 공짜로 바로 떠나요.', ult: '대동여지도', ultText: '주사위 대신 판 위 아무 칸으로 바로 가요. 출발을 지나면 월급도 받아요.', pick: 'tile' },
  kimgu: { passive: '동포의 성금', passiveText: '파산할 처지가 되면 한 번, 다른 사람들이 3만 원씩 보태 줘요.', ult: '독립자금', ultText: '다른 사람 모두에게 최대 25만 원씩 받고, 이번 차례에 한 번 더 굴려요.', pick: 'none' },
  gwansun: { passive: '옥중 만세', passiveText: '무인도에 갇혀 있는 동안 내 차례마다 모두에게 3만 원씩 받아요.', ult: '만세 행진', ultText: '이번에 굴려 지나가는 빈 땅·명소를 60% 할인받아 살 수 있어요.', pick: 'roll' },
  saimdang: { passive: '오만원권', passiveText: '월급을 5만 원 더 받아요.', ult: '초충도', ultText: '명소 하나를 바로 랜드마크로 만들어요. 빈 명소면 사면서 바로요.', pick: 'tile' },
  seondeok: { passive: '첨성대', passiveText: '찬스 칸에 서면 카드 3장을 보고 1장을 골라요.', ult: '지기삼사', ultText: '합을 정해 이동해요. 도착한 빈 땅·명소는 반값에 살 수 있고 한 번 더 굴려요.', pick: 'sum' },
};

export function skillOf(char: string | undefined | null): Skill | undefined {
  return char ? SKILLS[char] : undefined;
}

/** 숫자 */
export const SEJONG_DISCOUNT = 0.8;
export const SEJONG_TILES = 2;
export const YEONGSIL_CONTROL = 0.45;
export const YEONGSIL_TILES = 2;
export const YEONGSIL_RATE = 0.3;
export const GWANSUN_DISCOUNT = 0.4;
export const KIMGU_RESCUE = 3 * MAN;
export const KIMGU_FUND = 25 * MAN;
export const GWANSUN_ISLAND = 3 * MAN;
export const SEONDEOK_CARDS = 3;
export const SAIMDANG_SALARY = 5 * MAN;
