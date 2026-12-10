/** 기획안 숫자 (지역과 상관없는 공용 규칙). 돈 단위는 원. */
export const MAN = 10_000;
export const START_CASH = 200 * MAN;
export const SALARY = 20 * MAN;
export const ISLAND_FARE = 10 * MAN;
export const ISLAND_TURNS = 3;
export const TRAVEL_FEE = 5 * MAN;
export const SPOT_TOLL = 5 * MAN;
export const TAX_RATE = 0.1;
export const TURN_LIMITS = [15, 20, 30] as const;
export const MIN_PLAYERS = 1;
export const MAX_PLAYERS = 4;

/** 단계별 짓는 값 배수 (땅만·주택·아파트·호텔·랜드마크) */
export const BUILD_RATE = [1, 0.5, 1, 1.5, 2] as const;
/** 단계별 통행료 배수 */
export const TOLL_RATE = [0.2, 0.6, 1.5, 3, 5] as const;
export const LEVEL_NAMES = ['땅', '주택', '아파트', '호텔', '랜드마크'] as const;

/** 바로 승리 조건 */
export const WIN_GROUPS = 3;
export const WIN_SPOTS = 6;

/** 시간 제한 (밀리초) */
export const DICE_MS = 15_000;
export const CHOICE_MS = 10_000;
export const TRADE_MS = 15_000;

/** 힘 게이지: 운 70%, 조절 30% */
export const GAUGE_CONTROL = 0.3;

/** 찬스 카드 돈 */
export const CARD_BONUS = 10 * MAN; // 2번
export const CARD_HARVEST = 3 * MAN; // 3번
export const CARD_FINE = 5 * MAN; // 12번
export const CARD_REPAIR = [0, 5 * MAN, 10 * MAN, 15 * MAN, 0] as const; // 14번 (랜드마크는 없음)
export const CARD_BACK = 3; // 10번
