import market from './market.json';
import stages from './stages.json';
import { inflate, roundMan } from '../../engine/money';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

/** 땅값이 비싼 만큼 처음 돈과 월급, 명소 값도 커진다 (docs/regional-market.md) */
const inflation = 2.2;

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro};
}

function spot(name:string, intro:string, historic = false): PackTile {
  return {kind:'spot', name, intro, historic, price:roundMan(SPOT_PRICE * inflation),
    sea:['태종대','자갈치시장','부산항','해동용궁사','광안대교','해운대해수욕장'].includes(name)};
}

const titles: Record<number,string> = {
  1:'시청에서 부산 여행을 시작해요!', 2:'씨앗호떡 만들기 대회에서 우승했어요!',
  3:'새벽 어시장에 고등어가 가득 들어왔어요!', 4:'부산 명소를 골라 떠나요!', 5:'부산국제영화제에 초대받았어요!',
  8:'갓 잡은 생선을 보러 자갈치시장으로!', 9:'파도가 높아 오륙도에서 쉬어 가요',
  10:'골목에 두고 온 어묵 봉투를 찾아요', 13:'오륙도에서 돌아가는 배를 놓쳤어요',
  15:'산복도로 계단을 오르느라 걸음이 느려져요',
};

export const busan: RegionPack = {
  market, id:'busan', inflation, name:'부산편', nickname:'부산의 마블', winGroups:2,
  groups:[
    {name:'원도심',color:'#f29c80'}, {name:'서부산',color:'#dcc268'},
    {name:'서면·북항',color:'#86abe4'}, {name:'동래',color:'#a9c97e'}, {name:'해운대·기장',color:'#71cdd2'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(부산시청)'},
    land('영도구',0,'섬 하나가 통째로 한 구예요. 뭍과 섬을 잇는 다리를 찾아보고, 남쪽 끝 태종대까지 내려가 봐요.'),
    {kind:'chance',name:'찬스'},
    land('중구',0,'부산항 옆 오래된 도심이에요. 용두산공원에서 내려와 남포동을 지나면 자갈치시장이 나와요.'),
    land('서구',0,'6·25전쟁 때 대통령이 머물던 집이 부민동에 있어요. 바닷가로 내려가면 송도해수욕장과 암남공원이 나와요.'),
    spot('을숙도','낙동강이 바다와 만나는 곳에 생긴 섬이에요. 갈대밭 앞 물가에 내려앉은 철새가 몇 마리인지 세어 봐요.'),
    land('사하구',1,'낙동강이 바다로 들어가는 곳이에요. 강을 따라 끝까지 내려가면 다대포해수욕장의 넓은 모래밭이 나와요.'),
    spot('감천문화마을','6·25전쟁 때 피란 온 사람들이 산비탈에 모여 살며 커진 마을이에요. 앞집 지붕 위로 뒷집 창문이 보이는 까닭을 생각해 봐요.'),
    land('북구',1,'구포와 덕천, 화명이 낙동강을 따라 이어져요. 이 칸에는 이웃 사상구도 함께 담았어요.'),
    {kind:'island',name:'무인도(오륙도)'},
    spot('태종대','영도 남쪽 끝의 바닷가 벼랑이에요. 하얀 영도등대 아래로 겹겹이 쌓인 바위와 부딪치는 파도를 찾아봐요.'),
    land('강서구',1,'낙동강이 실어 온 흙이 쌓여 넓은 들이 되었어요. 김해국제공항과 부산신항, 섬 가덕도가 모두 이 구에 있어요.'),
    spot('자갈치시장','남항 바닷가에 있는 큰 수산물 시장이에요. 2006년에 새로 지은 건물의 지붕은 날개를 편 갈매기를 닮았어요.'),
    spot('용두산공원','언덕 위 부산타워는 1973년에 세웠어요. 꼭대기를 보세요. 경주 불국사 다보탑의 지붕 모양을 본떴어요.'),
    spot('임시수도기념관','6·25전쟁 때 부산은 나라의 임시 수도였어요. 대통령이 머물며 일하던 이층집이 기념관으로 남아 있어요.',true),
    {kind:'chance',name:'찬스'},
    land('부산진구',2,'서면은 부산의 큰 도심이에요. 높은 건물 사이를 걷다가 부산시민공원의 넓은 잔디밭에서 쉬어 가요.'),
    land('동구',2,'부산역이 있는 초량에서 고개를 들어 봐요. 산허리를 도는 산복도로를 따라 집들이 층층이 보여요.'),
    {kind:'festival',name:'축제(부산국제영화제)'},
    spot('부산항','1876년에 문을 연 항구예요. 색색의 컨테이너를 배에 싣고 내리는 키 큰 크레인을 찾아봐요.'),
    land('남구',2,'유엔기념공원과 이기대 바닷길이 있는 구예요. 용호동 앞바다에서 오륙도가 몇 개로 보이는지 세어 봐요.'),
    land('금정구',3,'금정산에서 범어사와 금정산성을 만나요. 금정산은 2026년 3월에 우리나라 스물네 번째 국립공원으로 문을 열었어요.'),
    spot('범어사','금정산에 있는 오래된 절이에요. 조계문은 굵은 돌기둥 네 개가 한 줄로 서서 커다란 지붕을 받치고 있어요.',true),
    {kind:'chance',name:'찬스'},
    land('동래구',3,'조선 시대에 동래도호부가 있던 곳이에요. 동래읍성을 걷고 나서 동래온천의 따뜻한 물을 만나요.'),
    spot('동래읍성','1592년 임진왜란 때 송상현 부사와 백성들이 함께 싸운 곳이에요. 복원한 북문에서 성벽이 어디로 이어지는지 따라가 봐요.',true),
    land('연제구',3,'여행을 시작한 부산시청이 연산동에 있어요. 연산동과 거제동 두 동네가 모여 한 구를 이뤄요.'),
    {kind:'travel',name:'여행(부산역)'},
    spot('해동용궁사','바닷가 바위 위에 지은 절이에요. 백팔 계단을 내려가 돌다리를 건너면 파도 바로 옆에 법당이 서 있어요.'),
    land('기장군',4,'부산에 하나뿐인 군이에요. 바닷가에 작은 항구가 이어지고, 국립부산과학관에서 우주와 배를 만나요.'),
    {kind:'tax',name:'세금'},
    land('해운대구',4,'해운대 모래밭과 동백섬, 영화의전당이 있는 센텀시티가 한 구에 모여 있어요.'),
    spot('광안대교','바다 위에 놓인 두 층짜리 다리예요. 위층과 아래층의 길을 찾아봐요. 밤에는 여러 빛깔 조명이 켜져요.'),
    {kind:'chance',name:'찬스'},
    land('수영구',4,'광안리 모래밭에 앉으면 바다 위로 광안대교가 보여요. 다리 양쪽 끝이 어디로 이어지는지 찾아봐요.'),
    spot('해운대해수욕장','모래밭 길이가 1.5킬로미터나 돼요. 줄지어 선 파라솔 너머로 동백섬과 높은 건물을 찾아봐요.'),
  ], stages),
  chanceMoveTo:{8:12},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'자갈치시장으로 가요.':inflate(c.effect,inflation)})),
};
