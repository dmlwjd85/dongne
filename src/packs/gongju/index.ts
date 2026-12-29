import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, waterfront:['우성면','의당면','신관동'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE, waterfront:['정안천생태공원','고마나루'].includes(name)};
}

const titles: Record<number,string> = {
  1:'공주시청에서 여행을 시작해요!',
  2:'산성시장 군밤 대회에서 우승했어요!',
  3:'정안 알밤이 토실토실 여물었어요!',
  4:'공주 명소를 골라 떠나요!',
  5:'백제문화제 행렬에 뽑혔어요!',
  8:'박물관에서 진묘수를 만나러 가요!',
  9:'금강에 물안개가 자욱해요',
  10:'마곡사 나무다리에 모자를 두고 왔어요',
  13:'미르섬 꽃구경에 배를 놓쳤어요',
  15:'계룡산 돌계단이 너무 가팔라요',
};

export const gongju: RegionPack = {
  market, id:'gongju', name:'공주편', nickname:'공주의 마블', winGroups:2,
  groups:[
    {name:'남부 들녘',color:'#a6c982'},
    {name:'북부 정안천',color:'#80bed4'},
    {name:'유구·마곡',color:'#e3a272'},
    {name:'강남 옛 도심',color:'#d6bd61'},
    {name:'새 주거지',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(공주시청)'},
    land('탄천면',0,'공주의 남쪽 끝 들녘이에요. 논과 밭이 넓게 이어지고 금강 가까이에서 마을들이 농사를 지어요.'),
    {kind:'chance',name:'찬스'},
    land('이인면',0,'고속열차가 서는 공주역이 들판 한가운데에 있어요. 역에서 내려 공주 시내로 들어가는 길목이에요.'),
    land('계룡면',0,'계룡산 서쪽 자락의 마을이에요. 갑사로 가는 길이 여기서 시작돼요. 동쪽 반포면도 함께 담았어요.'),
    spot('갑사','백제 때 세운 절로 전해져요. 가을이면 단풍 든 길이 유명해요. 하늘로 곧게 솟은 쇠기둥도 찾아봐요.',true),
    land('정안면',1,'밤이 많이 나는 고장이에요. 가을이면 산비탈마다 가시 돋친 밤송이가 벌어지고 알밤이 떨어져요.'),
    spot('계룡산','능선이 닭의 볏을 쓴 용을 닮았다고 해서 계룡산이에요. 나란히 선 두 탑은 남매탑이라고 불러요.',false),
    land('우성면',1,'금강 북쪽의 너른 들이에요. 유구천과 금강이 만나는 곳에 논이 넓게 펼쳐져 있어요.'),
    {kind:'island',name:'무인도(미르섬)'},
    spot('정안천생태공원','여름이면 연못 가득 연꽃이 피어요. 옆에는 메타세쿼이아 192그루가 500미터쯤 나란히 서 있어요.',false),
    land('의당면',1,'정안천이 금강으로 흘러드는 마을이에요. 물길을 따라 만들어진 들이 많고 아파트 단지도 있어요.'),
    spot('유구색동수국정원','6월이면 유구천 옆 1킬로미터 꽃길에 수국 만 육천 그루가 피어요. 색색의 줄무늬 꽃밭을 찾아봐요.',false),
    spot('마곡사','물길이 태극 모양으로 절을 감싸고 흘러요. 마당의 오층석탑은 꼭대기에 청동 장식을 얹은 것이 특별해요.',true),
    spot('고마나루','고마는 곰의 옛말이에요. 솔숲에 곰 이야기가 전해져요. 금강 가에 앉은 돌곰을 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('신풍면',2,'공주 서쪽의 산골이에요. 산 사이로 유구천이 흐르고 물가를 따라 작은 논과 마을이 이어져요.'),
    land('사곡면',2,'태화산 아래 마을이에요. 마곡사로 들어가는 길이 냇물을 따라 구불구불 이어져요.'),
    {kind:'festival',name:'축제(백제문화제)'},
    spot('공산성','백제가 도읍을 웅진으로 옮기고 왕이 살던 성이에요. 서쪽 문 금서루에서 성벽이 어디로 이어지는지 따라가 봐요.',true),
    land('유구읍',2,'옷감을 짜던 공장이 많아 직물로 이름난 고장이에요. 옛 이야기는 섬유역사전시관에서 만나요.'),
    land('옥룡동',3,'공산성 동쪽 금강 가의 동네예요. 강을 건너는 다리와 오래된 골목이 있어요.'),
    spot('국립공주박물관','무령왕릉에서 나온 보물이 모여 있어요. 머리에 쇠뿔을 단 통통한 돌짐승 진묘수를 찾아봐요.',true),
    {kind:'chance',name:'찬스'},
    land('웅진동',3,'웅진은 공주의 백제 때 이름이에요. 무령왕릉과 박물관, 고마나루가 이 동네에 모여 있어요.'),
    spot('산성시장','1937년에 문을 연 전통시장이에요. 공주에서 많이 나는 알밤으로 만든 간식을 골라 봐요.',false),
    land('중학동',3,'봉황산 아래 옛 도심이에요. 제민천을 따라 오래된 학교와 작은 가게, 책방이 이어져요.'),
    {kind:'travel',name:'여행(공주역)'},
    spot('우금치전적지','1894년 동학농민군이 일본군에 맞서 싸운 고개예요. 백성을 위한 세상을 바라며 이 언덕을 올랐어요.',true),
    land('신관동',4,'금강 북쪽의 새 시가지예요. 공주대학교와 강변 공원이 있어 자전거 타는 사람이 많아요.'),
    {kind:'tax',name:'세금'},
    land('금학동',4,'산에 둘러싸인 조용한 동네예요. 옛 수원지에는 숲길이 있는 생태공원이 생겼어요.'),
    spot('석장리박물관','1964년부터 땅을 파서 구석기 사람들의 흔적을 찾은 곳이에요. 막집 옆의 커다란 주먹도끼를 찾아봐요.',true),
    {kind:'chance',name:'찬스'},
    land('월송동',4,'새 아파트가 들어선 동네예요. 금강을 따라가면 구석기 유적이 있는 석장리동이 나와요.'),
    spot('무령왕릉','1971년에 우연히 찾은 백제 무령왕의 무덤이에요. 무늬를 새긴 벽돌을 둥글게 쌓아 방을 만들었어요.',true),
  ], stages),
  chanceMoveTo:{8:22},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'국립공주박물관으로 가요.':c.effect})),
};
