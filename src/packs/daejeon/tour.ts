import type { Story } from '../dangjin/tour';
import { daejeon } from '.';

// A return visit reveals another detail instead of repeating the introduction.
const details: Record<number, Story> = {
  5: { k: 'fun', t: '대청호의 이름은 대전의 ‘대’와 청원의 ‘청’을 따서 지었어요.' },
  7: { k: 'fun', t: '산줄기가 닭의 발을 닮아서 계족산이라는 이름이 붙었다고 해요.' },
  10: { k: 'old', t: '동춘당은 송준길의 호이자 그가 머물던 별당의 이름이에요.' },
  12: { k: 'old', t: '2002년 이곳에서 열린 월드컵 16강전은 연장전의 헤딩 한 골로 끝났어요.' },
  13: { k: 'see', t: '두 아치의 색을 살펴봐요. 태극기의 태극 문양과 같은 빨강과 파랑이에요.' },
  14: { k: 'see', t: '온천로의 야외 족욕장에서는 신발을 벗고 발만 쏙 담가요.' },
  19: { k: 'fun', t: '인공위성 모형을 찾아봐요. 푸른 판으로 햇빛을 받아 전기를 만들어요.' },
  22: { k: 'see', t: '한빛탑의 둥근 부분을 찾아봐요. 우주선을 닮은 전망대예요.' },
  25: { k: 'fun', t: '대전의 옛 이름은 넓은 밭이라는 뜻을 가진 한밭이에요.' },
  28: { k: 'fun', t: '호랑이마다 줄무늬가 조금씩 달라요. 사람의 지문처럼 구별할 수 있어요.' },
  32: { k: 'see', t: '한가운데 현관을 기준으로 양쪽 창문을 비교해 봐요. 좌우가 닮은 건물이에요.' },
  35: { k: 'eat', t: '튀김소보로 한 개에 단팥빵의 달콤함, 소보로의 바삭함, 도넛처럼 튀긴 맛이 모였어요.' },
};
export const STORIES: Record<number, Story[]> = {};
for (const [i, tile] of daejeon.tiles.entries()) {
  if (tile.kind === 'spot') STORIES[i] = [{ k: i === 35 ? 'eat' : tile.historic ? 'old' : 'see', t: tile.intro! }, details[i]];
}
export const SEASON_SPOTS = [
  [{tile:1,text:'대청호 벚꽃길 걷기'},{tile:25,text:'한밭수목원 봄꽃 찾기'}],
  [{tile:18,text:'대전 0시 축제 밤거리'},{tile:13,text:'갑천에 비친 엑스포다리'}],
  [{tile:7,text:'계족산 황톳길 산책'},{tile:10,text:'동춘당 돌담 옆 단풍'}],
  [{tile:14,text:'유성온천에서 족욕하기'},{tile:35,text:'성심당의 따끈한 빵'}],
];
