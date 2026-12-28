/** 캐릭터 선택, 인물 정보, 경기 중 선택창에서 같은 기술 설명을 쓴다. */
import { inflate, roundMan, wageTimes } from './money';
import { FINALE_CONTROL, FINALE_TURNS, GAUGE_CONTROL, ISLAND_TURNS, MAN, SALARY } from './rules';

export type UltPick = 'none' | 'tile' | 'tiles' | 'sum' | 'roll' | 'toll';

export interface Skill {
  passive: string;
  passiveText: string;
  ult: string;
  ultText: string;
  /** 실제 사용 전 확인해야 하는 조건이나 예외 */
  note: string;
  example: string;
  pick: UltPick;
}

export const SEJONG_DISCOUNT = 0.8;
export const SEJONG_TILES = 2;
export const YEONGSIL_CONTROL = 0.45;
export const YEONGSIL_TILES = 2;
export const YEONGSIL_RATE = 0.3;
export const HEOJUN_REFUND_MAX = 200 * MAN;
export const HEOJUN_REFUND_RATE = 2;
export const GWANSUN_DISCOUNT = 0.4;
export const KIMGU_RESCUE = 3 * MAN;
export const KIMGU_FUND = 25 * MAN;
export const GWANSUN_ISLAND = 3 * MAN;
export const SEONDEOK_CARDS = 3;
export const SAIMDANG_SALARY = 5 * MAN;

export const aimPercent = (control: number) => Number((50 + 50 * control).toFixed(1));
const saimdangText = (usual: number, mine: number) => `출발을 지나면 기본 월급에 ${mine - usual}만 원을 더해 ${mine}만 원을 받아요. 출발에 딱 도착하면 보너스까지 두 배로 총 ${2 * mine}만 원을 받아요.`;
const jeonghoText = (usual: number) => `출발 칸에 딱 도착하면 월급 두 배인 ${2 * usual}만 원을 받아요.`;

export const SKILLS: Record<string, Skill> = {
  sejong: {
    passive: '공법',
    passiveText: '세금 칸에 멈추면 세금이 0원이에요. 통행료와 찬스 카드의 벌금·수리비는 내요.',
    ult: '4군 6진 개척', pick: 'tiles',
    ultText: `이동 없이 판 어디서든 주인 없는 땅·명소를 합쳐 1~${SEJONG_TILES}곳 골라 기본가에서 ${Math.round((1 - SEJONG_DISCOUNT) * 100)}% 할인받아요.`,
    note: '한 곳만 사도 사용이 끝나요. 건물은 따로 지어요. 매입 후 주사위를 굴려요.',
    example: '기본가가 10만 원과 20만 원이면 두 곳을 총 24만 원에 사요.',
  },
  sunsin: {
    passive: '거북선',
    passiveText: '지정된 물가의 내 땅·명소는 상대가 흥정할 수 없고 태풍에도 단계가 내려가지 않아요.',
    ult: '명량', pick: 'toll',
    ultText: '남의 땅·명소에서 통행료를 내지 않고 은행에서 그 금액을 받아요. 땅 주인에게는 돈이 가지 않아요.',
    note: '쿠폰이 있어도 원래 통행료만큼 받고 쿠폰은 남아요. 그냥 내면 쿠폰이 먼저 적용되고 명량은 남아요.',
    example: '통행료가 20만 원이면 내 돈이 20만 원 늘고 상대의 돈은 그대로예요.',
  },
  yeongsil: {
    passive: '앙부일구',
    passiveText: `주사위 2개를 굴릴 때 꾹 눌러 홀짝을 노리면 성공률이 ${aimPercent(GAUGE_CONTROL)}%에서 ${aimPercent(YEONGSIL_CONTROL)}%로 올라요. 짧게 누르거나 1개만 굴리면 적용되지 않아요. 마지막 ${FINALE_TURNS}턴에 총재산이 가장 적어 보정을 받으면 ${aimPercent(FINALE_CONTROL)}%예요.`,
    ult: '자격루', pick: 'tiles',
    ultText: `내 땅·명소 1~${YEONGSIL_TILES}곳을 각각 한 단계 올려요. 다음 단계 건축비를 ${Math.round((1 - YEONGSIL_RATE) * 100)}% 할인받아 ${YEONGSIL_RATE * 100}%만 내요.`,
    note: '최고 단계는 제외해요. 한 곳에 두 번 쓸 수 없어요. 증축 후 주사위를 굴려요.',
    example: '다음 단계 건축비가 20만 원이면 6만 원을 내요.',
  },
  heojun: {
    passive: '동의보감',
    passiveText: `무인도에서 더블이 안 나와도 최대 ${ISLAND_TURNS - 1}차례만 쉬어요. 찬스 카드로 한 차례 쉬거나 다음에 주사위 1개만 굴리는 효과도 막아요.`,
    ult: '기사회생', pick: 'none',
    ultText: `첫 바퀴부터 허준이 다른 사람에게 실제로 낸 통행료를 모두 더해요. 은행에서 그 합계의 ${HEOJUN_REFUND_RATE}배를 받아요(최대 ${HEOJUN_REFUND_MAX / MAN}만 원).`,
    note: '쿠폰 할인 후 낸 돈만 더해요. 받은 통행료와 세금·땅값·건축비는 제외해요. 파산할 때 자동으로 발동하지 않아요.',
    example: '10만 원과 20만 원을 냈다면 총 60만 원을 받아요. 상대가 받은 돈은 그대로예요.',
  },
  jeongho: {
    passive: '발로 그린 지도',
    passiveText: '여행 칸에 도착하면 곧바로 여행비 없이 다른 칸으로 가거나 그 자리에 머물 수 있어요. 도착한 칸의 통행료는 내요.',
    ult: '대동여지도', pick: 'tile',
    ultText: '주사위를 굴리는 대신 다른 칸을 하나 골라 바로 가요. 앞으로 이동하며 출발을 지나면 월급을 받아요.',
    note: '도착 칸의 구매·통행료·무인도 규칙도 그대로 적용돼요. 칸을 누르면 바로 이동해요.',
    example: jeonghoText(SALARY / MAN),
  },
  kimgu: {
    passive: '동포의 성금',
    passiveText: `땅을 다 팔아도 낼 돈이 모자라면 한 판에 한 번 자동으로 각 상대에게서 최대 ${KIMGU_RESCUE / MAN}만 원씩 받아요. 상대가 가진 현금까지만 받고, 그래도 부족하면 파산해요.`,
    ult: '독립자금', pick: 'none',
    ultText: `파산하지 않은 상대 한 명당 최대 ${KIMGU_FUND / MAN}만 원씩 받아요. 주사위를 굴린 뒤 한 번 더 굴릴 기회를 얻어요.`,
    note: '상대는 가진 현금까지만 내요. 무인도에 갇히거나 여행 칸에서 차례가 끝나면 추가 굴림은 사라져요.',
    example: '두 상대의 현금이 40만 원과 8만 원이면 25만 원과 8만 원, 총 33만 원을 받아요.',
  },
  gwansun: {
    passive: '옥중 만세',
    passiveText: `무인도에서 내 차례가 시작될 때마다 탈출 시도 전에 상대 한 명당 최대 ${GWANSUN_ISLAND / MAN}만 원씩 받아요. 상대는 가진 현금까지만 내요. 갇힌 순간에는 받지 않아요.`,
    ult: '만세 행진', pick: 'roll',
    ultText: `즉시 주사위를 굴려 지나친 빈 땅·명소를 여러 곳 살 수 있어요. 기본가 ${Math.round((1 - GWANSUN_DISCOUNT) * 100)}% 할인, 도착 칸은 제외해요.`,
    note: '살 곳이 없어도 사용이 끝나요. 구매를 건너뛸 수 있고, 도착 칸은 평소대로 진행해요.',
    example: '5칸 가면 1~4번째 칸만 할인돼요. 기본가 10만 원인 곳은 4만 원에 사요.',
  },
  saimdang: {
    passive: '오만원권',
    passiveText: saimdangText(SALARY / MAN, (SALARY + SAIMDANG_SALARY) / MAN),
    ult: '초충도', pick: 'tile',
    ultText: '명소 한 곳을 곧바로 최고 단계인 랜드마크로 만들어요. 내 명소는 무료, 주인 없는 명소는 매입비만 내요.',
    note: '일반 땅, 상대 명소, 이미 완성한 랜드마크는 제외해요. 완성 후 주사위를 굴려요.',
    example: '빈 명소가 25만 원이면 25만 원만 내고 모든 단계의 건축비를 아껴요.',
  },
  seondeok: {
    passive: '첨성대',
    passiveText: `찬스 칸에서 카드 최대 ${SEONDEOK_CARDS}장의 효과를 보고 1장만 골라요. 고른 효과만 적용되고 나머지는 버려요.`,
    ult: '지기삼사', pick: 'sum',
    ultText: '2~12칸 중 이동할 거리를 골라요. 도착한 빈 땅·명소의 기본가만 반값이고, 추가 굴림 기회가 생겨요.',
    note: '건축비와 통행료는 그대로예요. 무인도에 갇히거나 여행 칸에서 차례가 끝나면 추가로 굴릴 수 없어요.',
    example: '기본가 10만 원인 땅에 건축비 5만 원을 더하면 총 10만 원을 내요.',
  },
};

export function skillOf(char: string | undefined | null): Skill | undefined {
  return char ? SKILLS[char] : undefined;
}

/** 물가가 비싼 도시에서는 설명 속 금액도 그 도시의 값으로 바꾼다 */
export function skillAt(char: string | undefined | null, inflation?: number): Skill | undefined {
  const sk = skillOf(char);
  if (!sk || !inflation) return sk;
  const at = (text: string) => inflate(text, inflation);
  const wage = (n: number) => roundMan(n * wageTimes(inflation)) / MAN;
  return { ...sk, ultText: at(sk.ultText), note: at(sk.note),
    passiveText: char === 'saimdang' ? saimdangText(wage(SALARY), wage(SALARY + SAIMDANG_SALARY)) : at(sk.passiveText),
    example: char === 'jeongho' ? jeonghoText(wage(SALARY)) : at(sk.example) };
}

export function skillTiming(sk: Skill): string {
  const when = sk.pick === 'toll' ? '통행료를 내기 직전' : '자기 차례에 굴리기 전';
  return `첫 바퀴를 마친 뒤 한 판에 한 번 · ${when}에 선택`;
}
