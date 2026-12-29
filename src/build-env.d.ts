/** 빌드 시각(버전 표시용). vite.config.ts의 define에서 넣는다 */
declare const __BUILD__: string;
/** public/voice·bgm 에 있는 mp3 목록 (vite.config.ts) */
declare const __AUDIO__: string[];
/** public/voice/g 에 있는 안내원 녹음의 지문을 이어 붙인 것 (하나에 7자, vite.config.ts) */
declare const __GUIDE__: string;
