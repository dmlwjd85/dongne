import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro:string, sea=false):PackTile {
  return {kind:'land',name,group,price: market[name].price * MAN,intro,sea};
}
function spot(name:string, intro:string, options:{historic?:boolean;sea?:boolean}={}):PackTile {
  return {kind:'spot',name,price: SPOT_PRICE,intro,...options};
}
const titles:Record<number,string> = {
  1:'순천시청으로 돌아가요!',2:'순천만 갈대 사진전에서 입상했어요!',3:'월등 복숭아 풍년!',
  4:'순천 시티투어 출발!',5:'낙안읍성 민속놀이 한마당',8:'선암사 승선교를 건너요',
  9:'주암호에 물안개가 끼었어요',10:'순천만 갯벌에서 장화를 잃어버렸어요',
  13:'솔섬에서 물때를 놓쳤어요',15:'순천 웃장에서 국밥을 너무 많이 먹었어요',
};
export const suncheon:RegionPack = {
  market,
 id:'suncheon',name:'순천편',nickname:'순천의 마블',winGroups:2,
 groups:[
   {name:'보성강',color:'#82c8d2'},{name:'낙안 들녘',color:'#e3be72'},
   {name:'북부 산골',color:'#91c778'},{name:'동천',color:'#d79179'},
   {name:'순천만 길',color:'#8ca4e3'}
 ],
 tiles:staged([
  {kind:'start',name:'출발(순천시청)'},
  land('외서면',0,'산으로 둘러싸인 고장으로 딸기 모종을 길러요.'),
  {kind:'chance',name:'찬스'},
  land('송광면',0,'조계산 서쪽 자락에 송광사가 자리해요.'),
  land('주암면',0,'보성강을 따라 선사 시대 사람들이 살았던 흔적이 남아 있어요.'),
  spot('송광사','많은 국사를 배출한 승보사찰이에요. 계곡 위에 지붕을 얹은 다리 우화각이 있어요.',{historic:true}),
  land('낙안면',1,'금전산 아래로 배 과수원과 낙안읍성이 펼쳐져요.'),
  spot('주암호','보성강에 주암댐을 쌓아 생긴 호수로 여러 고장에 물을 공급해요.'),
  land('상사면',1,'이사천을 막아 만든 상사호에서 산 그림자를 찾아봐요.'),
  {kind:'island',name:'무인도(솔섬)'},
  spot('낙안읍성','돌로 쌓은 성벽 안에 초가집과 관아가 있어요. 지금도 주민들이 살아요.',{historic:true}),
  land('별량면',1,'순천만 서쪽 갯벌에서 짱뚱어와 게를 만나요.',true),
  spot('고인돌공원','주암댐을 지을 때 물에 잠길 곳에 있던 고인돌을 옮겨 보존했어요.',{historic:true}),
  spot('선암사','산사로 가는 길에 돌을 무지개 모양으로 쌓은 승선교가 있어요.',{historic:true}),
  spot('순천만습지','갈대밭 사이로 물길이 굽어 흐르고 겨울이면 흑두루미가 찾아와요.',{sea:true}),
  {kind:'chance',name:'찬스'},
  land('승주읍',2,'조계산 동쪽 자락의 선암사와 푸른 차밭을 만나요.'),
  land('월등면',2,'여름이면 과수원마다 복숭아가 탐스럽게 익어요.'),
  {kind:'festival',name:'축제(순천만갈대축제)'},
  spot('순천향교','조선 시대 고을의 유생들이 공부하고 옛 성현에게 제사를 지내던 곳이에요.',{historic:true}),
  land('황전면',2,'순천 북쪽, 섬진강을 건너면 구례로 이어져요.'),
  land('서면',3,'산에서 흘러온 물줄기가 동천을 따라 시내로 흘러요.'),
  spot('순천드라마촬영장','옛 순천 거리와 서울 달동네를 재현한 세트장에서 골목길을 걸어 봐요.'),
  {kind:'chance',name:'찬스'},
  land('향동',3,'순천부읍성의 흔적과 문화의 거리를 따라 걸어 봐요.'),
  spot('죽도봉공원','언덕 위 강남정에 오르면 동천과 순천 시내가 내려다보여요.'),
  land('왕조동',3,'조례호수공원에서 물가 산책로를 따라 쉬어 가요.'),
  {kind:'travel',name:'여행(순천역)'},
  spot('와온해변','해룡면 해안에 서면 갯벌 너머 솔섬 옆으로 해가 지는 모습을 볼 수 있어요.',{sea:true}),
  land('도사동',4,'동천이 순천만을 향해 흐르는 곳으로 갈대밭이 넓게 펼쳐져요.',true),
  {kind:'tax',name:'세금'},
  land('장천동',4,'순천시청과 종합버스터미널이 있는 원도심이에요.'),
  spot('순천왜성','정유재란 때 왜군이 해룡면에 쌓은 성이에요. 비스듬히 쌓은 돌벽을 관찰해 봐요.',{historic:true,sea:true}),
  {kind:'chance',name:'찬스'},
  land('해룡면',4,'바다와 들녘이 만나는 곳으로 와온해변과 순천왜성이 있어요.',true),
  spot('순천만국가정원','우리나라 첫 국가정원이에요. 호수정원에는 나선형 산책로를 두른 언덕이 솟아 있어요.'),
 ], stages),
 chanceMoveTo:{8:13},
 chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'선암사로 가요.':c.effect})),
};
