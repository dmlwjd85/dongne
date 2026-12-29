import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, sea:['근덕면','원덕읍','정라동'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE,
    sea:['해상케이블카','장호항','삼척 스카이워크'].includes(name)};
}

const titles: Record<number,string> = {
  1:'삼척시청에서 여행을 시작해요!', 2:'중앙시장 장날 간식 대회에서 우승했어요!',
  3:'맹방 들판에 유채꽃이 활짝 피었어요!', 4:'삼척 명소를 골라 떠나요!', 5:'기줄다리기에서 우리 편이 이겼어요!',
  8:'오십천 절벽 위 누각이 보여요. 죽서루로!', 9:'동해 바다에 안개가 자욱해요',
  10:'환선굴에 모자를 두고 왔어요', 13:'덕봉산 외나무다리를 건너 버렸어요',
  15:'모노레일을 놓쳐서 걸어 올라가요',
};

export const samcheok: RegionPack = {
  market, id:'samcheok', name:'삼척편', nickname:'삼척의 마블', winGroups:2,
  groups:[
    {name:'서부 산골',color:'#a6c982'}, {name:'탄광과 남쪽 바다',color:'#80bed4'},
    {name:'항구 마을',color:'#e3a272'}, {name:'성내 원도심',color:'#d6bd61'}, {name:'교동 신도심',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(삼척시청)'},
    land('하장면',0,'높이가 800미터쯤 되는 고원이에요. 한여름에도 서늘해서 산비탈 밭에 배추가 줄지어 자라요.'),
    {kind:'chance',name:'찬스'},
    land('노곡면',0,'산이 깊어서 겨울이면 눈이 많이 쌓여요. 골짜기 밭을 따라 작은 산마을이 드문드문 있어요.'),
    land('미로면',0,'천은사에서 고려 사람 이승휴가 우리 역사를 시로 지었어요. 환선굴이 있는 이웃 신기면도 함께 담았어요.'),
    spot('환선굴','길이가 6킬로미터가 넘는 커다란 동굴이에요. 그 가운데 1.6킬로미터쯤을 걸으며 종유석과 굴속 폭포를 만나요.',false),
    land('도계읍',1,'1936년에 문을 연 광업소에서 석탄을 캐던 마을이에요. 광업소는 2025년 여름에 문을 닫았어요.'),
    spot('미인폭포','붉은 바위가 층층이 쌓인 통리협곡으로 하얀 물줄기가 떨어져요. 바닥에 고인 물은 비취빛이에요.',false),
    land('근덕면',1,'봄이면 맹방 들판에 노란 유채꽃이 피고 벚꽃길이 이어져요. 가까운 맹방해변에서 파도 소리도 들어 봐요.'),
    {kind:'island',name:'무인도(덕봉산)'},
    spot('공양왕릉','고려의 마지막 임금 공양왕의 무덤으로 전해져요. 봉분 네 개 가운데 가장 큰 것을 찾아봐요.',true),
    land('원덕읍',1,'삼척 남쪽 끝의 바닷가 고장이에요. 임원항에서 배를 구경하고, 함께 담은 산골 가곡면도 찾아봐요.'),
    spot('해상케이블카','용화역과 장호역 사이 874미터를 바다 위로 건너요. 유리로 된 바닥 아래로 물결이 그대로 보여요.',false),
    spot('장호항','둥글게 휜 항구 안쪽은 물결이 잔잔해요. 바닥이 비치는 투명 카누를 타고 물속 바위를 들여다봐요.',false),
    spot('수로부인헌화공원','소를 끌던 노인이 절벽에 핀 철쭉을 꺾어 수로부인에게 바쳤대요. 『삼국유사』 이야기를 담은 공원이에요.',false),
    {kind:'chance',name:'찬스'},
    land('조비동',2,'새 조, 날 비. 한자로 새가 나는 마을이라는 뜻이에요. 남양동에 속한 조용한 산골이에요.'),
    land('남양동',2,'끝자리가 2일과 7일인 날 장이 서는 중앙시장이 있어요. 삼척역이 있는 사직동도 이 칸에 함께 담았어요.'),
    {kind:'festival',name:'축제(정월대보름제)'},
    spot('삼척중앙시장','장날이면 골목마다 좌판이 펼쳐져요. 문어를 파는 가게가 모인 문어거리도 찾아봐요.',false),
    land('정라동',2,'삼척항에 배가 들어오면 번개시장에 해산물이 나와요. 오십천이 바다와 만나는 곳도 가까워요.'),
    land('원당동',3,'옛날에 땅의 신과 곡식의 신에게 제사를 지내던 사직단이 있었어요. 원당이라는 이름도 거기서 나왔대요.'),
    spot('척주동해비','1661년에 삼척부사 허목이 세운 비석이에요. 구불구불한 옛 글씨가 거센 파도를 잠재웠다고 전해져요.',true),
    {kind:'chance',name:'찬스'},
    land('당저동',3,'성황당 아래에 있는 마을이라서 붙은 이름이에요. 지금은 대학로를 따라 가게가 모여 있어요.'),
    spot('삼척 스카이워크','2026년 봄에 문을 연 하늘길이에요. 높이 77미터 절벽에서 바다 쪽으로 100미터쯤 걸어 나가요.',false),
    land('건지동',3,'골짜기 물이 자주 말라서 마른 골이라고 불렀대요. 그 말이 건지가 되었다고 전해져요.'),
    {kind:'travel',name:'여행(삼척역)'},
    spot('이사부사자공원','신라 장군 이사부는 나무로 깎은 사자를 배에 싣고 우산국으로 갔어요. 공원 곳곳에서 사자를 찾아봐요.',false),
    land('마달동',4,'옷감을 짜는 삼을 많이 길러서 마달이라 불렀다는 이야기가 있어요. 조선 초에 일군 마을이래요.'),
    {kind:'tax',name:'세금'},
    land('교동',4,'향교가 있는 마을이라 교동이에요. 여행을 시작한 삼척시청도 이 동네에 있어요.'),
    spot('삼척향교','1398년에 세운 조선 시대 학교예요. 붉은 홍살문을 지나 학생들이 글을 읽던 명륜당을 찾아봐요.',true),
    {kind:'chance',name:'찬스'},
    land('갈천동',4,'갈대가 많은 냇가라서 갈내라고 불렀어요. 지금은 새 아파트가 들어서고 바다도 가까워요.'),
    spot('죽서루','오십천 절벽 위에 선 누각이에요. 울퉁불퉁한 바위에 맞추느라 기둥 길이가 저마다 달라요. 2023년에 국보가 되었어요.',true),
  ], stages),
  chanceMoveTo:{8:35},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'죽서루로 가요.':c.effect})),
};
