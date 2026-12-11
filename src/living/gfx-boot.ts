/* 약한 기기에서 무거운 연출을 끄는 '화면 가볍게' 모드를 화면 코드보다 먼저 켠다 (app.js는 window.GFX로 읽는다) */
import { cycleGfx, gfxLabel, initGfx, isLite, onGfxChange } from '../gfx';

(window as unknown as { GFX: unknown }).GFX = { isLite, cycleGfx, gfxLabel, onGfxChange };
initGfx();
