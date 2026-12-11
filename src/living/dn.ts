/* 살아 있는 판 화면(app.js)이 쓰는 규칙 엔진 묶음.
 * 규칙 계산은 모두 src/engine 이 하고, 화면은 window.DN 으로 받아 쓴다. */
import * as E from '../engine/engine';
import * as R from '../engine/rules';
import { botAction, BOT_LEVEL_NAMES } from '../engine/ai';
import { dangjin } from '../packs/dangjin/index';
import * as TOUR from '../packs/dangjin/tour';
import * as FX from '../ui/fx';
import { seatColor, esc } from '../ui/text';
import { CHARACTERS, charById } from '../characters';
import { SEASONS, seasonOf, seasonSpan, Weather } from './season';
import { AudioMix, arriveLine, buyLine, guideLine, gradeOf } from '../voice/audio';

const audio = new AudioMix(import.meta.env.BASE_URL, __AUDIO__);

(window as unknown as { DN: unknown }).DN = { E, R, botAction, BOT_LEVEL_NAMES, TOUR, pack: dangjin, FX, seatColor, esc, CHARACTERS, charById, audio, arriveLine, buyLine, guideLine, gradeOf, SEASONS, seasonOf, seasonSpan, Weather };
