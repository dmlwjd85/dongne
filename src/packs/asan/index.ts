import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, waterfront:['선장면','인주면','염치읍','방축동'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE, waterfront:['곡교천 은행나무길'].includes(name)};
}

const titles: Record<number,string> = {
  1:'아산시청에서 여행을 시작해요!',
  2:'외암마을 연날리기에서 우승했어요!',
  3:'둔포 배가 주렁주렁 열렸어요!',
  4:'아산 명소를 골라 떠나요!',
  5:'이순신축제 거북선 행렬에 뽑혔어요!',
  8:'현충사로 장군을 만나러 가요!',
  9:'신정호에 물안개가 자욱해요',
  10:'온양온천에 수건을 두고 왔어요',
  13:'돌담길 구경하다 버스를 놓쳤어요',
  15:'영인산 성벽 길이 너무 가팔라요',
};

export const asan: RegionPack = {
  market, id:'asan', name:'아산편', nickname:'아산의 마블', winGroups:2,
  groups:[
    {name:'송악·영인',color:'#a6c982'},
    {name:'북부 아산만',color:'#80bed4'},
    {name:'서부 들녘',color:'#e3a272'},
    {name:'온양 시내',color:'#d6bd61'},
    {name:'신도시',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(아산시청)'},
    land('선장면',0,'삽교천 가의 너른 들녘이에요. 옛날에는 배가 드나들던 포구가 있었고 지금은 논이 넓게 펼쳐져요.'),
    {kind:'chance',name:'찬스'},
    land('송악면',0,'광덕산 아래 산골이에요. 맑은 계곡과 저수지가 있고 돌담 마을 외암리가 여기에 있어요.'),
    land('영인면',0,'영인산 북쪽 마을이에요. 옛 아산 고을의 관아가 있던 곳이라 오래된 문루가 남아 있어요.'),
    spot('영인산','산성이 있는 산이에요. 능선을 따라 돌로 쌓은 옛 성벽이 남아 있고 봄이면 꽃이 산을 물들여요.',true),
    land('인주면',1,'바다를 막아 만든 넓은 들과 자동차 공장이 있어요. 아산만 바닷바람이 불어와요.'),
    spot('공세리성당','붉은 벽돌로 지은 뾰족한 성당이에요. 오래된 느티나무들이 성당을 둘러싸고 있어요.',true),
    land('음봉면',1,'이순신 장군의 묘소가 있는 고장이에요. 낮은 산 사이로 새 아파트와 공장이 들어서고 있어요.'),
    {kind:'island',name:'무인도(신정호)'},
    spot('천년의 숲길','봉곡사로 가는 소나무 숲길이에요. 구불구불 굽은 소나무가 길 양쪽에서 지붕처럼 하늘을 덮어요.',false),
    land('둔포면',1,'달고 물 많은 배가 자라는 고장이에요. 봄이면 과수원마다 하얀 배꽃이 피어요.'),
    spot('현충사','이순신 장군을 기리는 사당이에요. 붉은 홍살문을 지나 계단을 오르면 장군의 사당이 나와요.',true),
    spot('곡교천 은행나무길','냇물 옆으로 은행나무가 길게 줄지어 서 있어요. 가을이면 노란 잎이 길을 폭신하게 덮어요.',false),
    spot('세계꽃식물원','한겨울에도 꽃을 볼 수 있는 커다란 유리 온실이에요. 사람보다 큰 꽃을 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('염치읍',2,'곡교천이 흐르는 마을이에요. 현충사와 은행나무길이 가까워 봄가을에 나들이하기 좋아요.'),
    land('신창면',2,'대학교가 있어 젊은 사람이 많은 동네예요. 전철 1호선의 끝 역인 신창역도 여기에 있어요.'),
    {kind:'festival',name:'축제(성웅 이순신축제)'},
    spot('온양 오일장','닷새마다 장이 서는 날이면 골목이 북적여요. 뻥 소리와 함께 하얀 김이 나는 기계를 찾아봐요.',false),
    land('도고면',2,'유황 냄새가 나는 도고온천이 있어요. 기차가 다니던 옛 철길에서는 레일바이크를 타요.'),
    land('방축동',3,'신정호가 있는 동네예요. 호수를 한 바퀴 도는 길을 따라 카페와 정원이 이어져요.'),
    spot('온양민속박물관','옛사람들이 쓰던 물건을 모은 박물관이에요. 뜰에서 웃고 있는 장승과 둥근 연자방아를 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('온양2동',3,'오래된 가게와 새 아파트가 어울린 온양 시내예요. 이웃 온양3동과 5동도 함께 담았어요.'),
    spot('온양온천','조선의 임금님들이 쉬러 오던 온천이에요. 따뜻한 물에 몸을 담근 임금님을 찾아봐요.',true),
    land('온양6동',3,'온양향교와 옛 관아 문이 남아 있는 옛 고을 자리예요. 풍기동과 좌부동에는 새 아파트가 많아요.'),
    {kind:'travel',name:'여행(천안아산역)'},
    spot('맹씨행단','우리나라에서 아주 오래된 살림집이에요. 마당에는 커다란 은행나무 두 그루가 서 있어요.',true),
    land('온양1동',4,'온양온천역 앞의 중심가예요. 온천과 시장, 오래된 가게가 모여 늘 사람이 많아요.'),
    {kind:'tax',name:'세금'},
    land('배방읍',4,'고속열차가 서는 천안아산역이 있어요. 새 아파트가 많고 아산에서 사람이 많이 사는 곳이에요.'),
    spot('지중해마을','하얀 벽과 파란 둥근 지붕이 바다 건너 마을을 닮았어요. 골목에서 낮잠 자는 고양이를 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('탕정면',4,'화면을 만드는 큰 공장이 있는 신도시예요. 새 학교와 공원이 생기고 젊은 가족이 많이 살아요.'),
    spot('외암민속마을','초가와 기와집이 돌담길로 이어진 마을이에요. 지금도 사람이 살아요. 돌아가는 물레방아를 찾아봐요.',true),
  ], stages),
  chanceMoveTo:{8:12},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'현충사로 가요.':c.effect})),
};
