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
  /** 캐릭터 필살기를 이미 썼나 (src/engine/skills.ts) */
  ult?: boolean;
  /** 이 판에서 남에게 낸 통행료 합 (허준 기사회생) */
  tollPaid?: number;
  /** 김구 동포의 성금을 이미 받았나 */
  rescued?: boolean;
  /** 이번 차례에 한 번 더 굴린다 (김구 독립자금) */
  extraRoll?: boolean;
  /** 이번 굴림이 유관순 만세 행진인가 */
  march?: boolean;
  /** 지기삼사로 고른 미소유 칸. 월급 증축을 먼저 처리해도 이 도착에서만 유효하다. */
  foreseen?: number;
}

export interface Owned {
  owner: number;
  level: Level;
}

/** 빚을 다 갚은 뒤 이어서 할 일 */
export type After = { kind: 'move' } | { kind: 'toll'; tile: number; coupon?: boolean };

export type Pending =
  | { kind: 'roll'; actor: number }
  | { kind: 'island'; actor: number }
  | { kind: 'travel'; actor: number; double?: boolean; /** 김정호: 여행 칸에 선 그 차례에 바로 떠난다 */ now?: boolean }
  | { kind: 'buy'; actor: number; tile: number }
  | { kind: 'build'; actor: number; tile: number }
  | { kind: 'tradeOffer'; actor: number; tile: number }
  | { kind: 'tradeOwner'; actor: number; tile: number; buyer: number; price: number }
  | { kind: 'tradeBuyer'; actor: number; tile: number; owner: number; price: number }
  | { kind: 'salaryBuild'; actor: number; tile: number; cost: number; next: 'land' | 'end' }
  /** 출발을 지난 사람이 가진 땅·명소를 내놓을지. next는 끝난 뒤 이어서 할 일 */
  | { kind: 'saleOffer'; actor: number; next: 'land' | 'end' }
  /** 내놓은 값에 살 사람을 찾는 중. buyers는 그 값을 낼 수 있는 사람들이고 동시에 답한다 */
  | { kind: 'saleAsk'; actor: number; tile: number; price: number; buyers: number[]; next: 'land' | 'end' }
  /** 둘 이상이 매입을 눌러 값을 써내는 중. buyers는 먼저 누른 차례 */
  | { kind: 'saleBid'; actor: number; tile: number; price: number; buyers: number[]; next: 'land' | 'end' }
  | { kind: 'festival'; actor: number }
  | { kind: 'pickSpot'; actor: number }
  | { kind: 'raise'; actor: number; amount: number; to: number | 'bank' | 'pool'; after: After }
  /** 이순신 명량: 통행료를 낼 칸에서 필살기를 쓸지 */
  | { kind: 'skillToll'; actor: number; tile: number }
  /** 유관순 만세 행진: 지나온 빈 땅 중 살 곳 고르기 */
  | { kind: 'march'; actor: number; tiles: number[]; salary: boolean }
  /** 선덕여왕 첨성대: 찬스 카드 2장 중 고르기 */
  | { kind: 'chancePick'; actor: number; cards: number[] };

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
  | { type: 'sale'; tile: number; price: number }
  | { type: 'noSale' }
  /** 한 사람의 답. 심판(또는 이 기기)이 모아서 아래 두 행동으로 한 번에 처리한다 */
  | { type: 'saleWant'; yes: boolean }
  | { type: 'saleBid'; price: number }
  | { type: 'saleAnswers'; yes: number[] }
  | { type: 'saleBids'; bids: { seat: number; price: number }[] }
  | { type: 'festival'; tile: number | null }
  | { type: 'pick'; tile: number }
  | { type: 'sell'; tile: number }
  /** 캐릭터 필살기 (tiles: 고른 칸, sum: 선덕여왕 주사위 합, gauge: 유관순 굴림) */
  | { type: 'skill'; tiles?: number[]; sum?: number; gauge?: number }
  | { type: 'noSkill' }
  | { type: 'march'; tiles: number[] }
  | { type: 'card'; card: number }
  | { type: 'skipChoice' };

export type WinReason = 'bankrupt' | 'monopoly' | 'spots' | 'turns';

export type GameEvent =
  | { type: 'dice'; seat: number; dice: number[]; double: boolean }
  | { type: 'move'; seat: number; from: number; to: number; back?: boolean; jump?: boolean }
  | { type: 'salary'; seat: number; amount: number; exact?: true }
  | { type: 'buy'; seat: number; tile: number; level: Level }
  | { type: 'build'; seat: number; tile: number; level: Level; salary?: boolean }
  | { type: 'toll'; seat: number; owner: number; tile: number; amount: number;
      /** 이체 직전 잔액. 이전 버전 방에서 받은 이벤트에는 없을 수 있다. */
      before?: { payer: number; owner: number }; coupon?: boolean; liquidation?: number }
  | { type: 'pay'; seat: number; amount: number; to: 'bank' | 'pool' }
  | { type: 'chance'; seat: number; card: number }
  | { type: 'festival'; seat: number; tile: number }
  | { type: 'taxPool'; seat: number; amount: number }
  | { type: 'island'; seat: number }
  | { type: 'leaveIsland'; seat: number }
  | { type: 'sell'; seat: number; tile: number; amount: number }
  | { type: 'tradeAsk'; seat: number; owner: number; tile: number; price: number }
  | { type: 'tradeCounter'; seat: number; buyer: number; tile: number; price: number }
  | { type: 'tradeDone'; seat: number; owner: number; tile: number; price: number;
      /** 출발선에서 내놓은 땅이 팔렸다. bids는 값을 써낸 사람이 둘 이상일 때 높은 차례 */
      sale?: true; bids?: { seat: number; price: number }[] }
  | { type: 'saleOpen'; seat: number; tile: number; price: number }
  | { type: 'saleRace'; seat: number; tile: number; price: number; buyers: number[] }
  | { type: 'saleNo'; seat: number; tile: number }
  | { type: 'tradeNo'; seat: number; tile: number }
  | { type: 'bankrupt'; seat: number }
  | { type: 'finale'; seats: number[] }
  /** 캐릭터 기술이 발동했다 (ult: 필살기) */
  | { type: 'skill'; seat: number; char: string; ult: boolean; text: string }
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
