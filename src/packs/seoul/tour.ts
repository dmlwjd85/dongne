import type { Story } from '../dangjin/tour';
import { seoul } from '.';

const details:Record<number,Story>={
  5:{k:'fun',t:'높이가 555m예요. 전망대 유리 바닥 아래로 아주 작은 자동차가 보여요.'},
  7:{k:'old',t:'뚝섬은 조선 시대에 임금이 군사 훈련을 살펴보던 곳이기도 해요.'},
  10:{k:'fun',t:'DDP의 바깥을 감싼 은빛 조각은 4만 장이 넘어요.'},
  12:{k:'see',t:'오르막길을 천천히 걸어가며 지붕 끝의 곡선을 따라가 봐요.'},
  13:{k:'old',t:'근정전 앞 마당에 줄지어 선 돌은 신하들이 벼슬에 따라 설 자리를 알려 줘요.'},
  14:{k:'see',t:'산등성이를 따라 난 돌담이 보이나요? 도성을 지키던 북한산성이에요.'},
  19:{k:'see',t:'관중석 지붕을 받치는 기둥과 케이블을 찾아봐요.'},
  22:{k:'see',t:'한 온실 안에서도 열대와 지중해의 기후를 따로 만날 수 있어요.'},
  25:{k:'fun',t:'국회의사당 지붕은 처음엔 구릿빛이었어요. 구리가 공기와 만나면서 색이 달라졌어요.'},
  28:{k:'fun',t:'반포대교 아래에도 차가 다니는 잠수교가 있어요. 한 자리에 다리가 두 층이에요.'},
  32:{k:'old',t:'사유의 방에는 깊은 생각에 잠긴 반가사유상 두 점이 나란히 있어요.'},
  35:{k:'fun',t:'밤에 탑을 비추는 불빛 색으로 미세먼지 농도를 알려 주기도 해요.'},
};
export const STORIES:Record<number,Story[]>={};
for(const [i,t] of seoul.tiles.entries()){
  if(t.kind==='spot')STORIES[i]=[{k:t.historic?'old':'see',t:t.intro!},details[i]];
}
export const SEASON_SPOTS=[
  [{tile:5,text:'석촌호수 벚꽃 산책'},{tile:13,text:'경복궁 꽃담 찾기'}],
  [{tile:28,text:'한강 달빛무지개분수'},{tile:22,text:'온실 속 열대 여행'}],
  [{tile:7,text:'서울숲 은행나무 길'},{tile:18,text:'여의도 불꽃축제'}],
  [{tile:32,text:'사유의 방 관람'},{tile:35,text:'남산에서 보는 겨울 야경'}],
];
