/** 0 땅만 · 1 한옥(조선시대) · 2 아파트(근대) · 3 신도시(현대) */
export type Level = 0 | 1 | 2 | 3;

export interface Seat {
  id: string;
  name: string;
  bot: boolean;
  /** 말 캐릭터 id (src/characters.ts) */
  char?: string;
  /** AI 수준 (AI 자리만): 1 부린이 · 2 발품꾼 · 3 집장이 · 4 큰 손 */
  botLevel?: 1 | 2 | 3 | 4;
}

export interface Player extends Seat {
  cash: number;
  pos: number;
  alive: boolean;
  /** 출발칸을 지난 횟수 (0이면 첫 바퀴) */
  laps: number;
  /** 무인도에서 남은 쉬는 차례 (0이면 무인도 아님) */
  island: number;
  /** 쉬어야 할 차례 수 (찬스 9번) */
  skip: number;
  /** 다음 차례 주사위 1개만 (찬스 15번) */
  oneDie: boolean;
  /** 무인도 탈출권 (찬스 6번) */
  ticket: boolean;
  /** 통행료 반값 쿠폰 (찬스 7번) */
  coupon: boolean;
  /** 다음 차례에 여행 (여행칸) */
  travel: boolean;
  /** 이번 차례 연속 더블 수 */
  doubles: number;
}

export interface Owned {
  owner: number;
  level: Level;
}

/** 빚을 다 갚은 뒤 이어서 할 일 */
export type After = { kind: 'move' } | { kind: 'toll'; tile: number };

export type Pending =
  | { kind: 'roll'; actor: number }
  | { kind: 'island'; actor: number }
  | { kind: 'travel'; actor: number }
  | { kind: 'buy'; actor: number; tile: number }
  | { kind: 'build'; actor: number; tile: number }
  | { kind: 'tradeOffer'; actor: number; tile: number }
  | { kind: 'tradeOwner'; actor: number; tile: number; buyer: number; price: number }
  | { kind: 'tradeBuyer'; actor: number; tile: number; owner: number; price: number }
  | { kind: 'salaryBuild'; actor: number; tile: number; cost: number; next: 'land' | 'end' }
  | { kind: 'festival'; actor: number }
  | { kind: 'pickSpot'; actor: number }
  | { kind: 'raise'; actor: number; amount: number; to: number | 'bank' | 'pool'; after: After };

export type Action =
  | { type: 'roll'; gauge?: number }
  | { type: 'payIsland' }
  | { type: 'ticket' }
  | { type: 'buy'; option: 'land' | 'house' | 'skip' }
  | { type: 'build'; yes: boolean }
  | { type: 'trade'; price: number }
  | { type: 'noTrade' }
  | { type: 'answer'; reply: 'accept' | 'reject' | 'counter'; price?: number }
  | { type: 'salaryBuild'; yes: boolean; /** 다른 칸을 고르면 그 칸 (없으면 추천 칸) */ tile?: number }
  | { type: 'festival'; tile: number | null }
  | { type: 'pick'; tile: number }
  | { type: 'sell'; tile: number };

export type WinReason = 'bankrupt' | 'monopoly' | 'spots' | 'turns';

export type GameEvent =
  | { type: 'dice'; seat: number; dice: number[]; double: boolean }
  | { type: 'move'; seat: number; from: number; to: number; back?: boolean; jump?: boolean }
  | { type: 'salary'; seat: number; amount: number }
  | { type: 'buy'; seat: number; tile: number; level: Level }
  | { type: 'build'; seat: number; tile: number; level: Level; salary?: boolean }
  | { type: 'toll'; seat: number; owner: number; tile: number; amount: number }
  | { type: 'pay'; seat: number; amount: number; to: 'bank' | 'pool' }
  | { type: 'chance'; seat: number; card: number }
  | { type: 'festival'; seat: number; tile: number }
  | { type: 'taxPool'; seat: number; amount: number }
  | { type: 'island'; seat: number }
  | { type: 'leaveIsland'; seat: number }
  | { type: 'sell'; seat: number; tile: number; amount: number }
  | { type: 'tradeAsk'; seat: number; owner: number; tile: number; price: number }
  | { type: 'tradeCounter'; seat: number; buyer: number; tile: number; price: number }
  | { type: 'tradeDone'; seat: number; owner: number; tile: number; price: number }
  | { type: 'tradeNo'; seat: number; tile: number }
  | { type: 'bankrupt'; seat: number }
  | { type: 'finale'; seats: number[] }
  | { type: 'win'; seats: number[]; reason: WinReason };

export interface GameState {
  pack: string;
  rng: number;
  players: Player[];
  /** 칸마다 주인 (없으면 null) */
  owners: (Owned | null)[];
  /** 축제가 열린 칸 (항상 하나) */
  festival: number | null;
  /** 세금 모은 돈 */
  taxPool: number;
  /** 지금 차례인 자리 */
  turn: number;
  /** 몇 번째 턴(모두 한 번씩 하면 1턴) */
  round: number;
  /** 방장이 정한 턴 수 (15·20·30) */
  turnLimit: number;
  pending: Pending | null;
  deck: number[];
  discard: number[];
  /** 방금 굴린 주사위 */
  dice: number[] | null;
  /** 이번 차례에 더블이 나와 한 번 더 굴리나 */
  again: boolean;
  /** 이번 차례에 흥정을 했나 */
  traded: boolean;
  /** 방금 뽑은 찬스 카드 */
  lastCard: number | null;
  log: string[];
  /** 행동 번호 (화면·소리가 새 사건을 알아챈다) */
  seq: number;
  /** 방금 행동으로 생긴 일들 */
  events: GameEvent[];
  winner: { seats: number[]; reason: WinReason } | null;
  /** 시험용: 다음에 나올 주사위를 정해 둔다 */
  forced?: number[][];
}

export type ActionResult = { ok: true; state: GameState } | { ok: false; error: string };
