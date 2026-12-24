/* 전국 여행 지도에 놓이는 도시 86곳과 도시를 묶은 권역 8곳.
 * 판이 아직 없는 도시도 미리 적어 둔다. src/packs 에 같은 id 로 판을 등록하면
 * 지도·찾기·포인트 개방에 저절로 들어간다(따로 고칠 코드 없음).
 * 여기 없는 고장(군 등)의 판을 만들 때만 인구와 함께 한 줄을 더한다. points.test.ts 가 빠진 판을 잡는다. */
import { PACKS } from '../packs';
import { CITY_AT, TOWNS } from './towns';

export type RegionId = 'north' | 'south' | 'gangwon' | 'chungcheong' | 'gyeongbuk' | 'jeolla' | 'gyeongnam' | 'jeju';

export interface Place {
  id: string;
  name: string;
  region: RegionId;
  /** 그림 지도(public/img/korea.webp) 위 위치, 백분율 */
  x: number;
  y: number;
  /** 주민등록 인구(명). 도시를 여는 값이 여기서 나온다 */
  population: number;
  /** 대표 명소. 판이 없는 동안 카드에 한 줄로 보여 준다 */
  spot: string;
}

/** 권역 이름과 전국 지도에서 이름표를 놓을 자리(백분율) */
export const REGIONS: { id: RegionId; name: string; x: number; y: number }[] = [
  { id: 'north', name: '수도권 북부', x: 36, y: 11 },
  { id: 'south', name: '수도권 남부', x: 38, y: 25.5 },
  { id: 'gangwon', name: '강원', x: 65, y: 18 },
  { id: 'chungcheong', name: '충청', x: 42, y: 40 },
  { id: 'gyeongbuk', name: '대구·경북', x: 65, y: 38 },
  { id: 'jeolla', name: '전라', x: 36, y: 59 },
  { id: 'gyeongnam', name: '부산·경남', x: 63, y: 57 },
  { id: 'jeju', name: '제주', x: 32, y: 91 },
];

/* 인구: 행정안전부 주민등록 인구통계(jumin.mois.go.kr), 2026년 11월 말, 등록구분 전체. 2026-12-24에 옮겨 적었다.
 * 광주는 전남광주통합특별시의 동구·서구·남구·북구·광산구를 더한 값이고, 충남은 도 전체 인구다. */
const rows: Record<RegionId, [id: string, name: string, x: number, y: number, population: number, spot: string][]> = {
  north: [
    ['seoul', '서울', 38.4, 17, 9_267_084, '남산서울타워'],
    ['incheon', '인천', 34.5, 19.5, 3_072_459, '인천 차이나타운'],
    ['gimpo', '김포', 34.7, 16.4, 483_716, '애기봉평화생태공원'],
    ['paju', '파주', 35.6, 13.7, 538_800, '임진각'],
    ['goyang', '고양', 36.3, 15.5, 1_055_391, '행주산성'],
    ['yangju', '양주', 39.5, 13.3, 299_906, '회암사지'],
    ['dongducheon', '동두천', 39.8, 11.3, 85_998, '소요산'],
    ['pocheon', '포천', 41.8, 11.6, 140_125, '비둘기낭 폭포'],
    ['uijeongbu', '의정부', 39.3, 14.1, 462_302, '부대찌개거리'],
    ['guri', '구리', 40.7, 16.7, 188_059, '동구릉'],
    ['namyangju', '남양주', 42, 16.1, 727_388, '정약용유적지'],
    ['hanam', '하남', 41.9, 17.9, 327_126, '이성산성'],
    ['bucheon', '부천', 35.4, 18.4, 753_300, '한국만화박물관'],
  ],
  south: [
    ['gwangmyeong', '광명', 36.8, 18.8, 303_494, '광명동굴'],
    ['anyang', '안양', 38.1, 20.6, 562_219, '안양예술공원'],
    ['gwacheon', '과천', 38.6, 19.8, 81_276, '서울대공원'],
    ['gunpo', '군포', 37.8, 21.3, 248_585, '수리산'],
    ['uiwang', '의왕', 38.3, 21.7, 168_303, '철도박물관'],
    ['ansan', '안산', 36.3, 22.3, 608_021, '시화호조력발전소'],
    ['siheung', '시흥', 35.9, 21, 515_953, '오이도'],
    ['suwon', '수원', 39.4, 23.6, 1_186_468, '수원 화성'],
    ['seongnam', '성남', 40.6, 20.1, 897_628, '판교테크노밸리'],
    ['yongin', '용인', 41.6, 24.1, 1_088_278, '에버랜드'],
    ['hwaseong', '화성', 36.4, 25.1, 1_002_350, '융건릉'],
    ['osan', '오산', 40.2, 25.8, 257_161, '독산성'],
    ['pyeongtaek', '평택', 40.5, 28.4, 628_167, '진위천유원지'],
    ['anseong', '안성', 43.3, 28.5, 199_597, '칠장사'],
    ['icheon', '이천', 45.4, 23.7, 227_564, '예스파크'],
    ['yeoju', '여주', 48.4, 23.4, 112_994, '세종대왕릉'],
    ['gwangjugg', '광주(경기)', 42.6, 20.2, 402_165, '남한산성'],
  ],
  gangwon: [
    ['chuncheon', '춘천', 49.9, 12.8, 284_719, '남이섬'],
    ['wonju', '원주', 52.7, 22.8, 366_183, '치악산'],
    ['gangneung', '강릉', 67.2, 15.4, 205_388, '오죽헌'],
    ['donghae', '동해', 69.3, 19.9, 85_387, '무릉계곡'],
    ['taebaek', '태백', 69, 26.5, 36_561, '검룡소'],
    ['sokcho', '속초', 61.9, 7.4, 78_751, '설악산'],
    ['samcheok', '삼척', 70.3, 21.6, 59_909, '죽서루'],
  ],
  chungcheong: [
    ['cheongju', '청주', 46.4, 36.1, 861_805, '고인쇄박물관'],
    ['chungju', '충주', 52.7, 29.5, 205_032, '중앙탑'],
    ['jecheon', '제천', 56.7, 26.9, 127_669, '의림지'],
    ['sejong', '세종', 43.3, 39.4, 390_734, '정부세종청사'],
    ['daejeon', '대전', 44.5, 42, 1_442_945, '성심당'],
    ['chungnam', '충남', 34, 38.5, 2_140_872, '무령왕릉'],
    ['cheonan', '천안', 42, 32.5, 667_381, '천안호두과자'],
    ['gongju', '공주', 40.8, 39.8, 99_321, '무령왕릉'],
    ['boryeong', '보령', 32.9, 41.8, 90_708, '대천해수욕장'],
    ['asan', '아산', 39.6, 32.9, 368_247, '외암민속마을'],
    ['seosan', '서산', 30, 34.5, 170_488, '마애여래삼존상'],
    ['nonsan', '논산', 40.3, 44.7, 105_438, '관촉사'],
    ['gyeryong', '계룡', 42.5, 43.2, 45_926, '사계고택'],
    ['dangjin', '당진', 33, 31.5, 172_461, '왜목마을'],
  ],
  gyeongbuk: [
    ['daegu', '대구', 61.5, 50.7, 2_344_141, '서문시장'],
    ['pohang', '포항', 73.3, 47.8, 486_643, '호미곶 해맞이광장'],
    ['gyeongju', '경주', 71.2, 50.8, 241_974, '불국사'],
    ['gimcheon', '김천', 55, 45.7, 131_986, '직지사'],
    ['andong', '안동', 64.3, 37.7, 151_125, '하회마을'],
    ['gumi', '구미', 58.2, 46.1, 402_750, '금오산'],
    ['yeongju', '영주', 62.9, 33.2, 95_825, '부석사'],
    ['yeongcheon', '영천', 66.9, 48.7, 92_969, '보현산천문대'],
    ['sangju', '상주', 55.8, 40.7, 88_464, '경천대'],
    ['mungyeong', '문경', 56.3, 37.3, 64_574, '고모산성'],
    ['gyeongsan', '경산', 63.4, 51.6, 262_372, '갓바위'],
  ],
  jeolla: [
    ['jeonju', '전주', 40.8, 51.4, 616_983, '전주한옥마을'],
    ['gunsan', '군산', 34.8, 48.6, 255_593, '군산근대역사박물관'],
    ['iksan', '익산', 38.1, 49, 266_243, '미륵사지'],
    ['jeongeup', '정읍', 36.4, 56.4, 100_322, '내장산'],
    ['namwon', '남원', 44.4, 59.8, 73_169, '광한루원'],
    ['gimje', '김제', 36.9, 51.7, 81_205, '금산사'],
    ['gwangju', '광주', 36, 64.7, 1_379_524, '무등산'],
    ['mokpo', '목포', 28.6, 71.4, 198_218, '유달산'],
    ['yeosu', '여수', 48.4, 72.1, 258_922, '오동도'],
    ['suncheon', '순천', 46, 68.7, 272_947, '순천만국가정원'],
    ['naju', '나주', 33.5, 67.6, 116_573, '금성관'],
    ['gwangyang', '광양', 49, 68.9, 156_296, '광양매화마을'],
  ],
  gyeongnam: [
    ['busan', '부산', 65.9, 63.7, 3_224_242, '해운대해수욕장'],
    ['ulsan', '울산', 71, 56.9, 1_085_794, '태화강 국가정원'],
    ['changwon', '창원', 60.3, 62.7, 983_979, '진해해양공원'],
    ['jinju', '진주', 54, 64, 333_164, '진주성'],
    ['tongyeong', '통영', 57.3, 69.6, 115_589, '세병관'],
    ['sacheon', '사천', 53.6, 67.4, 107_865, '사천바다케이블카'],
    ['gimhae', '김해', 63.2, 62.8, 533_221, '수로왕릉'],
    ['miryang', '밀양', 62, 57.7, 97_922, '얼음골'],
    ['geoje', '거제', 59.5, 69.1, 228_375, '해금강'],
    ['yangsan', '양산', 65.6, 60.9, 360_893, '통도사'],
  ],
  jeju: [
    ['jeju', '제주', 32.1, 90.5, 483_816, '용두암'],
    ['seogwipo', '서귀포', 32.1, 95.7, 177_991, '한라산'],
  ],
};

export const PLACES: Place[] = REGIONS.flatMap(({ id: region }) =>
  rows[region].map(([id, name, x, y, population, spot]) => ({ id, name, region, x, y, population, spot })));

const byId = new Map(PLACES.map((p) => [p.id, p]));
export const placeOf = (id: string): Place | undefined => byId.get(id);
export const placesIn = (region: RegionId): Place[] => PLACES.filter((p) => p.region === region);

/** 충남 판은 시가 아니라 도 전체를 담는다 */
export const PROVINCE = 'chungnam';
/** 사는 곳으로 고를 수 있는 곳: 도시 85곳과 군 76곳. 군은 이름이 곧 id 다 */
export interface Town { id: string; name: string; region: RegionId; x: number; y: number; lon: number; lat: number; population: number }
/** 인구가 10만 명을 넘는 군(행정안전부 주민등록 인구, 2026년 11월). 나머지 군은 모두 10만 명이 안 되어 어림값만 둔다 */
const BIG_TOWNS: Record<string, number> = { 양평군: 126_883, 칠곡군: 103_260, 홍성군: 102_244, 완주군: 100_803 };
const SMALL_TOWN = 50_000;
export const TOWN_LIST: Town[] = [...PLACES.filter((p) => p.id !== PROVINCE)
  .map(({ id, name, region, x, y, population }) => ({ id, name, region, x, y, population, lon: CITY_AT[id][0], lat: CITY_AT[id][1] })),
...TOWNS.map(([name, region, x, y, lon, lat]) => ({ id: name, name, region, x, y, lon, lat, population: BIG_TOWNS[name] ?? SMALL_TOWN }))];
const townById = new Map(TOWN_LIST.map((t) => [t.id, t]));
export const townOf = (id: string): Town | undefined => townById.get(id);

/** 게임판이 만들어진 도시인가 */
export const built = (id: string): boolean => Object.hasOwn(PACKS, id);

const HEAD = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
const heads = (text: string) => [...text].map((ch) => {
  const n = ch.charCodeAt(0) - 0xac00;
  return n >= 0 && n < 11172 ? HEAD[Math.floor(n / 588)] : ch;
}).join('');

/** 이름으로 찾기: "수원", "수", 첫소리 "ㅅㅇ" 모두 된다 */
export function findPlaces(query: string): Place[] {
  const q = query.replace(/\s/g, '');
  if (!q) return PLACES;
  return PLACES.filter(matches(q));
}
const matches = (q: string) => {
  const byHead = /^[ㄱ-ㅎ]+$/.test(q);
  return (p: { name: string }) => (byHead ? heads(p.name) : p.name).includes(q);
};
/** 광역시에 속한 군. 이 이름으로 찾으면 그 광역시가 나온다 */
const IN_METRO: Record<string, string> = { 강화군: 'incheon', 옹진군: 'incheon', 기장군: 'busan', 달성군: 'daegu', 군위군: 'daegu', 울주군: 'ulsan' };
/** 사는 곳 찾기: "성남시"처럼 시를 붙여 써도 된다 */
export function findTowns(query: string): Town[] {
  const q = query.replace(/\s/g, '').replace(/(.{2,}?)(특별자치시|특별시|광역시|시)$/, '$1');
  if (!q) return TOWN_LIST;
  const metro = new Set(Object.keys(IN_METRO).filter((name) => matches(q)({ name })).map((name) => IN_METRO[name]));
  const hit = matches(q);
  return TOWN_LIST.filter((t) => hit(t) || metro.has(t.id));
}

/** 두 자리 사이의 직선거리(km) */
export function kmBetween([lon1, lat1]: [number, number], [lon2, lat2]: [number, number]): number {
  const rad = Math.PI / 180, dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLon / 2) ** 2;
  return 12_742 * Math.asin(Math.sqrt(h));
}
/** 사는 곳에서 도시까지의 거리(km) */
export const kmFrom = (home: Town, city: string): number => (home.id === city ? 0 : kmBetween([home.lon, home.lat], CITY_AT[city]));
