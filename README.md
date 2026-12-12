# 동네방네

우리 고장을 주사위 땅따먹기로 돌아보는 보드게임이에요. **당진편**과 **충남편** 중 하나를 골라요.

- 1~4명이 해요. 혼자면 AI와 하고, 빈자리는 AI가 채워요.
- **교실 모드:** 선생님 PC(큰 화면)에 판 전체가 뜨고, 학생 기기에는 내 돈·내 땅·주사위·고르기 창이 떠요.
- **집 모드:** 각자 기기에서 "판 화면"과 "내 화면"을 탭으로 바꿔 가며 해요.
- 퀴즈 대신 땅·명소 소개 카드와 찬스 카드 문구로 우리 고장을 알게 돼요.

## 내 컴퓨터에서 실행하기

Node.js와 npm이 설치된 환경에서 저장소 폴더를 열고 실행하세요.

```sh
npm ci
npm run dev
```

기본 주소는 [http://localhost:5181/dongne/](http://localhost:5181/dongne/)예요. [충남편 바로 열기](http://localhost:5181/dongne/?pack=chungnam)로 지역 선택도 확인할 수 있어요.

| 명령 | 하는 일 |
| --- | --- |
| `npm run check` | 기본 테스트를 통과하면 타입 검사와 배포용 빌드까지 실행 |
| `npm run preview` | 빌드 결과를 [로컬 미리보기](http://localhost:4181/dongne/)에서 확인 |
| `SIM=600 npm test -- src/engine/skills.sim.test.ts` | 캐릭터별 승률을 600판으로 확인하는 선택 검사 (Bash) |

## 폴더 구조

| 폴더 | 하는 일 |
| :--- | :--- |
| `src/engine/` | 게임 규칙(주사위, 땅, 건물, 통행료, 흥정, 특별칸, 찬스, 승리). 지역과 상관없는 공용 규칙 |
| `src/living/` | 첫 화면(살아 있는 판): 판 그림, 말, 칸 그림이 일어서는 연출, 지도 구역 하이라이트, 토지 문서 도장 |
| `src/packs/dangjin/` | 당진 지역팩(칸 이름, 땅값, 색 묶음, 명소, 소개글, 찬스 문구) |
| `src/packs/chungnam/` | 충남 지역팩과 테스트 |
| `src/sync/` | Firebase 온라인 방 동기화 |
| `docs/` | 기획안, 지역 소개글 출처, 음성·음악 안내 |

새 지역팩은 `src/packs/` 아래에 만들고 [규칙 목록](src/packs/index.ts)의 `PACKS`와 [화면 설정](src/living/packsel.ts)의 `PACK_UI`에 등록하세요.

## 규칙

자세한 규칙은 [docs/기획안-요약.md](docs/기획안-요약.md)를 보세요.

## 배포

GitHub Pages 배포는 선생님 승인 뒤에 [Deploy GitHub Pages](.github/workflows/deploy-pages.yml)를 수동으로 실행해요.
