import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string, sea = false): PackTile {
  return { kind: 'land', name, group, price: market[name].price * MAN, intro, sea };
}
function spot(name: string, intro: string, options: { historic?: boolean; sea?: boolean } = {}): PackTile {
  return { kind: 'spot', name, price: SPOT_PRICE, intro, ...options };
}

const titles: Record<number, string> = {
  1: '서산시청으로 돌아가요!', 2: '천수만 철새 사진전에서 입상했어요!', 3: '서산 육쪽마늘 풍년!',
  4: '서산 명소 여행을 떠나요!', 5: '팔봉산 감자 캐기 대회 우승!', 8: '해미읍성 진남문을 지나가요',
  9: '삼길포항에 안개가 꼈어요', 10: '가로림만 갯벌에 신발이 빠졌어요',
  13: '가로림만에서 물때를 놓쳤어요', 15: '서산동부시장에서 어리굴젓을 너무 많이 먹었어요',
};

export const seosan: RegionPack = {
  market,
  id: 'seosan', name: '서산편', nickname: '서산의 마블', winGroups: 2,
  groups: [
    { name: '천수만', color: '#e3be72' }, { name: '가로림만', color: '#82c8d2' },
    { name: '가야산 자락', color: '#91c778' }, { name: '동쪽 길', color: '#d79179' },
    { name: '서산 도심', color: '#8ca4e3' },
  ],
  tiles: staged([
    { kind: 'start', name: '출발(서산시청)' },
    land('고북면', 0, '가을이면 국화 향기가 퍼지는 고장이에요. 황토밭에서는 고구마도 길러요.'),
    { kind: 'chance', name: '찬스' },
    land('인지면', 0, '서산 시내에서 부석면으로 가는 길에 만나는 고장이에요. 들판 사이로 마을이 이어져요.'),
    land('부석면', 0, '천수만을 막은 방조제와 간척지에 넓은 논이 펼쳐져요.', true),
    spot('황금산', '산길을 넘어 몽돌해변에 가면 코끼리가 바다에 코를 담근 듯한 바위가 보여요.', {sea:true}),
    land('팔봉면', 1, '여덟 봉우리가 솟은 팔봉산 기슭에서 감자를 캐요.', true),
    spot('삼길포항', '대호방조제 서쪽 끝 항구예요. 방파제의 빨간 등대와 오가는 어선을 찾아봐요.', {sea:true}),
    land('지곡면', 1, '가로림만 안쪽의 잔잔한 바닷길을 따라 중왕리 어촌을 찾아가요.', true),
    { kind: 'island', name: '무인도(가로림만)' },
    spot('팔봉산', '바위 봉우리 여덟 개가 줄을 이어요. 산 위에서 가로림만의 갯벌과 섬들을 내려다봐요.'),
    land('대산읍', 1, '서산 북쪽 바닷가에 큰 항구와 석유화학단지가 있어요.', true),
    spot('간월암', '밀물에는 섬이 되고 썰물에는 걸어갈 길이 열리는 바위 위 작은 암자예요.', {historic:true,sea:true}),
    spot('해미읍성', '조선 시대 충청도의 군사 거점이었어요. 남문인 진남문을 지나 돌로 쌓은 성벽을 따라가 봐요.', {historic:true}),
    spot('서산버드랜드', '새를 닮은 철새전시관과 둥지 모양 전망대가 있어요. 천수만에 날아오는 철새를 관찰해요.', {sea:true}),
    { kind: 'chance', name: '찬스' },
    land('운산면', 2, '푸른 목초지와 벚꽃길 뒤로 가야산 자락의 옛 절터와 석불이 숨어 있어요.'),
    land('해미면', 2, '해미읍성 돌담을 따라 걷다가 해미천 양쪽에 핀 벚꽃을 구경해요.'),
    { kind:'festival', name:'축제(서산국화축제)' },
    spot('마애여래삼존상', '운산면 용현리 바위에 새긴 백제의 불상이에요. 빛에 따라 달라지는 ‘백제의 미소’를 만나 봐요.', {historic:true}),
    land('음암면', 2, '유계리에서 조선 시대에 지은 서산 김기현 고택을 만나요.'),
    land('성연면', 3, '서산테크노밸리에 공장과 주거지가 함께 들어섰어요.'),
    spot('개심사', '가야산 자락의 산사예요. 연못 위 외나무다리를 건너 휘어진 나무 기둥과 겹벚꽃을 찾아봐요.', {historic:true}),
    { kind: 'chance', name: '찬스' },
    land('동문1동', 3, '서산 도심 북동쪽에 자리해요. 오래된 마을과 새 아파트가 나란히 있어요.'),
    spot('보원사지', '용현계곡의 옛 절터예요. 오층석탑과 깃발을 세우던 두 개의 돌기둥이 남아 있어요.', {historic:true}),
    land('수석동', 3, '시내에서 해미로 가는 길목이에요. 들판과 산업단지가 이웃해요.'),
    { kind:'travel', name:'여행(대산항)' },
    spot('서산한우목장', '운산면의 굽이치는 초원에서 한우를 연구해요. 목장 밖 길에서 풍경을 감상해요.'),
    land('동문2동', 4, '서산공용버스터미널과 동부시장이 가까운 도심의 번화가예요.'),
    { kind:'tax', name:'세금' },
    land('부춘동', 4, '부춘산 아래 서산시청과 옛 관아의 누각인 관아문이 있어요.'),
    spot('유기방가옥', '여미리의 소나무 숲을 등진 한옥이에요. 봄이면 집 둘레가 노란 수선화로 물들어요.', {historic:true}),
    { kind: 'chance', name: '찬스' },
    land('석남동', 4, '서산 도심 남쪽, 석림동과 예천동 일대에 아파트와 상가가 모여 있어요.'),
    spot('서산동부시장', '서해에서 잡은 싱싱한 해산물과 서산의 먹거리인 어리굴젓을 만나는 전통시장이에요.'),
  ], stages),
  chanceMoveTo: { 8: 13 },
  chance: dangjin.chance.map(c => ({ ...c, title: titles[c.id] ?? c.title, effect: c.id === 8 ? '해미읍성으로 가요.' : c.effect })),
};
