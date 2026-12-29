import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { RegionPack } from '../types';
import { staged } from '../stages';

/**
 * 당진 지역팩. 칸 배치·색 묶음·찬스 문구는 기존 기획안에 당진제철소를 더한 36칸 구성.
 * 소개글(intro)은 당진시청 누리집·당진시 문화관광·문화유산포털·디지털당진문화대전 등으로 사실을 확인했다. 칸마다 출처는 docs/소개글-출처.md 에 있다(2026-12-10 다시 확인).
 */
export const dangjin: RegionPack = {
  market,
  id: 'dangjin',
  name: '당진편',
  nickname: '당진의 마블',
  art: { map: 'packs/dangjin/map.webp', frame: 'packs/dangjin/frame.webp', board: 'packs/dangjin/board.webp' },
  groups: [
    { name: '대호지·정미', color: '#c79a6b' },
    { name: '우강·순성', color: '#79c6ea' },
    { name: '면천·고대', color: '#f09ac4' },
    { name: '송산·석문', color: '#f5a35a' },
    { name: '합덕·신평', color: '#ea6f62' },
    { name: '송악·당진3동', color: '#f3d34a' },
    { name: '당진1·2동', color: '#7f9ff0' },
  ],
  tiles: staged([
    // 1변
    { kind: 'start', name: '출발' },
    { kind: 'land', name: '정미면', price: market.정미면.price * MAN, group: 0, intro: '옛 천의장터가 있던 곳으로, 대호지와 함께 만세 운동이 펼쳐졌어요.' },
    { kind: 'spot', name: '안국사지', price: SPOT_PRICE, historic: true, intro: '고려 시대에 세운 것으로 보는 절이 있던 자리로, 키가 5미터쯤 되는 큰 돌부처님이 서 있어요.' },
    { kind: 'land', name: '대호지면', price: market.대호지면.price * MAN, group: 0, intro: '1919년 4월, 대호지 사람들이 천의장터까지 걸어가 독립 만세를 외쳤어요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '우강면', price: market.우강면.price * MAN, group: 1, intro: '소나무가 우거진 마을로, 한국 첫 신부 김대건 신부가 태어난 곳이에요.' },
    { kind: 'spot', name: '솔뫼성지', price: SPOT_PRICE, historic: true, intro: '우리나라 첫 천주교 신부인 김대건 신부가 태어난 곳이에요.' },
    { kind: 'land', name: '순성면', price: market.순성면.price * MAN, group: 1, intro: '봄이면 매화가 피고, 매실이 많이 나는 마을이에요.' },
    { kind: 'spot', name: '아미미술관', price: SPOT_PRICE, intro: '문을 닫은 유동초등학교를 고쳐 만든 미술관으로, 하얀 벽을 담쟁이덩굴이 덮고 있어요.' },
    // 2변
    { kind: 'island', name: '무인도(난지도)' },
    { kind: 'land', name: '면천면', price: market.면천면.price * MAN, group: 2, intro: '진달래꽃으로 빚는 전통술 면천두견주로 이름난 마을이에요.' },
    { kind: 'spot', name: '면천읍성', price: SPOT_PRICE, historic: true, intro: '1439년 세종 때 마을을 지키려고 평지에 쌓은 성이에요.' },
    { kind: 'land', name: '고대면', price: market.고대면.price * MAN, group: 2, intro: '다양한 체험과 여행, 낭만을 즐길 수 있는 마을이에요.' },
    { kind: 'spot', name: '당진제철소', price: SPOT_PRICE, intro: '송산면 바닷가에 있는 제철소예요. 배로 들여온 철광석을 고로에서 녹여 쇳물을 만들어요.' },
    { kind: 'land', name: '송산면', price: market.송산면.price * MAN, group: 3, intro: '아름다운 바닷가와 철강 회사들이 모인 철강 산업 단지가 있는 마을이에요.' },
    { kind: 'spot', name: '장고항', sea: true, price: SPOT_PRICE, intro: '봄마다 실치 축제가 열리고, 바닷가에 촛대처럼 솟은 바위가 있어요.' },
    { kind: 'land', name: '석문면', price: market.석문면.price * MAN, group: 3, intro: '해가 뜨고 지는 모습이 아름다운 마을로, 왜목마을과 장고항이 있어요.' },
    { kind: 'spot', name: '왜목마을', sea: true, price: SPOT_PRICE, intro: '한곳에서 일출과 일몰, 달이 뜨는 모습까지 볼 수 있는 바닷가 마을이에요.' },
    // 3변
    { kind: 'festival', name: '축제(기지시줄다리기)' },
    { kind: 'land', name: '합덕읍', price: market.합덕읍.price * MAN, group: 4, intro: '충청남도에서 가장 오래된 성당 가운데 하나인 합덕성당과 합덕수리민속박물관이 있어요.' },
    { kind: 'spot', name: '신리성지', price: SPOT_PRICE, historic: true, intro: '천주교 박해 때 신자들이 가장 크게 모여 살았던 마을로, 다블뤼 주교가 머문 집이 남아 있어요.' },
    { kind: 'spot', name: '합덕제', price: SPOT_PRICE, historic: true, intro: '견훤이 쌓았다고 전해지는 아주 오래된 둑으로, 연꽃이 피는 생태 공간이에요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '신평면', price: market.신평면.price * MAN, group: 4, intro: '삽교호 방조제와 함상공원이 있는 마을이에요.' },
    { kind: 'spot', name: '삽교호', sea: true, price: SPOT_PRICE, intro: '1979년 바닷물을 막아 만든 인공 호수로, 퇴역한 군함을 둘러보는 함상공원이 있어요.' },
    { kind: 'land', name: '송악읍', price: market.송악읍.price * MAN, group: 5, intro: '기지시줄다리기가 열리고, 밤 풍경이 아름다운 서해대교가 있는 곳이에요.' },
    { kind: 'spot', name: '한진포구', sea: true, price: SPOT_PRICE, intro: '바지락이 맛있기로 이름난 송악읍의 작은 포구로, 서해대교가 한눈에 보여요.' },
    // 4변
    { kind: 'travel', name: '여행' },
    { kind: 'spot', name: '필경사', price: SPOT_PRICE, historic: true, intro: '소설 「상록수」를 쓴 심훈 선생님이 살며 글을 쓴 집이에요.' },
    { kind: 'land', name: '당진3동', price: market.당진3동.price * MAN, group: 5, intro: '우두동·원당동·시곡동, 세 동네가 모인 시내 동이에요.' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '당진2동', price: market.당진2동.price * MAN, group: 6, intro: '채운동·대덕동·행정동 등 여섯 동네가 모인, 세 동 가운데 가장 넓은 동이에요.' },
    { kind: 'tax', name: '세금' },
    { kind: 'chance', name: '찬스' },
    { kind: 'land', name: '당진1동', price: market.당진1동.price * MAN, group: 6, intro: '읍내동과 수청동이 모인 동이고, 당진시청이 수청동에 있어요.' },
    { kind: 'spot', name: '삼선산수목원', price: SPOT_PRICE, intro: '고대면에 있는 수목원으로, 귀한 식물 77종과 숲 위를 걷는 출렁다리 숲하늘길이 있어요.' },
  ], stages),
  chanceMoveTo: { 8: 24 },
  chance: [
    { id: 1, good: true, title: '왜목마을에서 해돋이를 봤어요!', effect: '출발칸으로 가서 월급을 두 배 받아요.' },
    { id: 2, good: true, title: '장고항 실치축제 대박!', effect: '은행에서 10만 원을 받아요.' },
    { id: 3, good: true, title: '해나루쌀 풍년!', effect: '다른 사람에게 3만 원씩 받아요.' },
    { id: 4, good: true, title: '솔뫼성지 순례길 걷기', effect: '원하는 명소로 가요.' },
    { id: 5, good: true, title: '기지시줄다리기 우승!', effect: '내 땅 하나에 축제를 열어요.' },
    { id: 6, good: true, title: '무인도 탈출권', effect: '갖고 있다가 무인도에서 써요.' },
    { id: 7, good: true, title: '통행료 반값 쿠폰', effect: '갖고 있다가 다음 통행료를 낼 때 한 번 써요.' },
    { id: 8, good: true, title: '삽교호 함상공원 견학', effect: '삽교호로 가요.' },
    { id: 9, good: false, title: '서해대교에 안개', effect: '한 차례 쉬어요.' },
    { id: 10, good: false, title: '갯벌에 신발이 빠졌어요', effect: '뒤로 3칸 가요.' },
    { id: 11, good: false, title: '태풍', effect: '내 건물 하나가 한 단계 낮아져요(신도시는 안전).' },
    { id: 12, good: false, title: '과속 벌금', effect: '5만 원을 내요.' },
    { id: 13, good: false, title: '난지도행 배를 잘못 탔어요', effect: '무인도로 가요.' },
    { id: 14, good: false, title: '건물 수리비', effect: '한옥 5만, 아파트 10만, 신도시 15만 원씩 내요.' },
    { id: 15, good: false, title: '꽈리고추가 너무 매워요', effect: '다음 차례에는 주사위 1개만 굴려요.' },
    { id: 16, good: false, title: '길을 잃었어요', effect: '출발칸 반대편(축제칸)으로 가요. 월급·축제·세금 모은 돈은 없어요.' },
  ],
};
