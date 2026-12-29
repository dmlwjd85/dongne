import market from './market.json';
import stages from './stages.json';
import { SPOT_PRICE, MAN } from '../../engine/rules';
import type { PackTile, RegionPack } from '../types';
import { staged } from '../stages';
import { dangjin } from '../dangjin';

function land(name: keyof typeof market, group: number, intro: string): PackTile {
  return {kind:'land', name, group, price:market[name].price * MAN, intro, sea:['오천면'].includes(name)};
}

function spot(name:string, intro:string, historic:boolean): PackTile {
  return {kind:'spot', name, intro, historic, price:SPOT_PRICE, sea:['무창포해수욕장','죽도 상화원','대천항','보령해저터널','대천해수욕장'].includes(name)};
}

const titles: Record<number,string> = {
  1:'보령시청에서 여행을 시작해요!',
  2:'머드 씨름 대회에서 우승했어요!',
  3:'천북 바다에 굴이 풍년이에요!',
  4:'보령 명소를 골라 떠나요!',
  5:'보령머드축제 무대에 올랐어요!',
  8:'바다 밑 터널을 달리러 가요!',
  9:'섬에 바다 안개가 자욱해요',
  10:'상화원 회랑에 모자를 두고 왔어요',
  13:'원산도에서 배를 놓쳤어요',
  15:'오서산 억새 길이 너무 가팔라요',
};

export const boryeong: RegionPack = {
  market, id:'boryeong', name:'보령편', nickname:'보령의 마블', winGroups:2,
  groups:[
    {name:'웅천·남포',color:'#a6c982'},
    {name:'성주산 자락',color:'#80bed4'},
    {name:'오천·천북',color:'#e3a272'},
    {name:'대천·바닷가',color:'#d6bd61'},
    {name:'명천·동대',color:'#d990ab'},
  ],
  tiles:staged([
    {kind:'start',name:'출발(보령시청)'},
    land('주산면',0,'보령 남쪽의 산골 마을이에요. 봄이면 보령호로 가는 길가에 벚꽃이 길게 피어요.'),
    {kind:'chance',name:'찬스'},
    land('웅천읍',0,'벼루와 비석을 만드는 돌로 이름난 고장이에요. 솜씨 좋은 석공들이 지금도 돌을 다듬어요.'),
    land('남포면',0,'바다를 막아 만든 긴 둑, 남포방조제가 있어요. 둑 안쪽에는 넓은 논이 펼쳐져요.'),
    spot('무창포해수욕장','바닷물이 많이 빠지는 날이면 앞바다 석대도까지 길이 열려요. 바다 한가운데를 걸어서 건너요.',false),
    land('성주면',1,'성주산에 안긴 마을이에요. 예전에는 산속에서 석탄을 캐는 광부가 많이 살았어요.'),
    spot('죽도 상화원','섬 전체를 정원으로 꾸민 곳이에요. 지붕 덮인 긴 나무 길이 섬 둘레를 따라 이어져요.',false),
    land('미산면',1,'보령호가 있는 마을이에요. 산으로 둘러싸여 조용하고 호수를 따라 도는 길이 있어요.'),
    {kind:'island',name:'무인도(원산도)'},
    spot('보령석탄박물관','1995년에 우리나라에서 처음 문을 연 석탄박물관이에요. 갱 입구와 석탄 실은 수레를 찾아봐요.',false),
    land('청라면',1,'가을이면 은행나무 천여 그루가 노랗게 물드는 은행마을이 있어요. 오서산이 마을을 내려다봐요.'),
    spot('성주사지','큰 절이 있던 자리예요. 지금은 오층석탑과 삼층석탑 셋이 넓은 풀밭에 서 있어요.',true),
    spot('보령호','산 사이에 물을 가득 담은 큰 호수예요. 충남 여러 도시의 집과 학교에 마실 물을 보내 줘요.',false),
    spot('오서산','가을이면 능선이 은빛 억새로 덮여요. 꼭대기에 서면 서해 바다와 섬들이 한눈에 보여요.',false),
    {kind:'chance',name:'찬스'},
    land('오천면',2,'바다와 섬이 많은 고장이에요. 오천항에서는 조개 가운데 키조개가 많이 나요.'),
    land('청소면',2,'오서산 서쪽 마을이에요. 작고 오래된 청소역이 있어요. 이웃 주포면과 주교면도 함께 담았어요.'),
    {kind:'festival',name:'축제(보령머드축제)'},
    spot('충청수영성','충청도 바다를 지키던 수군의 성이에요. 무지개 모양 돌문을 지나면 바다가 보이는 영보정이 나와요.',true),
    land('천북면',2,'보령 북쪽 바닷가예요. 언덕에는 젖소 목장과 청보리밭이 있고 바닷가에서는 굴이 많이 나요.'),
    land('대천동',3,'대천역과 시장이 있는 보령의 옛 중심지예요. 옛날에는 보령 시내를 대천이라고 불렀어요.'),
    spot('천북굴단지','겨울이면 바닷가 식당마다 굴 굽는 냄새가 나요. 활짝 벌어진 커다란 굴과 진주를 찾아봐요.',false),
    {kind:'chance',name:'찬스'},
    land('죽정동',3,'오래된 학교와 아파트가 모여 있는 동네예요. 뒤로는 낮은 산이 있고 대천천이 가까이 흘러요.'),
    spot('대천항','원산도, 삽시도, 외연도로 가는 배가 떠나는 항구예요. 시장에서는 갓 잡은 꽃게를 만나요.',false),
    land('신흑동',3,'대천해수욕장과 대천항이 있는 바닷가 동네예요. 여름이면 나라 곳곳과 외국에서 손님이 찾아와요.'),
    {kind:'travel',name:'여행(대천역)'},
    spot('보령해저터널','바다 밑으로 약 7킬로미터를 달리는 길이에요. 대천항에서 원산도까지 배 없이 차로 갈 수 있어요.',false),
    land('명천동',4,'보령시청이 있는 동네예요. 새로 지은 아파트와 공원이 모여 있어요.'),
    {kind:'tax',name:'세금'},
    land('동대동',4,'보령에서 가게와 사람이 많은 번화가예요. 대천천을 따라 걷기 좋은 길이 나 있어요.'),
    spot('한내돌다리','넓적한 돌을 받침돌 위에 얹어 만든 옛 다리예요. 한내는 큰 내라는 뜻이고 한자로 대천이라고 써요.',true),
    {kind:'chance',name:'찬스'},
    land('궁촌동',4,'대천역에서 가까운 동네예요. 역 둘레로 새 아파트와 길이 생기고 있어요.'),
    spot('대천해수욕장','3킬로미터가 넘는 긴 모래밭이에요. 조개껍데기가 잘게 부서져 섞인 모래라 하얗고 고와요.',false),
  ], stages),
  chanceMoveTo:{8:28},
  chance:dangjin.chance.map(c=>({...c,title:titles[c.id]??c.title,effect:c.id===8?'보령해저터널로 가요.':c.effect})),
};
