/**
 * 구글 로그인 자리.
 *
 * 지금은 꺼져 있다(store.config.json의 signIn.enabled = false). 이유:
 * - 인앱결제는 기기의 플레이스토어 계정에 저절로 묶여서, 사거나 되살리는 데 로그인이 필요 없다.
 * - 구글 플레이 가족 정책: 어린이만 대상인 앱에는 구글 계정 로그인을 넣을 수 없고, 어린이와 그 위 연령이
 *   함께 쓰는 앱은 나이를 확인하는 화면을 지나 어른으로 확인된 사람에게만 보여 줄 수 있다.
 *
 * 켜는 순서 (대상 연령을 정한 뒤, docs/스토어-출시.md 참고):
 * 1. 로그인 플러그인을 넣고 SignInProvider를 구현해 setSignInProvider()로 끼운다.
 * 2. store.config.json에서 signIn.enabled를 true로, audience를 정한 값으로 바꾼다.
 * 3. 로그인으로 무엇을 할지(예: 기록 이어하기)를 화면에 붙인다.
 */
import { STORE } from './config';
import { signInAllowed } from './rules';

export interface Account {
  /** 계정을 가리키는 값 (이메일이 아닌 식별자) */
  id: string;
  /** 화면에 보일 이름 */
  name: string;
}

export interface SignInProvider {
  signIn(): Promise<Account | null>;
  signOut(): Promise<void>;
  current(): Promise<Account | null>;
}

let provider: SignInProvider | null = null;

/** 실제 로그인 방법을 끼운다 (구글 로그인 플러그인을 넣은 뒤) */
export function setSignInProvider(p: SignInProvider): void {
  provider = p;
}

/** 로그인 단추를 보여 줘도 되는지: 설정에서 켰고, 대상 연령 규칙에 맞고, 로그인 방법이 끼워져 있을 때만 */
export function signInAvailable(confirmedAdult = false): boolean {
  return provider !== null && signInAllowed(STORE, confirmedAdult);
}

export async function signIn(confirmedAdult = false): Promise<Account | null> {
  return signInAvailable(confirmedAdult) ? provider!.signIn() : null;
}
export async function signOut(): Promise<void> {
  await provider?.signOut();
}
export async function currentAccount(): Promise<Account | null> {
  return provider ? provider.current() : null;
}
