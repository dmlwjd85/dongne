/* 살아 있는 판 화면(app.js)이 쓰는 규칙 엔진 묶음.
 * 규칙 계산은 모두 src/engine 이 하고, 화면은 window.DN 으로 받아 쓴다. */
import * as E from '../engine/engine';
import * as R from '../engine/rules';
import { botAction, BOT_LEVEL_NAMES } from '../engine/ai';
import * as SK from '../engine/skills';
import { PACKS } from '../packs';
import * as busanTour from '../packs/busan/tour';
import * as gyeongjuTour from '../packs/gyeongju/tour';
import * as samcheokTour from '../packs/samcheok/tour';
import * as gyeryongTour from '../packs/gyeryong/tour';
import * as nonsanTour from '../packs/nonsan/tour';
import * as asanTour from '../packs/asan/tour';
import * as boryeongTour from '../packs/boryeong/tour';
import * as gongjuTour from '../packs/gongju/tour';
import * as cheonanTour from '../packs/cheonan/tour';
import * as seoulTour from '../packs/seoul/tour';
import * as daejeonTour from '../packs/daejeon/tour';
import * as chungnamTour from '../packs/chungnam/tour';
import * as pyeongtaekTour from '../packs/pyeongtaek/tour';
import * as suncheonTour from '../packs/suncheon/tour';
import * as seosanTour from '../packs/seosan/tour';
import * as TOUR_DJ from '../packs/dangjin/tour';
import { packId, packUi } from './packsel';
import { nationTour } from '../packs/nation';
import { NATION } from '../packs/nationList';
import * as FX from '../ui/fx';
import * as TR from '../ui/toll-rise';
import { seatColor, esc } from '../ui/text';
import { CHARACTERS, charById } from '../characters';
import { SEASONS, seasonOf, seasonSpan, Weather } from './season';
import { AudioMix, arrivalOf, buyLine, guideLine, gradeOf } from '../voice/audio';

const audio = new AudioMix(import.meta.env.BASE_URL, [...__AUDIO__, ...(__GUIDE__.match(/.{7}/g) ?? []).map((m) => `voice/g/${m}.mp3`)]);
// 캐릭터 한마디는 당진편에만 있다. 계절 명소가 없는 판은 빈 자료로 돈다
const nation = NATION[packId];
const cityTours: Partial<Record<string, typeof cheonanTour>> = { gongju: gongjuTour, boryeong: boryeongTour, asan: asanTour, nonsan: nonsanTour, gyeryong: gyeryongTour, samcheok: samcheokTour, busan: busanTour, gyeongju: gyeongjuTour, cheonan: cheonanTour, daejeon: daejeonTour, seoul: seoulTour, chungnam: chungnamTour, pyeongtaek: pyeongtaekTour, suncheon: suncheonTour, seosan: seosanTour };
const TOUR = packId === 'dangjin' ? TOUR_DJ : { ...TOUR_DJ, STORIES: {}, SEASON_SPOTS: [[], [], [], []],
  ...(nation ? nationTour(nation.city) : cityTours[packId]), CHAR_TILES: {}, charLine: () => null };
// 도착 안내의 이름: 당진편 arrive-<칸>, 다른 판은 <머리말>arrive-<칸> (예: cn-arrive-5)
const arrive = (tile: number) => arrivalOf(packUi.voice, PACKS[packId].tiles[tile]?.kind, tile);

(window as unknown as { DN: unknown }).DN = { E, R, SK, botAction, BOT_LEVEL_NAMES, TOUR, pack: PACKS[packId], ui: packUi, FX, TR, seatColor, esc, CHARACTERS, charById, audio, arriveLine: arrive, buyLine, guideLine, gradeOf, SEASONS, seasonOf, seasonSpan, Weather };
