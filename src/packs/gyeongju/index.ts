import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, sea:group===0};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE,
    sea:['양남 주상절리','문무대왕릉','감포항'].includes(name)};
}

const titles: Record<number,string> = {
  1:'시청에서 경주 여행을 시작해요!', 2:'황리단길 간식 대회에서 우승했어요!',
  3:'안강 들판이 황금빛으로 물들었어요!', 4:'경주 명소를 골라 떠나요!', 5:'신라문화제에 초대받았어요!',
  8:'연못에 불이 켜졌어요. 동궁과 월지로!', 9:'보문호에 물안개가 자욱해요',
  10:'골목에 두고 온 빵 봉투를 찾아요', 13:'보문호에서 배를 놓쳤어요',
  15:'돌계단을 오르느라 걸음이 느려져요',
};

export const gyeongju: RegionPack = {
  market, id:'gyeongju', name:'경주편', nickname:'경주의 마블', winGroups:2,
  groups:[
    {name:'동해안',color:'#80bed4'}, {name:'북부 안강',color:'#d6bd61'},
    {name:'남부 불국',color:'#a6c982'}, {name:'서부',color:'#e3a272'}, {name:'도심',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(경주시청)'},
    land('양남면',0,'읍천항에서 바다 옆 파도소리길을 걸어 봐요. 바위 기둥들이 서기도 하고 옆으로 눕기도 해요.'),
    {kind:'chance',name:'찬스'},
    land('문무대왕면',0,'감은사 터에 동서로 서 있는 두 석탑을 찾아봐요. 대종천을 따라 바다로 나가면 문무대왕릉이 보여요.'),
    land('감포읍',0,'항구 북쪽 송대말에는 오래된 소나무가 많아요. 한옥 지붕 위에 석탑을 닮은 등대가 솟아 있어요.'),
    spot('양남 주상절리','뜨거운 용암이 식어 줄어들 때 틈이 생겨 돌기둥으로 갈라져요. 여기선 기둥들이 한 점에서 부채처럼 펼쳐져요.',false),
    land('안강읍',1,'산 사이로 너른 안강 들판이 펼쳐져요. 논까지 물을 보내는 가느다란 물길을 찾아봐요.'),
    spot('문무대왕릉','봉길해변 앞바다의 바위 무리가 문무왕의 무덤으로 전해져요. 바위 사이로 파도가 드나드는 길이 보여요.',true),
    land('강동면',1,'형산강이 포항 쪽으로 흐르는 길목이에요. 양동마을 집들이 물가보다 높은 곳에 자리한 까닭을 생각해 봐요.'),
    {kind:'island',name:'무인도(보문호)'},
    spot('감포항','방파제 끝의 등대는 밤에도 배가 항구 입구를 찾도록 도와줘요. 부두에 정박한 어선에서 그물과 줄을 찾아봐요.',false),
    land('천북면',1,'경주 도심 북쪽에 논밭과 공장이 함께 있어요. 농산물과 공장에서 만든 물건은 어떤 길로 나갈까요?'),
    spot('양동마을','산비탈을 따라 기와집과 초가가 어울려 있어요. 돌담 위에 놓인 지붕의 색과 재료를 비교해 봐요.',true),
    spot('경주엑스포대공원','경주타워 가운데 빈 곳을 보세요. 유리 사이로 사라진 황룡사 구층목탑의 윤곽이 나타나요.',false),
    spot('석굴암','토함산에 돌을 다듬어 둥근 방을 만들었어요. 가운데 앉은 본존불의 머리 뒤로 둥근 광배가 보여요.',true),
    {kind:'chance',name:'찬스'},
    land('외동읍',2,'울산으로 내려가는 길목이에요. 자동차 부품 공장이 모여 있는 외동읍과 서쪽 내남면을 함께 둘러봐요.'),
    land('불국동',2,'토함산 기슭에서 불국사를 지나 산길을 더 오르면 석굴암이 나와요. 두 곳의 높이를 비교해 봐요.'),
    {kind:'festival',name:'축제(신라문화제)'},
    spot('첨성대','신라 사람들이 하늘을 살피던 곳이에요. 둥근 몸통 한가운데 네모난 창이 있고 꼭대기에도 네모난 돌틀이 있어요.',true),
    land('월성동',2,'월성과 경주 남산 사이로 남천이 흘러요. 이 칸에 함께 담은 보덕동에서는 보문호를 찾아봐요.'),
    land('선도동',3,'서악동 무열왕릉 옆에는 돌거북이 있어요. 비석의 몸돌이 사라진 자리에 거북 받침과 머릿돌이 남았어요.'),
    spot('국립경주박물관','성덕대왕신종을 매단 꼭대기에 용이 숨어 있어요. 종의 몸통에는 꽃 같은 구름에 앉은 모습도 새겼어요.',true),
    {kind:'chance',name:'찬스'},
    land('현곡면',3,'형산강 서쪽으로 경주 도심과 다리로 이어져요. 금장대에 서면 강물이 만나는 모습을 볼 수 있어요.'),
    spot('동궁과 월지','구불구불한 연못 가장자리 때문에 한눈에 물가가 다 보이지 않아요. 불이 켜지면 지붕이 물속에 하나 더 생겨요.',true),
    land('건천읍',3,'경주역이 있는 건천읍에서 서면과 산내면으로 이어지는 서쪽 산길을 따라가요. 산 사이로 철길이 나 있어요.'),
    {kind:'travel',name:'여행(경주역)'},
    spot('황리단길','황남동과 사정동의 골목으로 들어가 봐요. 오래된 기와지붕 아래 유리창 너머로 카페와 작은 가게가 보여요.',false),
    land('황오동',4,'옛 중부동과 하나가 된 황오동에 옛 경주역이 있어요. 이 칸에서는 성건동과 황남동 골목까지 함께 돌아요.'),
    {kind:'tax',name:'세금'},
    land('황성동',4,'황성공원의 소나무 숲에서 쉬어 가요. 이웃 동천동에는 여행을 시작한 경주시청이 있어요.'),
    spot('대릉원','둥글게 솟은 풀밭은 신라의 무덤이에요. 두 봉분 사이의 목련을 찾고 천마총 안에서는 무덤 속 구조도 살펴봐요.',true),
    {kind:'chance',name:'찬스'},
    land('용강동',4,'새 아파트 사이에 신라의 옛 연못 터가 남아 있어요. 용강동 원지 유적에서 옛 정원의 모습을 상상해 봐요.'),
    spot('불국사','높은 돌단 위로 올라가는 두 쌍의 돌계단을 비교해 봐요. 청운교와 백운교를 따라 눈을 옮기면 자하문이 보여요.',true),
  ], stages),
  chanceMoveTo:{8:25},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'동궁과 월지로 가요.':c.effect})),
};
