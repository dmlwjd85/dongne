import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, waterfront:['성동면','강경읍','부적면'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE, waterfront:['옥녀봉','강경젓갈시장'].includes(name)};
}

const titles: Record<number,string> = {
  1:'논산시청에서 여행을 시작해요!',
  2:'논산 딸기 많이 따기 대회에서 우승했어요!',
  3:'양촌 곶감이 쫀득하게 말랐어요!',
  4:'논산 명소를 골라 떠나요!',
  5:'논산딸기축제 무대에 올랐어요!',
  8:'백제군사박물관으로 계백 장군을 만나러 가요!',
  9:'탑정호에 물안개가 자욱해요',
  10:'돈암서원에 책을 두고 왔어요',
  13:'출렁다리 구경하다 버스를 놓쳤어요',
  15:'대둔산 바위 계단이 너무 가팔라요',
};

export const nonsan: RegionPack = {
  market, id:'nonsan', name:'논산편', nickname:'논산의 마블', winGroups:2,
  groups:[
    {name:'강경·금강',color:'#e3a272'},
    {name:'연산·양촌',color:'#80bed4'},
    {name:'노성·상월',color:'#a6c982'},
    {name:'연무·탑정호',color:'#d6bd61'},
    {name:'논산 시내',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(논산시청)'},
    land('성동면',0,'금강과 논산천이 만나는 들이에요. 물이 넉넉해 벼와 딸기가 잘 자라요.'),
    {kind:'chance',name:'찬스'},
    land('채운면',0,'무지개처럼 둥근 옛 돌다리, 미내다리가 있는 마을이에요. 강경으로 가는 사람들이 건너던 다리예요.'),
    land('강경읍',0,'금강 뱃길로 번성한 옛 포구예요. 조선 때는 전국에서 이름난 큰 시장이 섰어요.'),
    spot('명재고택','조선의 학자 윤증을 위해 지은 기와집이에요. 마당에 줄지어 선 수백 개의 장독을 찾아봐요.',true),
    land('양촌면',1,'가을이면 처마마다 주황색 감이 주렁주렁 매달려요. 바람에 말려 쫀득한 곶감을 만들어요.'),
    spot('쌍계사','대웅전 문살에 새긴 꽃무늬가 아름다운 절이에요. 문마다 어떤 꽃이 피었는지 살펴봐요.',true),
    land('벌곡면',1,'대둔산 골짜기 마을이에요. 맑은 냇물이 흐르고 여름이면 계곡으로 물놀이를 와요.'),
    {kind:'island',name:'무인도(탑정호)'},
    spot('대둔산','바위 봉우리가 병풍처럼 늘어선 산이에요. 논산 쪽 수락계곡에는 시원한 폭포가 있어요.',false),
    land('연산면',1,'대추가 많이 나는 고장이에요. 옛 증기기관차에 물을 넣던 돌탑이 기차역에 남아 있어요.'),
    spot('개태사','고려를 세운 왕건이 936년에 지은 절이에요. 나란히 선 돌부처 셋과 아주 큰 무쇠솥을 찾아봐요.',true),
    spot('돈암서원','조선 시대의 학교예요. 2019년에 다른 서원 여덟 곳과 함께 세계유산이 되었어요.',true),
    spot('옥녀봉','금강과 강경이 한눈에 보이는 언덕이에요. 커다란 느티나무와 불을 피우던 봉수대가 있어요.',false),
    {kind:'chance',name:'찬스'},
    land('광석면',2,'논산에서 손꼽히게 넓은 들이에요. 겨울이면 비닐집 안에서 빨간 딸기가 익어요.'),
    land('상월면',2,'계룡산 남쪽 자락의 마을이에요. 붉은 흙에서 자란 달콤한 고구마가 유명해요.'),
    {kind:'festival',name:'축제(논산딸기축제)'},
    spot('강경젓갈시장','전국에서 손꼽히게 큰 젓갈 시장이에요. 항아리마다 가득 담긴 젓갈과 커다란 새우를 찾아봐요.',false),
    land('노성면',2,'노성산 아래 선비 마을이에요. 오래된 기와집과 향교가 남아 있어 옛 고을 냄새가 나요.'),
    land('은진면',3,'은진미륵이라는 이름이 이 고을에서 왔어요. 딸기와 배를 기르는 낮은 언덕이 이어져요.'),
    spot('강경근대거리','백여 년 전에 지은 붉은 벽돌 은행과 가게가 남아 있어요. 두 바퀴 달린 인력거를 찾아봐요.',true),
    {kind:'chance',name:'찬스'},
    land('부적면',3,'탑정호가 있는 마을이에요. 해 질 무렵 호수가 붉게 물들어요. 이웃 가야곡면도 함께 담았어요.'),
    spot('백제군사박물관','백제의 계백 장군을 만나는 박물관이에요. 말을 탄 장군과 돌을 쏘던 투석기를 찾아봐요.',true),
    land('연무읍',3,'군인이 되려는 사람들이 훈련을 받는 큰 훈련소가 있어요. 입영하는 날에는 온 가족이 모여요.'),
    {kind:'travel',name:'여행(논산역)'},
    spot('선샤인랜드','백여 년 전과 1950년대 거리를 꾸며 놓은 촬영장이에요. 땡땡 소리를 내며 달리는 전차를 찾아봐요.',false),
    land('부창동',4,'논산천 옆의 시내 동네예요. 강산동과 대교동, 등화동 이야기를 함께 담았어요.'),
    {kind:'tax',name:'세금'},
    land('취암동',4,'버스 터미널과 가게가 모인 논산의 번화가예요. 화지동과 반월동, 관촉동도 함께 담았어요.'),
    spot('화지중앙시장','1971년에 문을 연 큰 시장이에요. 3일과 8일에 장이 서요. 산처럼 큰 딸기를 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('내동',4,'논산시청이 있는 새 동네예요. 큰 아파트 단지와 공원이 모여 있어요.'),
    spot('관촉사','우리나라에서 가장 큰 돌부처로 알려진 은진미륵이 있어요. 머리에 쓴 두 겹의 네모난 관을 찾아봐요.',true),
  ], stages),
  chanceMoveTo:{8:25},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'백제군사박물관으로 가요.':c.effect})),
};
