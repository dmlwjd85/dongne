# 동네방네 도시별 입체 그림 테스트

Node 24에서 `npm ci`, `npm test`, `npm run build -- --mode tablet`, `npm run preview` 순서로 실행한다. 출력된 주소의 /dongne/ 경로에서 확인한다. tablet 빌드는 서비스 워커를 등록하지 않고 같은 브라우저 안에서만 방을 연결한다.

## 비교 방법

- `?pack=dangjin&mode=direct&scene=gallery&quality=full&fps=1` 로 새 그림과 구매 단계를 살펴본다. 입체 그림은 당진편에 적용된다. 이 장면에서만 소유권을 임시로 채운다.
- 아미미술관은 `?pack=dangjin&scene=ami&quality=full`, 제철소는 `?pack=dangjin&scene=steel&quality=full` 로 확인한다. 같은 주소 뒤에 `&render=classic` 을 붙이면 기존 그림(36칸으로 바뀐 당진 윗변은 새 그림 유지), `&render=gpu` 를 붙이면 WebGL2 배경과 새 그림으로 본다. 기본판은 눌린 칸을 투명 캔버스에 한 번 합성한 뒤 기존 카메라로 움직인다. GPU판은 배경만 최대 1920×1080으로 제한한다.
- 같은 기기에서 각 링크를 한 번씩 연 뒤 다시 열어 확대 시작과 끝에서 왼쪽 아래의 fps와 괄호 속 최장 프레임 시간(ms)을 비교한다. 60Hz에서 1프레임은 약 16.7ms다. 렌더링 방식은 #stage의 data-renderer로 확인한다.
- 실제 플레이는 scene을 빼고 시작한다. `?mode=auto&seed=7&pack=chungnam` 은 AI 진행 확인용이다.

## 도시 추가

1. 당진은 모서리 간격이 9인 36칸, 충남은 기존 35칸이다. 새 도시의 칸 수에 맞춰 src/packs/<id>/index.ts에 규칙 데이터를 넣고 src/packs/index.ts와 src/living/packsel.ts에 등록한다. 지도, 타일, 구역, 글자 위치는 충남편처럼 PACKART와 packart.ts에 연결한다. 칸 위치가 달라지면 PACKART[id].GEO.tiles에 각 칸의 중심 c와 네 꼭짓점 q를 지정한다. 칸 수나 규칙을 바꿀 때는 게임 엔진과 화면도 별도로 검증한다.
2. src/packs/<id>/models.json에 명소의 게임 내 이름과 그림 파일 접두사(예: spot-1)를 짝지어 넣는다. 명소 그림은 public/img/city/<id>/ 아래에 둔다. 주거는 공통 land 그림을 사용한다.
3. 접두사에 --1.webp(구매 전), -0.webp(구매), -1.webp, -2.webp, -3.webp를 붙인다. 13:16 비율의 투명 WebP에 같은 시점과 바닥 기준점을 유지한다. 구매할 때는 기존 버튼과 새 버튼을 한 프레임에 교체하고 하나만 움직인다. 칸 윗면과의 정렬은 src/living/city.js의 placement가 담당한다.
4. npm test로 이름과 누락 파일을 확인한 뒤 gallery에서 단계별 위치, 깃발, 말, 지명을 확인한다. 이 패키지에는 게임용으로 렌더링한 결과물이 들어 있다. 새 지역의 원본 모델과 지도는 따로 제작해야 한다.

## 명소 검수 기준

도시를 추가하거나 명소를 바꿀 때에는 전체 칸을 실제 게임 크기와 확대 화면에서 확인한다. 자동 검사는 파일과 겹침 오류를 찾는 데 사용하고, 명소의 고증과 완성도는 그림을 직접 보고 판단한다.

- 이름을 가리고도 장소를 구분할 수 있도록 지형, 재료, 지붕 형태와 층수, 조형물의 자세를 확인한다. 원기둥이나 육면체를 그대로 조합한 임시 모형을 완성본으로 사용하지 않는다.
- 물은 실제 해안과 수변에만 배치한다. 육지에는 주변 경관과 어울리는 접지 그림자, 길, 조경을 사용한다. 바닥과 입구, 길과 계단이 연결되는지 확인한다.
- 구매 전 → 구매 → 이름난 명소 → 대표 명소 → 랜드마크 순으로 대표 구조물을 유지하면서 주변 경관을 추가한다. 버튼은 한 번만 그린다. 윗줄 지명은 고정하고 건물이 글자를 과하게 가리지 않는지 살핀다.
- 도시 선택 화면과 중앙 지도, 계절별 지도, 확대 및 축소 장면에서 이전 그림이 남아 있지 않은지 확인한다. 태블릿용 그림은 한 장으로 미리 합성한다.

### 서산편 다시 만들기

서산은 `scripts/seosan-art`의 고정 시점 원화와 `scripts/seosan.js`의 조경을 공통 3D 버튼에 합성한다. 원화는 게임에 따로 전송되지 않는다. Three.js r160, Node.js 24, Playwright, Chromium, ImageMagick이 있는 환경에서 실행한다.

```sh
node scripts/bake-landmarks.mjs /path/to/three.min.js seosan
node scripts/pt-board.mjs seosan
npm test
npm run build
npm run preview -- --port 4181
```

다른 터미널에서 다음을 실행한다. 검수 그림은 `test-results/landmarks/`에 저장된다. 태블릿 테스트는 Chromium의 화면 설정을 이용하며 실제 기기의 프레임 측정은 별도로 한다.

```sh
export CHROMIUM=/usr/bin/chromium
node scripts/landmark-check.mjs http://localhost:4181/dongne/ seosan
node scripts/tablet-check.mjs http://localhost:4181/dongne/ seosan
```

[서산판 게임 화면](docs/seosan-board.webp) · [서산 명소 12곳](docs/seosan-landmarks.webp) · [구매 전부터 랜드마크까지](docs/seosan-levels.webp)

## 평택·서산·순천 그림 지도

[세 도시의 게임 화면 비교](docs/illustrated-maps.webp)는 위에서부터 평택, 서산, 순천 순서다. 땅을 모두 소유한 상태에서 촬영했다.

- `scripts/atlas/`의 지형 원화는 회전 전 지도 기준 가로세로 1170단위에 맞춘다. 구역과 확대 중심은 기존 `map.json`을 따른다. 그림은 게임판 크기에 맞게 축척과 위치를 조정했다.
- 마을과 명소 그림은 가로 4칸, 세로 3칸으로 나눠 왼쪽 위부터 가로로 읽는다. 마을은 `settlements`로 각 땅에 연결하고 명소는 `models.json`의 순서에 맞춘다. 서산 명소는 `public/img/ss/r/`의 개별 그림을 사용한다.
- 원화를 고치면 아래 명령으로 첫 화면, 기본판, 흑백과 계절별 조각을 함께 다시 만든다. 원화는 제작할 때만 사용한다.

```sh
for city in pyeongtaek seosan suncheon
do
  node scripts/pt-board.mjs "$city"
done
```

검수할 때는 구매 전 흑백 화면과 구매 후 컬러 화면, 확대 화면을 비교한다. 지명과 명소의 짝, 해안선과 칠해지는 영역의 경계, 축제와 여행 칸의 상징을 확인한다.

## 사계절 대전과 명소 입체감

일반 대전에서는 두 번째로 많이 완주한 사람의 바퀴 수에 따라 봄, 여름, 가을, 겨울이 반복된다. 첫 턴에는 사건이 없고, 이후 계절마다 각자 처음으로 주사위 두 개를 평소대로 굴릴 때 한 번 적용된다. 주사위 눈 자체는 그대로 두고 최종 이동 거리나 현금만 바꾼다. 무인도 탈출, 한 개만 굴리는 찬스, 필살기 전용 이동, 시티투어와 연습 게임은 제외된다.

| 계절 | 홀수 | 짝수 |
| --- | --- | --- |
| 봄 | 황사로 한 칸 감소 | 꽃가루 알레르기 약값 3만 원 |
| 여름 | 홍수 수해 복구비 6만 원 | 둑 지킴 포상금 2만 원 |
| 가을 | 대풍 10만 원 | 풍년 6만 원 |
| 겨울 | 혹한으로 한 칸 감소 | 난방비 지원 2만 원 |

강한 계절은 피해를 막거나 가을 보너스를 4만 원 늘린다. 약한 계절에는 이동 감소가 두 칸, 약값은 5만 원, 복구비는 9만 원이 된다. 가을에 약하면 보너스가 3만 원 줄어든다. 비용은 가진 현금까지만 낸다. 특성 조합은 `src/engine/seasons.ts`에 있다.

[계절별 주사위 결과](docs/weather-dice.webp) · [명소 높이와 그림자 비교](docs/landmark-light.webp)

명소 비교는 위가 변경 전이고 아래가 변경 후다. 전체 명소는 `node scripts/bake-landmarks.mjs /path/to/three.min.js`로 다시 만든다. 도시 이름과 명소 키를 뒤에 붙이면 해당 그림만 교체한다. 입체 모델은 바닥을 고정한 채 위쪽 여백 안에서 높이를 조절한다. 서산은 고정 시점 원화에 빛과 그림자를 합성한다. 게임 중에는 완성된 WebP 한 장만 불러온다.

빌드한 게임을 띄우고 `node scripts/season-check.mjs http://localhost:4181/dongne/`로 홀짝 조준, 이동 미리보기, 특성과 실제 도착 칸을 함께 확인한다.
