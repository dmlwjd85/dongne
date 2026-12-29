import market from './market.json';
import stages from './stages.json';
import { inflate, roundMan } from '../../engine/money';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

/** 땅값이 비싼 만큼 처음 돈과 월급, 명소 값도 커진다 (docs/regional-market.md) */
const inflation = 1.4;

function land(name: keyof typeof market, group: number, intro:string, sea=false):PackTile {
  return {kind:'land', name, group, price: market[name].price * MAN, intro, sea};
}
function spot(name:string, intro:string, options:{historic?:boolean;sea?:boolean}={}):PackTile {
  return {kind:'spot', name, price:roundMan(SPOT_PRICE * inflation), intro, ...options};
}
const titles:Record<number,string> = {
  1:'평택역에서 첫차를 탔어요!', 2:'평택농악 공연 대성공!', 3:'슈퍼오닝 쌀 풍년!',
  4:'평택 시티투어 출발', 5:'배꽃 축제에 초대해요!', 8:'농업생태원 봄나들이',
  9:'서해대교에 안개', 10:'진위천에서 신발이 젖었어요', 13:'호수에서 길을 잃었어요',
  15:'통복시장에서 매운 떡볶이를 먹었어요',
};
export const pyeongtaek:RegionPack = {
  market,
  inflation,
  id:'pyeongtaek',name:'평택편',nickname:'평택의 마블',winGroups:2,
  groups:[
    {name:'서부 들녘',color:'#e3be72'}, {name:'서해안',color:'#78c8db'},
    {name:'진위천',color:'#91c778'}, {name:'송탄',color:'#d79179'},
    {name:'도심',color:'#8ca4e3'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(평택시청)'},
    land('오성면',0,'안성천을 따라 자전거길이 나 있고, 들녘에서는 벼를 길러요.'),
    {kind:'chance',name:'찬스'},
    land('청북읍',0,'넓은 논과 새로 들어선 아파트 단지를 함께 볼 수 있는 곳이에요.'),
    land('팽성읍',0,'조선 시대 고을을 찾은 관리들이 머물던 팽성읍 객사가 남아 있어요.'),
    spot('평택항','자동차와 컨테이너를 실은 배가 서해를 건너 세계 여러 나라로 떠나요.',{sea:true}),
    land('현덕면',1,'아산만을 바라보는 고장으로, 권관리에는 평택호관광단지가 있어요.',true),
    spot('평택호관광단지','아산만방조제를 쌓아 생긴 평택호를 따라 물가 산책길이 이어져요.',{sea:true}),
    land('포승읍',1,'서해대교를 건너 당진과 이어져요. 평택항 부두에서 큰 배들이 오가요.',true),
    {kind:'island',name:'무인도(평택호)'},
    spot('한국소리터','평택호 옆에서 평택농악과 우리 전통 음악을 만날 수 있는 공연장이에요.'),
    land('안중읍',1,'서평택의 교통 중심지로, 서해선 열차가 서는 안중역이 있어요.'),
    spot('평택호예술관','유리로 만든 피라미드 모양이 눈에 띄어요. 호숫가에서 미술 작품도 감상해 봐요.'),
    spot('농업생태원','봄에는 튤립이 피고, 농작물이 자라는 모습도 살펴볼 수 있어요.'),
    spot('소풍정원','진위천 물가의 작은 섬들을 산책로로 이은 정원이에요.'),
    {kind:'chance',name:'찬스'},
    land('서탄면',2,'진위천이 흐르는 북쪽 고장으로, 옛 초등학교가 문화 공간으로 변신했어요.'),
    land('진위면',2,'옛 진위 고을의 중심이에요. 향교와 진위천 유원지를 만날 수 있어요.'),
    {kind:'festival',name:'축제(평택농악)'},
    spot('웃다리문화촌','문을 닫은 금각초등학교에 전시와 예술 체험을 즐기는 공간을 만들었어요.'),
    land('고덕면',2,'진위천을 끼고 있는 고장으로, 궁리에 소풍정원이 있어요.'),
    land('송북동',3,'평택 북쪽의 동네로, 부락산을 따라 숲길을 걸을 수 있어요.'),
    spot('진위천유원지','강바람을 맞으며 레일바이크를 타고 물가에서 캠핑도 즐겨요.'),
    {kind:'chance',name:'찬스'},
    land('서정동',3,'송탄출장소와 전통시장이 있는 평택 북부의 번화한 동네예요.'),
    spot('진위향교','유생들이 글을 배우고 공자를 비롯한 옛 성현에게 제사를 지내던 곳이에요.',{historic:true}),
    land('신장동',3,'여러 나라의 음식과 간판을 볼 수 있는 국제적인 거리로 유명해요.'),
    {kind:'travel',name:'여행(평택지제역)'},
    spot('신장쇼핑몰','송탄관광특구의 거리예요. 골목마다 여러 나라의 음식과 문화를 만나요.'),
    land('세교동',4,'평택지제역에서 수도권 전철과 고속 열차를 갈아탈 수 있어요.'),
    {kind:'tax',name:'세금'},
    land('비전동',4,'시청과 도서관, 공원을 만날 수 있는 평택 남부의 동네예요.'),
    spot('통복시장','과일과 채소, 간식이 가득한 평택의 대표적인 전통시장이에요.'),
    {kind:'chance',name:'찬스'},
    land('고덕동',4,'고덕국제신도시와 대규모 반도체 생산 시설이 자리 잡은 곳이에요.'),
    spot('배다리생태공원','저수지 둘레를 걸으며 물새를 관찰하고 배다리도서관에서 책을 읽어요.'),
  ], stages),
  chanceMoveTo:{8:13},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'농업생태원으로 가요.':inflate(c.effect,inflation)})),
};
