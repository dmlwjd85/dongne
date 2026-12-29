# 동네방네 Google Play 등록 안내

신규 앱 ID는 `com.jjaem.dongne`, 최초 버전은 1.0.0(1)이다. Android 8.0(API 26) 이상에서 실행하도록 빌드하며 대상은 Android 16(API 36)이다. 앱에 그림과 음성을 모두 담는다. 그림만 500MB가 넘어 본체 한도(500MB)에 담을 수 없으므로 `cityart` 묶음에 따로 담고, 설치할 때 함께 내려받게 한다. 멀티플레이와 상품 조회에는 네트워크가 필요하다.

전국 시 이상 85곳과 충남편, 모두 86개 판이 있다. 사는 도시는 무료로 열리고 나머지는 이겨서 모은 포인트로 연다. 포인트는 돈으로 팔지 않는다. 수익은 보상형 광고, 혼자 하기와 시티투어의 결과 화면 뒤에 가끔 나오는 전면 광고, '광고 제거' 1회 결제로 받는다. 배너는 넣지 않는다.

## 앱 식별자와 제출 파일

| 항목 | 동네방네 |
|---|---|
| 앱 이름 | 동네방네 |
| Application ID와 Java 네임스페이스 | `com.jjaem.dongne` |
| Google Play 결제 상품을 등록할 앱 | `com.jjaem.dongne` |
| Play 제출 형식 | Android App Bundle (AAB) |

동네방네와 보드게임월드는 별도 앱이다. 동네방네 상품과 프로모션 코드는 동네방네의 Play Console에서 관리한다. 구매 내역은 설치된 앱의 패키지명과 일치할 때만 인정한다. 최초 업로드 전에 AAB의 최종 매니페스트에서 패키지명을 확인한다. 다른 패키지로 만든 기존 파일은 제출하지 않는다.

## 첫 등록

1. Play Console에서 무료 게임을 만들고 내부 테스트 트랙에 서명된 AAB를 올린다. Play 앱 서명을 사용하고 앱 서명 키는 Google에서 생성하도록 선택한다. 업로드 키와 배포용 앱 서명 키를 구분한다.
2. 일회성 제품을 아래 ID로 만들고 한국에서 무제한 사용이 가능한 일반 구매 옵션을 활성화한다. 앱은 Play가 돌려준 표시 가격을 사용한다. 상품은 소비하지 않는다. 표의 가격은 출시 제안이다.

| 상품 ID | 상품 이름 | 가격 | 상태 |
|---|---|---|---|
| dongne_remove_ads | 광고 제거 | 2,900원 | 신규 판매 |
| city_chungnam | 충남편 영구 이용권 | 2,900원 | 기존 구매 복원용. 신규 판매는 중단해도 된다 |
| city_pyeongtaek | 평택편 영구 이용권 | 2,900원 | 기존 구매 복원용 |
| city_suncheon | 순천편 영구 이용권 | 2,900원 | 기존 구매 복원용 |
| city_seosan | 서산편 영구 이용권 | 2,900원 | 기존 구매 복원용 |
| city_daejeon | 대전편 영구 이용권 | 2,900원 | 기존 구매 복원용 |
| city_seoul | 서울편 영구 이용권 | 2,900원 | 기존 구매 복원용 |

예전 지역팩을 하나라도 구매했거나 복원한 계정은 자동으로 광고 제거 혜택을 받는다. 기존 상품을 Play Console에서 바로 삭제하면 복원이 안 될 수 있으니, 판매만 중지하고 상품 ID는 남겨 둔다.

3. 내부 테스터와 라이선스 테스터를 등록하고 Play에서 설치한다. 직접 배포한 APK와 Play판의 서명은 다를 수 있다. 이 경우 직접 설치한 APK를 지운 뒤 설치한다. 삭제하면 로컬 여행 수첩이 초기화될 수 있다.
4. 사는 도시 고르기와 포인트로 도시 열기, 방 만들기, 선택형 보상형 광고, 광고 제거 구매·복원, 기존 지역팩 구매자의 도시 개방과 광고 제거, 대기·취소·승인·환불·재설치 후 복원을 확인한다. 코드 발행은 Play를 통한 수익 창출 → 프로모션 코드에서 해당 제품을 골라 진행한다. 앱의 코드 사용 버튼은 Play의 코드 교환 페이지를 연다. 활성화 뒤 앱으로 복귀하거나 구매 복원을 누른다. 비구독 일회용 코드 한도는 모든 상품 합계 분기당 500개다.
5. 스토어 등록정보·스크린샷·연락처·개인정보처리방침(공개 URL과 앱 내 안내)·데이터 보안·콘텐츠 등급·대상 연령·광고 여부를 실제 운영 기준으로 완성한다. 이번 구조에서는 **광고 포함**으로 선언해야 한다. 온라인 방은 Firebase 익명 인증 및 Realtime Database로 참가자 이름과 판 상태를 처리한다. 개인 계정에 요구되는 비공개 테스트, 어린이 대상 가족 정책, 음원·음성·그림 사용 조건도 확인한 뒤 프로덕션 심사를 신청한다.

## AdMob

기본값은 Google 공식 테스트 ID다. 실서비스 전환은 `android/admob.properties` 한 파일만 바꾸거나, 아래 환경 변수를 넣으면 된다.

| 설정 | 파일 키 | 환경 변수 | 테스트 기본값 |
|---|---|---|---|
| 앱 ID | `appId` | `DONGNE_ADMOB_APP_ID` | `ca-app-pub-3940256099942544~3347511713` |
| 보상형 광고 단위 | `rewardedUnitId` | `DONGNE_ADMOB_REWARDED_UNIT_ID` | `ca-app-pub-3940256099942544/5224354917` |
| 전면 광고 단위 | `interstitialUnitId` | `DONGNE_ADMOB_INTERSTITIAL_UNIT_ID` | `ca-app-pub-3940256099942544/1033173712` |
| 아동 대상 처리 | `childDirected` | `DONGNE_ADMOB_CHILD_DIRECTED` | `true` |
| 최대 광고 등급 | `maxAdContentRating` | `DONGNE_ADMOB_MAX_RATING` | `G` |
| 비맞춤형 광고 | `nonPersonalized` | `DONGNE_ADMOB_NON_PERSONALIZED` | `true` |

보상형 광고는 홈 화면, 시티투어 결과, 여행 수첩, 대국 종료 화면에서 플레이어가 직접 누를 때만 나온다. 전면 광고가 나오는 조건은 `src/living/ad-frequency.ts`에 있다. 보상은 숨은 이야기나 응원 문구이며 주사위·돈·승패는 바꾸지 않는다.

## 앱과 웹의 차이

- 도시 개방 규칙은 웹과 앱이 같고, 웹은 광고 SDK가 없어도 그대로 동작한다. `?pack=seosan&mode=auto`는 훈수 관전, `?pack=seosan&promo=1`은 지역 홍보 연속 재생이다.
- 앱은 Play Billing 8.3.0으로 비소모성 구매 내역을 조회하고 구매 완료 건을 승인한다. 게임 화면에 토큰을 전달하지 않는다. 광고 제거 여부는 현재 기기의 Play 조회 결과를 사용한다. 서버에서 토큰을 재검증하지는 않는다.
- 웹 배포가 이미 설치한 앱을 바꾸지 않는다. 앱 업데이트마다 버전 코드를 올리고 새 AAB를 등록한다.

## 앱 파일 만들기와 서명

버전 코드와 이름은 `app/build.gradle`에 적는다. 버전 코드는 플레이 콘솔에 올린 적 있는 가장 큰 수보다 커야 한다. 스토어에 올리는 일은 사람이 한다.

1. 저장소의 Actions 탭 → **Android app** → Run workflow. 6분쯤 걸린다. Artifacts에 `dongne-app`(서명 전 앱 파일)과 `dongne-sign`(노트북으로 보낼 작은 폴더)이 나온다. `…-unsigned.aab`는 스토어에 올릴 수 없다.
2. `dongne-sign`을 노트북에 풀고 **SIGN.bat**를 두 번 눌러 업로드 키 비밀번호를 넣는다. `UPLOAD.RSA`가 생긴다. 키는 드라이브의 `앱 출시 파일 > Play 업로드 키 (v2) > dongne`에 있는 `com.jjaem.dongne-upload-v2.p12`를 그 자리에서 읽는다. 키와 비밀번호는 노트북 밖으로 나가지 않는다.
3. **Android app sign** → Run workflow에 1번의 실행 번호와 `UPLOAD.RSA`를 base64로 바꾼 글을 넣는다. 인증서를 확인한 뒤 `dongne-app-signed`에 `…-signed.aab`를 만든다. 이 파일을 플레이 콘솔에 올린다.

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("UPLOAD.RSA 경로")) | Set-Clipboard   # 3번에 붙여 넣을 글
```

업로드 키 인증서의 SHA256은 `BA:49:8B:7E:A1:5D:23:50:0F:A5:6A:10:BE:5B:56:32:CF:D1:54:13:7B:5D:32:B9:FE:B0:7B:9A:63:98:41:0E`이다(`sign/upload_certificate_v2.pem`). 콘솔의 업로드 키 인증서와 같아야 올라간다. 도구는 `sign/sign.sh` 하나이고, 키메라 디펜스와 같은 방식이다.

### 내 컴퓨터에서 만들기

JDK 17, Android SDK 36, Build Tools 35.0.0, Node.js 20 이상을 준비한다. 저장소 최상위에서 `npm ci`, `npm test`를 실행한 뒤 아래 명령을 쓴다.

```sh
(cd android && ./gradlew :app:bundleRelease)
python3 scripts/app-bundle-check.py android/app/build/outputs/bundle/release/app-release.aab   # 크기 한도와 빠진 파일
```

DONGNE_KEYSTORE(키 파일 절대 경로), DONGNE_KEY_ALIAS, DONGNE_STORE_PASSWORD, DONGNE_KEY_PASSWORD 환경 변수가 있으면 그 키로 서명한다. 키와 비밀번호는 Git, 빌드 로그, 배포 폴더에 넣지 않는다. `assembleDebug`로 만든 APK에는 그림 묶음이 들어가지 않으므로, 기기 확인은 플레이 콘솔의 내부 테스트로 한다.

- [프로모션 코드](https://support.google.com/googleplay/android-developer/answer/6321495?hl=ko)
- [Play 앱 서명](https://support.google.com/googleplay/android-developer/answer/9842756?hl=ko)
- [결제 테스트](https://developer.android.com/google/play/billing/test?hl=ko)
- [AdMob 테스트 광고](https://developers.google.com/admob/android/test-ads)
