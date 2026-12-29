import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, waterfront:['왕대마을','팥거리'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE, waterfront:['암용추','두계천생태공원','계룡하늘소리길'].includes(name)};
}

const titles: Record<number,string> = {
  1:'계룡시청에서 여행을 시작해요!',
  2:'계룡군문화축제 행진에서 상을 받았어요!',
  3:'팥거리 팥이 풍년이에요!',
  4:'계룡 명소를 골라 떠나요!',
  5:'계룡군문화축제 무대에 올랐어요!',
  8:'암용추로 용을 만나러 가요!',
  9:'입암저수지에 물안개가 자욱해요',
  10:'사계고택에 붓을 두고 왔어요',
  13:'저수지 둘레길에서 길을 잃었어요',
  15:'천황봉 바위 길이 너무 가팔라요',
};

export const gyeryong: RegionPack = {
  market, id:'gyeryong', name:'계룡편', nickname:'계룡의 마블', winGroups:2,
  groups:[
    {name:'두마 옛 마을',color:'#a6c982'},
    {name:'엄사',color:'#80bed4'},
    {name:'유동·광수',color:'#e3a272'},
    {name:'금암',color:'#d6bd61'},
    {name:'계룡역·대실',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(계룡시청)'},
    land('왕대마을',0,'두계천 물길 가까이에 있는 두마면의 옛 마을이에요. 논과 낮은 산이 마을을 감싸요.'),
    {kind:'chance',name:'찬스'},
    land('은동마을',0,'산자락에 조용히 앉은 옛 마을이에요. 밭 사이로 난 좁은 길을 따라 집들이 이어져요.'),
    land('구로실',0,'두마면에 있는 작은 옛 마을이에요. 가까운 두계리에는 사계고택과 계룡역이 있어요.'),
    spot('입암리유적공원','청동기시대부터 조선시대까지 사람이 살던 흔적을 찾은 곳이에요. 둥근 움집과 커다란 토기를 찾아봐요.',true),
    land('엄사리',1,'계룡에서 가게와 학교가 많이 모인 동네예요. 저녁이면 식당 불빛이 환하게 켜져요.'),
    spot('향적산 치유의 숲','나무 사이에 누워 쉬는 숲이에요. 해먹에 누운 친구를 찾고 맑은 공기를 깊이 들이마셔요.',false),
    land('엄사지구',1,'아파트가 모여 있는 엄사면의 주거지예요. 공원과 산책길이 있어 저녁 산책을 하기 좋아요.'),
    {kind:'island',name:'무인도(입암저수지)'},
    spot('무상사','여러 나라에서 온 스님들이 함께 지내는 절이에요. 방석에 앉아 눈을 감은 스님들을 세어 봐요.',false),
    land('엄사사거리',1,'시장과 가게가 이어지는 큰 네거리예요. 군문화축제 때는 신나는 거리 행진이 지나가요.'),
    spot('암용추','계룡산 골짜기의 둥근 바위 웅덩이예요. 용이 도를 닦아 하늘로 올랐다는 전설이 있어요.',false),
    spot('신도내 주초석','조선을 세운 태조가 이곳에 새 도읍을 지으려 했어요. 그때 다듬은 큰 돌 백여 개가 남아 있어요.',true),
    spot('계룡산 천황봉','계룡산에서 가장 높은 845미터 봉우리예요. 아침이면 봉우리 아래로 구름바다가 펼쳐져요.',false),
    {kind:'chance',name:'찬스'},
    land('유동리',2,'엄사와 금암 사이의 동네예요. 공연과 전시를 보는 문화예술의전당이 있어요.'),
    land('소라실',2,'유동리에 있는 정겨운 이름의 마을이에요. 산과 아파트 사이에 작은 밭이 남아 있어요.'),
    {kind:'festival',name:'축제(계룡군문화축제)'},
    spot('괴목정','오백 살쯤 된 느티나무가 큰 그늘을 만들어요. 나무 아래 평상과 분홍 무궁화를 찾아봐요.',true),
    land('광수마을',2,'금암동의 옛 이름과 이어진 마을이에요. 새 도로와 아파트 옆에서 옛 마을 이름을 지키고 있어요.'),
    land('배골',3,'금암동의 골짜기 마을이에요. 천마산 자락에 있어 산책길이 가까워요.'),
    spot('병영체험관','군인 아저씨들의 하루를 체험하는 곳이에요. 줄을 타고 내려오는 탑과 헬리콥터를 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('동금암',3,'금암동 동쪽의 주거지예요. 계룡시청과 도서관이 가깝고 아파트가 모여 있어요.'),
    spot('두계천생태공원','여름이면 냇가에 어린이 물놀이장이 열려요. 맨발로 걷는 붉은 황톳길도 찾아봐요.',false),
    land('서금암',3,'금암동 서쪽의 주거지예요. 천마산이 바로 뒤에 있고 공원이 많아 아이들이 뛰어놀기 좋아요.'),
    {kind:'travel',name:'여행(계룡역)'},
    spot('천마산','금암동을 내려다보는 산이에요. 꼭대기 정자에 오르면 아파트와 길이 장난감처럼 작게 보여요.',false),
    land('팥거리',4,'두계리의 옛 거리 이름이에요. 두계천과 계룡역이 가까워 예전부터 사람이 오가던 길목이에요.'),
    {kind:'tax',name:'세금'},
    land('농소리',4,'논이 있던 들판에 새 도시가 자라는 마을이에요. 마을 이름은 농사짓던 곳이라는 뜻에서 왔다고 해요.'),
    spot('계룡하늘소리길','30년 동안 닫혀 있던 숲길이 2023년에 열렸어요. 해설사와 함께 저수지와 숲을 걸어요.',false),
    {kind:'chance',name:'찬스'},
    land('대실지구',4,'농소리에 새로 만든 아파트 동네예요. 새 학교와 가게가 들어서고 젊은 가족이 많이 이사 와요.'),
    spot('사계고택','조선의 학자 사계 김장생이 말년에 살던 집이에요. 갓 쓴 선생님과 글 배우는 아이들을 찾아봐요.',true),
  ], stages),
  chanceMoveTo:{8:12},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'암용추로 가요.':c.effect})),
};
