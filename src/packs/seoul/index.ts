import market from './market.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { dangjin } from '../dangjin';

// 서울 25개 구를 다섯 생활권의 15칸으로 묶어 대표 구 이름을 표시한다.
// 2025.11~2026.10 실거래가로 정한 기본가와 별도로 게임 안의 저축 목표를 정한다.
const askingPrices: Partial<Record<keyof typeof market, number>> = {
  송파구: 250, 서초구: 280, 강남구: 320,
};
function land(name:keyof typeof market, group:number, intro:string): PackTile {
  const base = market[name].price;
  const asking = askingPrices[name];
  return { kind:'land', name, group, price:(asking ?? base) * MAN, intro,
    ...(asking !== undefined && {basePrice:base * MAN}),
    waterfront:['송파구','마포구','영등포구'].includes(name) };
}
function spot(name:string, intro:string, historic=false): PackTile {
  return { kind:'spot', name, price: SPOT_PRICE, intro, historic,
    waterfront:['서울숲','반포대교'].includes(name) };
}
const titles:Record<number,string>={
  1:'서울광장으로 돌아와요!',2:'한강 사진 공모전에서 상을 받았어요!',3:'광장시장 먹거리 장사가 잘됐어요!',
  4:'서울 명소로 지하철 여행을 떠나요!',5:'우리 동네가 불꽃축제 개최지로 뽑혔어요!',
  8:'달빛무지개분수를 보러 가요!',9:'올림픽대로에 차가 밀려요',
  10:'북촌 골목에 두고 온 가방을 찾으러 가요',13:'한강 유람선이 길을 잃었어요',
  15:'북한산에 다녀와서 다리가 후들거려요',
};

export const seoul:RegionPack={
  market,
  id:'seoul', name:'서울편', nickname:'서울의 마블', winGroups:2, taxLand:true,
  groups:[
    {name:'동남권',color:'#78c7d8'}, {name:'동북권',color:'#e6b875'},
    {name:'서북권',color:'#98c47c'}, {name:'서남권',color:'#92afe4'},
    {name:'도심권',color:'#e89787'},
  ],
  tiles:[
    {kind:'start',name:'출발(서울시청)'},
    land('구로구',3,'구로구와 금천구의 옛 공장 지대에는 지금 디지털 기술을 만드는 회사들이 모여 있어요.'),
    {kind:'chance',name:'찬스'},
    land('노원구',1,'노원구와 도봉구 사이로 중랑천이 흘러요. 강북구 쪽을 바라보면 북한산이 보여요.'),
    land('은평구',2,'북한산 자락에 자리한 은평한옥마을에서 기와지붕 너머로 바위 봉우리를 세어 봐요.'),
    spot('롯데월드타워','석촌호수 옆에 123층짜리 탑이 솟아 있어요. 꼭대기에서 둘로 갈라지는 선을 따라가 봐요.'),
    land('성북구',1,'성북구의 성곽길에서 동대문구 약령시를 거쳐 중랑구의 장미 터널까지 이어지는 길이에요.'),
    spot('서울숲','옛 뚝섬 경마장 자리에 숲이 생겼어요. 노랗게 물든 은행나무 사이로 꽃사슴을 찾아봐요.'),
    land('종로구',4,'광화문광장에서 세종대왕과 이순신 장군을 만나요. 보신각에서는 새해를 알리는 종이 울려요.'),
    {kind:'island',name:'무인도(밤섬)'},
    spot('동대문디자인플라자','운동장이 있던 자리에 은빛 건물이 들어섰어요. 지붕과 벽이 어디에서 만나는지 찾아봐요.'),
    land('강서구',3,'강서구 김포공항에서 비행기가 떠올라요. 양천구 목동 옆에는 안양천이 흘러요.'),
    spot('북촌한옥마을','경복궁과 창덕궁 사이 언덕에 기와집이 이어져요. 이웃이 사는 골목에서는 발소리도 조용히 해요.',true),
    spot('경복궁','조선의 첫 궁궐이에요. 근정전의 돌계단 가운데 새긴 봉황과 두 겹 지붕을 살펴봐요.',true),
    spot('북한산','백운대와 인수봉, 만경대 세 봉우리가 우뚝 솟아 있어 삼각산이라고도 불러요.'),
    {kind:'chance',name:'찬스'},
    land('서대문구',2,'독립문의 돌 아치를 지나 서대문형무소역사관에서 독립운동가들의 이야기를 만나요.'),
    land('중구',4,'숭례문 옆 남대문시장에서 장을 보고 덕수궁 돌담길을 따라 걸어요.'),
    {kind:'festival',name:'축제(서울세계불꽃축제)'},
    spot('서울월드컵경기장','2002년 월드컵 개막식이 열린 곳이에요. 하늘에서 본 지붕은 우리 전통 방패연을 닮았어요.'),
    land('영등포구',3,'영등포구 여의도에서 샛강을 건너면 동작구 노량진이에요. 그 남쪽에는 관악구가 있어요.'),
    land('마포구',2,'옛날 마포나루에는 소금과 새우젓을 실은 배들이 드나들었어요. 지금은 한강 위로 다리가 이어져요.'),
    spot('서울식물원','마곡의 유리 온실은 꽃을 닮았어요. 꽃잎처럼 가장자리가 가운데보다 높이 솟았어요.'),
    {kind:'chance',name:'찬스'},
    land('성동구',1,'성동구 성수동의 수제화 거리에서 출발해 광진구 뚝섬한강공원까지 강을 따라가요.'),
    spot('국회의사당','여의도에 있는 국회의사당에는 커다란 돔이 있어요. 이곳에서 국회의원들이 법을 만들어요.'),
    land('용산구',4,'한강 북쪽에 있는 용산역은 호남선 기차를 타고 남쪽으로 여행을 떠나는 길목이에요.'),
    {kind:'travel',name:'여행(서울역)'},
    spot('반포대교','해가 지면 다리 옆으로 색색의 물줄기가 한강에 내려앉아요. 달빛무지개분수예요.'),
    land('송파구',0,'송파구와 강동구를 함께 돌아요. 몽촌토성과 암사동 유적에서 옛사람들의 흔적을 찾아봐요.'),
    {kind:'tax',name:'세금'},
    land('서초구',0,'우면산 아래 예술의전당에는 갓처럼 생긴 지붕이 있어요. 어떤 공연이 열릴까요?'),
    spot('국립중앙박물관','거울못에 비친 건물 한가운데 커다란 빈 공간이 있어요. 그 사이로 남산을 찾아봐요.',true),
    {kind:'chance',name:'찬스'},
    land('강남구',0,'높은 빌딩 사이에 조선 왕릉인 선릉과 정릉이 있어요. 숲 너머로 건물을 찾아봐요.'),
    {...spot('남산서울타워','케이블카를 타고 남산에 올라요. 전망대 창문 너머 한강을 건너는 다리가 몇 개나 보이나요?'),
      stageNames:['남산 전망대','소나무 산책길','사랑의 자물쇠','케이블카 야경']},
  ],
  chanceMoveTo:{8:28},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'반포대교로 가요.':c.effect})),
};
