/** 기획안 숫자 (지역과 상관없는 공용 규칙). 돈 단위는 원. */
export const MAN = 10_000;
export const START_CASH = 200 * MAN;
export const SALARY = 20 * MAN;
/** 물가가 비싼 도시의 월급은 물가가 오른 폭의 이만큼만 오른다. 큰 도시에서는 땅과 집 사기가 조금 빠듯하다 */
export const SALARY_CATCHUP = 0.5;
export const ISLAND_FARE = 10 * MAN;
export const ISLAND_TURNS = 3;
export const TRAVEL_FEE = 5 * MAN;
export const SPOT_PRICE = 25 * MAN;
export const SPOT_TOLL = 6 * MAN;
export const TAX_RATE = 0.1;
/** 턴 수: 15·20·30턴, 0은 '끝까지'(한 명만 남거나 바로 승리할 때까지) */
export const TURN_LIMITS = [15, 20, 30, 0] as const;
export const MIN_PLAYERS = 1;
export const MAX_PLAYERS = 4;

/** 개발 3단계: 조선시대 한옥 → 근대 아파트 → 현대 신도시 */
export const TOP_LEVEL = 3;
/** 단계별 짓는 값 배수 (땅만·한옥·아파트·신도시) */
export const BUILD_RATE = [1, 0.5, 1, 2] as const;
/** 단계별 통행료 배수. 통행료는 어느 땅이든 땅값에 정비례한다 */
export const TOLL_RATE = [0.2, 0.6, 1.5, 3] as const;
/** 이 값부터는 돈이 모자란 사람에게도 구매 창을 열어 얼마나 더 모아야 하는지 보여 준다 */
export const SAVING_PRICE = 40 * MAN;
export const LEVEL_NAMES = ['땅', '한옥', '아파트', '신도시'] as const;
export const ERA_NAMES = ['', '조선시대', '근대', '현대'] as const;

/** 명소(관광지)도 키울 수 있다(2026-12-11 "관광지도 업그레이드 가능하게", "랜드마크까지 가야지"):
 *  명소 → 이름난 명소 → 대표 명소 → 랜드마크. 통행료는 (가진 명소 수 × 6만) × 단계 배수.
 *  값·배수는 AI 대전으로 맞춤(아래 숫자 근거는 PR 설명). 랜드마크는 땅의 신도시처럼 첫 바퀴에는 못 짓고, 흥정·태풍에서 안전. */
export const SPOT_TOP = 3;
export const SPOT_BUILD_RATE = [1, 0.5, 1, 1.5] as const;
export const SPOT_TOLL_RATE = [1, 1.5, 2.2, 3.2] as const;
export const SPOT_LEVEL_NAMES = ['명소', '이름난 명소', '대표 명소', '랜드마크'] as const;

/** 바로 승리 조건: 같은 색 묶음 3개 독점(그 안에 신도시가 1곳 이상) 또는 명소 12곳 중 9곳 */
export const WIN_GROUPS = 3;
export const WIN_GROUPS_NEED_TOP = 1;
export const WIN_SPOTS = 9;

/** 뒤 순서 보너스: 둘째 +15만, 셋째 +30만, 넷째 +45만 (자리 번호 × 15만 원) */
export const SEAT_BONUS = 15 * MAN;
/** 월급날 증축: 내 땅·명소 한 곳을 반값에 한 단계. 현금이 이만큼 남을 때만.
 *  처음엔 아파트까지였는데 사용자 요청("랜드마크도 월급 받으면 올릴 수 있게")으로 신도시·랜드마크까지 (2026-12-11).
 *  추천은 낮은 단계 → 싼 곳부터, 사람은 다른 칸을 고를 수 있다. */
export const SALARY_BUILD_KEEP = 30 * MAN;
export const SALARY_BUILD_DISCOUNT = 0.5;
/** 막판 대축제: 정한 턴이 있을 때 마지막 이만큼 턴은 모든 통행료 1.5배, 꼴찌는 주사위 조절이 30% → 50% */
export const FINALE_TURNS = 3;
export const FINALE_TOLL = 1.5;
export const FINALE_CONTROL = 0.5;
/** 흥정 창을 저절로 띄우는 기준: 이 흥정으로 명소가 이만큼 이상 되면 */
export const TRADE_POPUP_SPOTS = 4;

/** 출발선 땅 팔기: 가장 높게 부를 수 있는 값, AI가 돈이 이보다 적을 때 땅을 내놓는다 */
export const SALE_MAX = 99_999 * MAN;
export const SALE_BOT_CASH = 40 * MAN;

/** 시간 제한 (밀리초) */
export const SALE_OFFER_MS = 25_000;
export const SALE_ASK_MS = 5_000;
export const SALE_BID_MS = 12_000;
export const DICE_MS = 15_000;
export const CHOICE_MS = 10_000;
export const TRADE_MS = 15_000;

/** 힘 게이지: 운 70%, 조절 30% */
export const GAUGE_CONTROL = 0.3;

/** 찬스 카드 돈 */
export const CARD_BONUS = 10 * MAN; // 2번
export const CARD_HARVEST = 3 * MAN; // 3번
export const CARD_FINE = 5 * MAN; // 12번
export const CARD_REPAIR = [0, 5 * MAN, 10 * MAN, 15 * MAN] as const; // 14번 (한옥·아파트·신도시)
export const CARD_BACK = 3; // 10번
