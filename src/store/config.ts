/**
 * 스토어 앱(구글 플레이, 나중에 앱스토어) 설정을 읽는 곳.
 * 값은 모두 store.config.json 한 파일에 있다. 광고 계정·상품이 생기면 그 파일만 고치면 된다.
 * 안드로이드 빌드(android/app/build.gradle)도 같은 파일에서 광고 앱 ID를 읽는다.
 */
import raw from './store.config.json';
import type { StoreConfig } from './rules';

// JSON의 글자 값을 정해진 값 묶음으로 본다. 값이 맞는지는 rules.test.ts가 확인한다
export const STORE = raw as unknown as StoreConfig;
