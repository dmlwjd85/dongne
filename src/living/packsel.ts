/* 어느 지역 판으로 할지 고르기.
 * 판 그림·좌표는 처음 불러올 때 정해지므로, 판을 바꾸면 이 기기에 적어 두고 화면을 다시 불러온다.
 * 주소에 ?pack=chungnam 을 붙이면 그 판으로 바로 연다(검수용). */
import { PACKS } from '../packs';
import { nationUi } from '../packs/nation';
import { NATION } from '../packs/nationList';

const KEY = 'dongne-pack';

/** 판마다 화면에서만 쓰는 말들 (칸·규칙 자료는 src/packs 에 있다) */
export interface PackUi {
  /** 그림 폴더 (public 아래, 끝에 /) */
  img: string;
  /** 고장 이름: "○○ 여행 수첩", "○○ 한 바퀴" */
  region: string;
  /** 홈 화면 위 작은 글씨 */
  kick: string;
  /** 귀퉁이 칸 이름표 [큰 글씨, 작은 글씨] — 출발·무인도·축제·여행 순 */
  corners: [string, string][];
  /** 무인도·축제 칸 이름표에 쓸 긴 이름 */
  islandLabel: string;
  festName: string;
  /** 가운데 지도 위 지명 — 출발·무인도·축제·여행 순 */
  mapNames: (string | null)[];
  /** 폭이 좁은 판 테두리와 중앙 지도에서만 쓸 줄임말 */
  shortNames?: Record<string, string>;
  /** 두 줄로 나눌 때 끊는 자리 */
  splitAt: Record<string, number>;
  /** 도착 안내 음성 이름의 머리말 ('' = 당진편 arrive-<칸>, 'cn-' = cn-arrive-<칸>). 음성이 없으면 null */
  voice: string | null;
}

export const PACK_UI: Record<string, PackUi> = {
  dangjin: {
    img: 'img/dangjin/', region: '당진', kick: '당 진 편',
    corners: [['출발', '월급 받는 곳'], ['무인도', '난지도'], ['축제', '기지시줄다리기'], ['여행', '서해대교']],
    islandLabel: '무인도(난지도)', festName: '기지시줄다리기',
    mapNames: ['당진시청', '난지도', '기지시', '서해대교'],
    splitAt: { '당진제철소': 2, '대호지면': 3, '아미미술관': 2, '삼선산수목원': 3, '기지시줄다리기': 3, '무인도(난지도)': 3 },
    voice: '',
  },
  chungnam: {
    img: 'img/cn/', region: '충남', kick: '충 남 편',
    corners: [['출발', '내포신도시'], ['무인도', '격렬비열도'], ['축제', '보령머드축제'], ['여행', '천안아산역']],
    islandLabel: '무인도(격렬비열도)', festName: '보령머드축제',
    mapNames: ['내포신도시', '격렬비열도', '머드축제', '천안아산역'],
    splitAt: { '국립생태원': 2, '꽃지해수욕장': 2, '대천해수욕장': 2, '마애여래삼존상': 4, '보령머드축제': 2, '무인도(격렬비열도)': 3 },
    voice: 'cn-',
  },
  pyeongtaek: {
    img: 'img/pt/', region: '평택', kick: '평 택 편',
    corners: [['출발','평택시청'], ['무인도','평택호'], ['축제','평택농악'], ['여행','평택지제역']],
    islandLabel: '무인도(평택호)', festName: '평택농악',
    mapNames: ['평택시청','평택호','평택농악','평택지제역'],
    splitAt: { '평택호관광단지':3,'배다리생태공원':3,'웃다리문화촌':3,'진위천유원지':3 },
    voice: 'pt-',
  },
  seosan: {
    img:'img/ss/', region:'서산', kick:'서 산 편',
    corners:[['출발','서산시청'],['무인도','가로림만'],['축제','서산국화축제'],['여행','대산항']],
    islandLabel:'무인도(가로림만)', festName:'서산국화축제',
    mapNames:['서산시청','가로림만','국화축제','대산항'],
    splitAt:{'서산버드랜드':2,'마애여래삼존상':4,'서산한우목장':2,'유기방가옥':3,'서산동부시장':2},
    voice:'ss-',
  },
  suncheon: {
    img:'img/sc/', region:'순천', kick:'순 천 편',
    corners:[['출발','순천시청'],['무인도','솔섬'],['축제','순천만갈대축제'],['여행','순천역']],
    islandLabel:'무인도(솔섬)', festName:'순천만갈대축제',
    mapNames:['순천시청','솔섬','갈대축제','순천역'],
    splitAt:{'순천만국가정원':3,'순천드라마촬영장':5,'순천만갈대축제':3,'죽도봉공원':3,'고인돌공원':3},
    voice:'sc-',
  },
  gyeongju: {
    img:'img/gj/', region:'경주', kick:'경 주 편',
    corners:[['출발','경주시청'],['무인도','보문호'],['축제','신라문화제'],['여행','경주역']],
    islandLabel:'무인도(보문호)', festName:'신라문화제',
    mapNames:['경주시청','보문호','신라문화제','경주역'],
    splitAt:{'양남 주상절리':2,'문무대왕면':4,'문무대왕릉':4,'경주엑스포대공원':4,'국립경주박물관':4,
      '동궁과 월지':3,'신라문화제':2,'경주엑스포':2,'경주박물관':2},
    shortNames:{'경주엑스포대공원':'경주엑스포','국립경주박물관':'경주박물관'},
    voice:'gj-',
  },
  busan: {
    img:'img/bs/', region:'부산', kick:'부 산 편',
    corners:[['출발','부산시청'],['무인도','오륙도'],['축제','부산국제영화제'],['여행','부산역']],
    islandLabel:'무인도(오륙도)', festName:'부산국제영화제',
    mapNames:['부산시청','오륙도','영화의전당','부산역'],
    splitAt:{'감천문화마을':2,'임시수도기념관':4,'해운대해수욕장':3,'해동용궁사':2,'부산국제영화제':2,'용두산공원':3},
    shortNames:{'해운대해수욕장':'해운대','임시수도기념관':'임시수도'},
    voice:'bs-',
  },
  asan: {
    img:'img/as/', region:'아산', kick:'아 산 편',
    corners:[['출발','아산시청'],['무인도','신정호'],['축제','성웅 이순신축제'],['여행','천안아산역']],
    islandLabel:'무인도(신정호)', festName:'성웅 이순신축제',
    mapNames:['아산시청','신정호','이순신축제','천안아산역'],
    splitAt:{'공세리성당':3,'천년의 숲길':3,'곡교천 은행나무길':3,'세계꽃식물원':3,'온양 오일장':2,'온양민속박물관':4,'지중해마을':3,'외암민속마을':2,'성웅 이순신축제':2,'은행나무길':4,'민속박물관':2,'이순신축제':3},
    shortNames:{'곡교천 은행나무길':'은행나무길','온양민속박물관':'민속박물관'},
    voice:'as-',
  },
  gyeryong: {
    img:'img/gr/', region:'계룡', kick:'계 룡 편',
    corners:[['출발','계룡시청'],['무인도','입암저수지'],['축제','계룡군문화축제'],['여행','계룡역']],
    islandLabel:'무인도(입암저수지)', festName:'계룡군문화축제',
    mapNames:['계룡시청','입암저수지','군문화축제','계룡역'],
    splitAt:{'입암리유적공원':3,'향적산 치유의 숲':3,'신도내 주초석':3,'계룡산 천황봉':3,'병영체험관':2,'두계천생태공원':3,'계룡하늘소리길':2,'계룡군문화축제':2,'유적공원':2,'치유의 숲':3,'두계천공원':3,'하늘소리길':2,'엄사사거리':2},
    shortNames:{'입암리유적공원':'입암유적공원','향적산 치유의 숲':'치유의 숲','두계천생태공원':'두계천공원','계룡하늘소리길':'하늘소리길','계룡산 천황봉':'천황봉'},
    voice:'gr-',
  },
  gongju: {
    img:'img/gu/', region:'공주', kick:'공 주 편',
    corners:[['출발','공주시청'],['무인도','미르섬'],['축제','백제문화제'],['여행','공주역']],
    islandLabel:'무인도(미르섬)', festName:'백제문화제',
    mapNames:['공주시청','미르섬','백제문화제','공주역'],
    splitAt:{'정안천생태공원':3,'유구색동수국정원':4,'국립공주박물관':4,'우금치전적지':3,'석장리박물관':3,'백제문화제':2,'유구수국정원':2,'공주박물관':2,'정안천공원':3},
    shortNames:{'유구색동수국정원':'유구수국정원','국립공주박물관':'공주박물관','정안천생태공원':'정안천공원'},
    voice:'gu-',
  },
  nonsan: {
    img:'img/ns/', region:'논산', kick:'논 산 편',
    corners:[['출발','논산시청'],['무인도','탑정호'],['축제','논산딸기축제'],['여행','논산역']],
    islandLabel:'무인도(탑정호)', festName:'논산딸기축제',
    mapNames:['논산시청','탑정호','딸기축제','논산역'],
    splitAt:{'명재고택':2,'돈암서원':2,'강경젓갈시장':4,'강경근대거리':4,'백제군사박물관':4,'선샤인랜드':3,'화지중앙시장':2,'논산딸기축제':2,'군사박물관':2,'강경젓갈':2,'강경거리':2},
    shortNames:{'백제군사박물관':'군사박물관'},
    voice:'ns-',
  },
  boryeong: {
    img:'img/br/', region:'보령', kick:'보 령 편',
    corners:[['출발','보령시청'],['무인도','원산도'],['축제','보령머드축제'],['여행','대천역']],
    islandLabel:'무인도(원산도)', festName:'보령머드축제',
    mapNames:['보령시청','원산도','머드축제','대천역'],
    splitAt:{'무창포해수욕장':3,'죽도 상화원':3,'보령석탄박물관':4,'충청수영성':2,'천북굴단지':2,'보령해저터널':2,'한내돌다리':2,'대천해수욕장':2,'보령머드축제':2,'석탄박물관':2,'무창포':3},
    shortNames:{'무창포해수욕장':'무창포','보령석탄박물관':'석탄박물관'},
    voice:'br-',
  },
  samcheok: {
    img:'img/sk/', region:'삼척', kick:'삼 척 편',
    corners:[['출발','삼척시청'],['무인도','덕봉산'],['축제','정월대보름제'],['여행','삼척역']],
    islandLabel:'무인도(덕봉산)', festName:'정월대보름제',
    mapNames:['삼척시청','덕봉산','기줄다리기','삼척역'],
    splitAt:{'해상케이블카':2,'수로부인헌화공원':4,'삼척중앙시장':2,'척주동해비':2,'이사부사자공원':3,'정월대보름제':2,
      '수로부인공원':4,'이사부공원':3},
    shortNames:{'수로부인헌화공원':'수로부인공원','이사부사자공원':'이사부공원'},
    voice:'sk-',
  },
  cheonan: {
    img:'img/ca/', region:'천안', kick:'천 안 편',
    corners:[['출발','천안시청'],['무인도','천호지'],['축제','천안흥타령춤축제'],['여행','천안역']],
    islandLabel:'무인도(천호지)', festName:'천안흥타령춤축제',
    mapNames:['천안시청','천호지','흥타령춤축제','천안역'],
    splitAt:{'태학산자연휴양림':3,'독립기념관':2,'병천순대거리':2,'유관순열사사적지':5,'홍대용과학관':3,
      '성성호수공원':2,'천안종합운동장':4,'뚜쥬루 빵돌가마마을':3,'천안삼거리':2,'천안호두과자':2,'천안흥타령춤축제':5},
    shortNames:{'뚜쥬루 빵돌가마마을':'빵돌가마마을','태학산자연휴양림':'태학산휴양림',
      '유관순열사사적지':'유관순사적지','천안종합운동장':'종합운동장'},
    voice:'ca-',
  },
  seoul: {
    img:'img/sl/', region:'서울', kick:'서 울 편',
    corners:[['출발','서울시청'],['무인도','밤섬'],['축제','서울세계불꽃축제'],['여행','서울역']],
    islandLabel:'무인도(밤섬)', festName:'서울세계불꽃축제',
    mapNames:['서울시청','밤섬','불꽃축제','서울역'],
    splitAt:{'남산서울타워':2,'동대문디자인플라자':6,'롯데월드타워':2,'국립중앙박물관':4,'서울월드컵경기장':5,'북촌한옥마을':2,'국회의사당':2,'서울식물원':2,'서울세계불꽃축제':4},
    voice:'sl-',
  },
  daejeon: {
    img:'img/dj/', region:'대전', kick:'대 전 편',
    corners:[['출발','대전시청'],['무인도','대청호'],['축제','대전 0시 축제'],['여행','대전역']],
    islandLabel:'무인도(대청호)', festName:'대전 0시 축제',
    mapNames:['대전시청','대청호','0시 축제','대전역'],
    splitAt:{'계족산 황톳길':3,'대전월드컵경기장':5,'엑스포다리':3,'국립중앙과학관':4,'한밭수목원':2,'대전오월드':2,'옛 충남도청':4,'대전 0시 축제':5},
    voice:'djn-',
  },
  ...Object.fromEntries(Object.entries(NATION).map(([id, { city }]) => [id, nationUi(city)])),
};

function pick(): string {
  try {
    const q = new URLSearchParams(location.search).get('pack');
    if (q && PACKS[q] && PACK_UI[q]) return q;
    const s = localStorage.getItem(KEY);
    if (s && PACKS[s] && PACK_UI[s]) return s;
  } catch { /* 사생활 보호 모드 */ }
  return 'dangjin';
}

export const packId = pick();
export const packUi = PACK_UI[packId];
export const PACK_LIST = Object.keys(PACK_UI).map((id) => ({ id, name: PACKS[id].name }));

/** 판 바꾸기: 적어 두고 다시 불러온다 */
export function setPack(id: string, remember = true): void {
  if (id === packId || !PACK_UI[id]) return;
  try { if (remember) localStorage.setItem(KEY, id); } catch { /* 저장이 안 되면 주소로 넘긴다 */ }
  const u = new URL(location.href);
  const local = u.searchParams.get('local'); // 시험용 같은 브라우저 방은 그대로 둔다
  const flags = ['render','fps','quality','res','construction'].map(key => [key,u.searchParams.get(key)] as const);
  u.search = '';
  for(const [key,value] of flags) if(value) u.searchParams.set(key,value);
  if (local) u.searchParams.set('local', local);
  let saved = false;
  try { saved = remember && localStorage.getItem(KEY) === id; } catch { /* */ }
  if (!saved || 'bichumReady' in window) u.searchParams.set('pack', id);
  if ('bichumReady' in window) {
    const change = new CustomEvent('dongne:change-board', { detail: {} });
    window.dispatchEvent(change);
    try {
      history.replaceState(change.detail, '', u.toString());
      location.reload();
      return;
    } catch { /* If navigation state is unavailable, the URL still names the board. */ }
  }
  location.href = u.toString();
}
