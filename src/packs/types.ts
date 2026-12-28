/**
 * 지역팩 모양. 게임 규칙(엔진)은 이 모양만 보고 움직인다.
 * 새 시·도는 docs/city-creation.md에 따라 지도·명소·안내·시티투어도 연결한다.
 */
export type TileKind = 'start' | 'land' | 'spot' | 'chance' | 'island' | 'festival' | 'travel' | 'tax';

export interface PackTile {
  kind: TileKind;
  /** 칸 이름 (예: 대호지면, 왜목마을, 출발) */
  name: string;
  /** 땅값(원). 땅과 명소만 */
  price?: number;
  /** 색 묶음 번호 (땅만, 0부터) */
  group?: number;
  /** 소개 카드 한 줄 */
  intro?: string;
  /** 지역 명소에 별도 성장 이야기가 있으면 구매부터 최고 단계까지의 이름 */
  stageNames?: [string, string, string, string];
  /** 역사 명소면 옛 그림 테두리 */
  historic?: boolean;
  /** 바닷가 칸 (이순신 거북선) */
  sea?: boolean;
  /** 바다가 없는 도시에서 지정한 강·호수 연안 (거북선) */
  waterfront?: boolean;
}

export interface PackGroup {
  name: string;
  color: string;
}

export interface ChanceCard {
  id: number;
  good: boolean;
  title: string;
  effect: string;
}

export interface MarketRow {
  /** 만 원/㎡ 단위 거래 중앙값. 지목 '대'는 환산 계수도 남긴다. */
  median: number;
  sales: number;
  landFactor?: number;
  /** 만 원 단위 게임 기본가 */
  price: number;
}

export interface RegionPack {
  market: Record<string, MarketRow>;
  id: string;
  /** 판 이름 (예: 당진편) */
  name: string;
  /** 별명 */
  nickname?: string;
  /** 판 칸 전체(당진편 36칸), 출발에서 시계 반대 방향 순서 */
  tiles: PackTile[];
  groups: PackGroup[];
  /** 바로 이기는 데 필요한 같은 색 묶음 수 (없으면 규칙 기본값 3). 묶음이 3칸짜리인 판은 2로 낮춘다 */
  winGroups?: number;
  /** 세금 칸에서 일반 땅의 매입 정가도 건물값과 함께 과세한다. */
  taxLand?: boolean;
  /** 물가: 땅값이 비싼 도시에서 처음 돈·월급·명소·찬스·필살기처럼 땅값이 아닌 모든 돈에 곱하는 배수 (없으면 1) */
  inflation?: number;
  /** 첫 사람의 처음 돈(원). 없으면 공통 처음 돈에 물가를 곱한 값 */
  startCash?: number;
  /** 찬스 카드 16장 문구 (효과 번호는 엔진의 1~16번과 같다) */
  chance: ChanceCard[];
  /** 정해진 칸으로 가는 찬스 카드의 도착 칸 번호 (예: 8번 삽교호 견학 → 22) */
  chanceMoveTo: Record<number, number>;
  /** 판 그림 (public 아래 경로). 없으면 단색 판 */
  art?: {
    /** 판 가운데 지도 (정사각형) */
    map: string;
    /** 단청 띠 테두리 (정사각형, 판 한 변 전체) */
    frame: string;
    /** 오프닝 장면 그림 (가로 16:9). 없으면 가운데 지도를 비춘다 */
    opening?: string;
    /** 미리 그린 입체 판 전체 (scripts/render-board.mjs 로 만든다). 없으면 단순한 판 */
    board?: string;
  };
}
