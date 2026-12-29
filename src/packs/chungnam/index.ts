import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import { dangjin } from '../dangjin';
import type { RegionPack } from '../types';
import { staged } from '../stages';

/**
 * 충남 지역팩. 충청남도 15개 시·군(8시 7군)을 권역 5색 × 3칸 땅으로, 명소 12곳을 올린다(2026-12-11 선생님 확정).
 * 판은 당진편과 같은 36칸: 모서리 4 + 땅 15 + 명소 12 + 찬스 4 + 세금 1.
 * 소개글(intro)에 쓴 사실과 확인한 곳은 docs/소개글-출처-충남.md 에 칸마다 적었다.
 */

/** 찬스 16장: 효과는 당진편과 같고(엔진의 1~16번), 제목만 충남 이야기로 바꾼다 */
const CHANCE_TITLES: Record<number, string> = {
  1: '꽃지에서 해넘이를 봤어요!',
  2: '보령머드축제 대박!',
  3: '논산 딸기 풍년!',
  4: '백제 역사 여행 떠나기',
  5: '한산모시 큰 잔치!',
  8: '국립생태원 견학',
  9: '서해대교에 안개',
  13: '격렬비열도행 배를 잘못 탔어요',
  15: '청양 고추가 너무 매워요',
};

export const chungnam: RegionPack = {
  market,
  id: 'chungnam',
  name: '충남편',
  nickname: '충남의 마블',
  groups: [
    { name: '내포', color: '#8fcf7a' },
    { name: '금강 백제', color: '#f3d34a' },
    { name: '남부 내륙', color: '#c79a6b' },
    { name: '서해안', color: '#79c6ea' },
    { name: '북부', color: '#7f9ff0' },
  ],
  tiles: staged([
    // 1변
    { kind: 'start', name: '출발(내포신도시)' },
    { kind: 'land', name: '예산군', price: market.예산군.price * MAN, group: 0, intro: '예당호에 길이 402미터 출렁다리가 놓여 있어요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '청양군', price: market.청양군.price * MAN, group: 0, intro: '칠갑산이 있고, 고추와 구기자가 많이 나는 고장이에요.' },
    { kind: 'land', name: '홍성군', price: market.홍성군.price * MAN, group: 0, intro: '충남도청이 있는 내포신도시가 있고, 김좌진 장군과 한용운 선생이 태어난 곳이에요.' },
    { kind: 'spot', name: '관촉사', price: SPOT_PRICE, historic: true, intro: '고려 때 만든 키 18미터쯤의 돌부처님 ‘은진미륵’이 서 있어요. 우리나라에서 가장 큰 석불이에요.' },
    { kind: 'land', name: '서천군', price: market.서천군.price * MAN, group: 1, intro: '여름 옷감 한산모시를 짜는 솜씨가 유네스코 인류무형유산에 올랐어요.' },
    { kind: 'spot', name: '국립생태원', price: SPOT_PRICE, intro: '열대부터 극지까지 세계 다섯 기후의 동식물을 한곳에서 볼 수 있어요.' },
    { kind: 'land', name: '부여군', price: market.부여군.price * MAN, group: 1, intro: '백제의 마지막 수도 사비가 있던 곳이에요.' },
    // 2변
    { kind: 'island', name: '무인도(격렬비열도)' },
    { kind: 'spot', name: '정림사지', price: SPOT_PRICE, historic: true, intro: '백제 때 절이 있던 자리로, 국보인 오층석탑이 서 있어요.' },
    { kind: 'land', name: '공주시', price: market.공주시.price * MAN, group: 1, intro: '백제의 두 번째 수도 웅진이 있던 곳이에요.' },
    { kind: 'spot', name: '무령왕릉', price: SPOT_PRICE, historic: true, intro: '1971년에 발견된 백제 무령왕의 무덤으로, 누구의 무덤인지 밝혀진 왕릉이에요.' },
    { kind: 'spot', name: '서해대교', sea: true, price: SPOT_PRICE, intro: '충남 당진과 경기 평택 사이의 아산만을 가로지르는 다리예요. 높은 주탑과 비스듬한 케이블을 찾아보세요.' },
    { kind: 'spot', name: '공산성', price: SPOT_PRICE, historic: true, intro: '백제가 웅진에 도읍했을 때의 산성으로, 유네스코 세계유산이에요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '계룡시', price: market.계룡시.price * MAN, group: 2, intro: '2003년에 논산에서 나뉘어 시가 된 곳으로, 육군·해군·공군 본부가 모여 있어요.' },
    { kind: 'land', name: '금산군', price: market.금산군.price * MAN, group: 2, intro: '인삼으로 이름난 고장으로, 해마다 인삼 축제가 열려요.' },
    // 3변
    { kind: 'festival', name: '축제(보령머드축제)' },
    { kind: 'spot', name: '수덕사', price: SPOT_PRICE, historic: true, intro: '대웅전은 고려 때인 1308년에 지은 나무 건물로, 국보예요.' },
    { kind: 'land', name: '논산시', price: market.논산시.price * MAN, group: 2, intro: '달콤한 딸기로 이름나고, 육군훈련소가 있는 곳이에요.' },
    { kind: 'land', name: '태안군', sea: true, price: market.태안군.price * MAN, group: 3, intro: '바다로 길게 뻗은 땅으로, 안면도와 많은 해수욕장이 있어요.' },
    { kind: 'spot', name: '꽃지해수욕장', sea: true, price: SPOT_PRICE, intro: '안면도에 있는 바닷가로, 해 질 무렵 노을이 아름답기로 이름났어요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '보령시', sea: true, price: market.보령시.price * MAN, group: 3, intro: '여름마다 진흙으로 노는 보령머드축제가 열려요.' },
    { kind: 'spot', name: '대천해수욕장', sea: true, price: SPOT_PRICE, intro: '서해안의 큰 해수욕장으로, 보령머드축제가 열리는 곳이에요.' },
    { kind: 'land', name: '서산시', price: market.서산시.price * MAN, group: 3, intro: '조선 때 쌓은 해미읍성이 잘 남아 있는 곳이에요.' },
    // 4변
    { kind: 'travel', name: '여행(천안아산역)' },
    { kind: 'spot', name: '마애여래삼존상', price: SPOT_PRICE, historic: true, intro: '백제 때 바위에 새긴 세 부처님으로, 환한 웃음 때문에 ‘백제의 미소’라고 불러요.' },
    { kind: 'land', name: '당진시', price: market.당진시.price * MAN, group: 4, intro: '서해대교가 놓여 있고, 우리나라 첫 신부 김대건 신부가 태어난 곳이에요.' },
    { kind: 'tax', name: '세금' },
    { kind: 'land', name: '천안시', price: market.천안시.price * MAN, group: 4, intro: '충청남도에서 가장 큰 도시로, 유관순 열사가 만세를 외친 아우내 장터가 있어요.' },
    { kind: 'spot', name: '현충사', price: SPOT_PRICE, historic: true, intro: '임진왜란 때 나라를 지킨 이순신 장군을 기리는 사당이에요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '아산시', price: market.아산시.price * MAN, group: 4, intro: '이순신 장군을 모신 현충사가 있어요.' },
    { kind: 'spot', name: '독립기념관', price: SPOT_PRICE, intro: '온 국민이 모은 성금으로 지어 1987년 광복절에 문을 연, 독립운동의 역사를 담은 곳이에요.' },
  ], stages),
  // 묶음이 3칸이라 3묶음 독점은 거의 나오지 않는다(AI 300판에 1판). 2묶음 독점 + 신도시로 바로 이긴다.
  winGroups: 2,
  chanceMoveTo: { 8: 7 },
  chance: dangjin.chance.map((c) => ({ ...c, title: CHANCE_TITLES[c.id] ?? c.title, effect: c.id === 8 ? '국립생태원으로 가요.' : c.effect })),
};
