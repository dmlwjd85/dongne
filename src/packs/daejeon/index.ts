import market from './market.json';
import stages from './stages.json';
import { inflate, roundMan } from '../../engine/money';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

/** 땅값이 비싼 만큼 처음 돈과 월급, 명소 값도 커진다 (docs/regional-market.md) */
const inflation = 2;

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  // 내륙의 거북선 보호 구역은 대청호와 금강·갑천 연안에 둔다.
  return { kind: 'land', name, group, price: market[name].price * MAN, intro,
    waterfront: ['대청동','신탄진동','구즉동'].includes(name) };
}
function spot(name: string, intro: string, historic = false): PackTile {
  return { kind: 'spot', name, price:roundMan(SPOT_PRICE * inflation), intro, historic, waterfront: ['대청댐','엑스포다리'].includes(name) };
}

const titles: Record<number, string> = {
  1: '대전시청으로 돌아가요!', 2: '대청호 벚꽃 사진전에서 입상했어요!', 3: '산내 포도 풍년!',
  4: '대전 명소 여행을 떠나요!', 5: '대전 0시 축제 퍼레이드에 뽑혔어요!',
  8: '갑천을 건너 엑스포다리로!', 9: '대청호에 물안개가 꼈어요',
  10: '계족산에서 벗어 둔 신발을 찾으러 가요', 13: '대청호 산책길에서 길을 잃었어요',
  15: '빵 봉투가 무거워서 천천히 걸어요',
};

export const daejeon: RegionPack = {
  market,
  inflation,
  id: 'daejeon', name: '대전편', nickname: '대전의 마블', winGroups: 2,
  groups: [
    { name: '중구', color: '#e69183' }, { name: '대덕구', color: '#dbac72' },
    { name: '유성구', color: '#98c17e' }, { name: '동구', color: '#77c5d4' },
    { name: '서구', color: '#92afe4' },
  ],
  tiles: staged([
    { kind: 'start', name: '출발(대전시청)' },
    land('산성동', 0, '유등천 상류의 뿌리공원에 가면 여러 성씨의 유래를 새긴 조각을 만날 수 있어요.'),
    { kind: 'chance', name: '찬스' },
    land('문화동', 0, '보문산 자락의 한밭도서관에서 대전의 옛이야기가 담긴 책을 펼쳐 봐요.'),
    land('은행동', 0, '대전천 옆 으능정이거리를 걸어 봐요. 고개를 들면 하늘을 덮은 커다란 영상 화면이 보여요.'),
    spot('대청댐', '금강을 막아 대청호를 만든 댐이에요. 물문화관에서 수돗물이 우리 집까지 오는 길을 따라가 봐요.'),
    land('신탄진동', 1, '금강을 건너면 충북 청주시예요. 신탄진역에서 북쪽으로 가는 기차는 금강을 건너요.'),
    spot('계족산 황톳길', '장동산림욕장에 들어서면 숲 사이로 붉은 길이 이어져요. 맨발로 걸으면 발바닥에 흙이 보드랍게 닿아요.'),
    land('회덕동', 1, '옛 회덕 고을의 흔적이 남아 있어요. 회덕향교의 기와지붕을 찾아봐요.'),
    { kind: 'island', name: '무인도(대청호)' },
    spot('동춘당', '조선 시대 학자 송준길이 글을 읽고 제자를 가르치던 별당이에요. 마루와 온돌방을 나란히 두었어요.', true),
    land('송촌동', 1, '아파트 단지 사이에 동춘당공원이 있어요. 돌담 너머로 오래된 한옥이 보여요.'),
    spot('대전월드컵경기장', '2002년 월드컵에서 한국이 이탈리아를 꺾고 8강에 오른 곳이에요. 지붕을 잡아 주는 기둥을 세어 봐요.'),
    spot('엑스포다리', '갑천 위로 빨강과 파랑 두 아치가 솟아 있어요. 해가 지면 물에 비친 다리가 하나 더 생겨요.'),
    spot('유성온천', '다친 학이 따뜻한 샘물로 나았다는 이야기가 전해져요. 온천로에서 족욕을 즐겨 봐요.'),
    { kind: 'chance', name: '찬스' },
    land('구즉동', 2, '대전 북쪽 금강과 갑천이 만나는 고장이에요. 구즉의 별미는 도토리묵이에요.'),
    land('노은동', 2, '노은농수산물도매시장에는 이른 아침부터 과일과 채소를 실은 트럭이 모여요.'),
    { kind: 'festival', name: '축제(대전 0시 축제)' },
    spot('국립중앙과학관', '우주를 향해 솟은 로켓을 찾아봐요. 천체관에 들어가면 둥근 천장이 별이 가득한 밤하늘로 변해요.'),
    land('온천동', 2, '유성온천에서 갑천 쪽으로 걸으면 대학과 연구소가 모인 과학 도시를 만나요.'),
    land('대청동', 3, '신상동에서 회남면 쪽으로 난 길을 따라가면 벚꽃 가지 사이로 대청호가 보여요.'),
    spot('한빛탑', '1993년 대전엑스포를 기념하는 탑이에요. 우주선 모양 전망대에 오르면 갑천과 엑스포다리가 한눈에 들어와요.'),
    { kind: 'chance', name: '찬스' },
    land('용운동', 3, '대전대학교가 자리한 동네예요. 언덕 위 캠퍼스에서 시가지를 내려다봐요.'),
    spot('한밭수목원', '도심 한가운데 동원과 서원이 펼쳐져요. 유리 지붕 아래 열대식물원에서 맹그로브를 찾아봐요.'),
    land('산내동', 3, '식장산 자락의 포도밭에서 포도가 송이송이 익어 가요.'),
    { kind: 'travel', name: '여행(대전역)' },
    spot('대전오월드', '사파리 버스 창밖으로 호랑이를 찾아봐요. 플라워랜드에서는 철마다 꽃밭의 색이 바뀌어요.'),
    land('관저동', 4, '구봉산 아래 자리한 주거지예요. 능선을 따라 아홉 봉우리를 찾아봐요.'),
    { kind: 'tax', name: '세금' },
    land('둔산동', 4, '대전시청과 정부대전청사가 있어요. 보라매공원을 따라 두 곳을 이어 봐요.'),
    spot('옛 충남도청', '1932년 충남도청이 공주에서 대전으로 옮겨 왔어요. 지금은 이 건물 안에서 대전의 근현대사를 만나요.', true),
    { kind: 'chance', name: '찬스' },
    land('도마동', 4, '유등천 옆 도마큰시장에 들러 골목마다 어떤 먹거리가 있는지 살펴봐요.'),
    spot('성심당', '1956년 대전역 앞 찐빵집에서 시작했어요. 은행동 본점에서 튀김소보로를 반으로 갈라 봐요. 바삭한 껍질 속에 달콤한 팥이 가득해요.'),
  ], stages),
  chanceMoveTo: { 8: 13 },
  chance: dangjin.chance.map(c => ({ ...c, title: titles[c.id] ?? c.title,
    effect: c.id === 8 ? '엑스포다리로 가요.' : inflate(c.effect,inflation) })),
};
