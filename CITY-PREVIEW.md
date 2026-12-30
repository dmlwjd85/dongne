# 동네방네 도시별 입체 그림 테스트

Node 24에서 `npm ci`, `npm test`, `npm run build -- --mode tablet`, `npm run preview` 순서로 실행한다. 출력된 주소의 /dongne/ 경로에서 확인한다. tablet 빌드는 서비스 워커를 등록하지 않고 같은 브라우저 안에서만 방을 연결한다.

## 비교 방법

- `?pack=dangjin&mode=direct&scene=gallery&quality=full&fps=1` 로 새 그림과 구매 단계를 살펴본다. 이 장면에서만 소유권을 임시로 채운다.
- 아미미술관은 `?pack=dangjin&scene=ami&quality=full`, 제철소는 `?pack=dangjin&scene=steel&quality=full` 로 확인한다. 같은 주소 뒤에 `&render=classic` 을 붙이면 기존 그림(36칸으로 바뀐 당진 윗변은 새 그림 유지), `&render=gpu` 를 붙이면 WebGL2 배경과 새 그림으로 본다. 기본판은 눌린 칸을 투명 캔버스에 한 번 합성한 뒤 기존 카메라로 움직인다. GPU판은 배경만 최대 1920×1080으로 제한한다.
- 같은 기기에서 각 링크를 한 번씩 연 뒤 다시 열어 확대 시작과 끝에서 왼쪽 아래의 fps와 괄호 속 최장 프레임 시간(ms)을 비교한다. 60Hz에서 1프레임은 약 16.7ms다. 렌더링 방식은 #stage의 data-renderer로 확인한다.
- 실제 플레이는 scene을 빼고 시작한다. `?mode=auto&seed=7&pack=chungnam` 은 AI 진행 확인용이다.

## 도시 추가

새 지역은 [도시 제작 기준](docs/city-creation.md)의 공통 배치와 연결 순서를 따른다. 이 문서는 원화 제작과 화면 비교를 위한 참고 자료다. 가격은 [실거래가 산정 방법](docs/regional-market.md)을 따른다.

## 명소 검수 기준

도시를 추가하거나 명소를 바꿀 때에는 전체 칸을 실제 게임 크기와 확대 화면에서 확인한다. 자동 검사는 파일과 겹침 오류를 찾는 데 사용하고, 명소의 고증과 완성도는 그림을 직접 보고 판단한다.

- 이름을 가리고도 장소를 구분할 수 있도록 지형, 재료, 지붕 형태와 층수, 조형물의 자세를 확인한다. 원기둥이나 육면체를 그대로 조합한 임시 모형을 완성본으로 사용하지 않는다.
- 그림은 실제에 가까운 비율과 재질로 빚은 미니어처 기념품이고, 바깥선만 도트다. 사람, 동물, 불상이 공이나 기둥을 이어 붙인 것처럼 보이면 다시 빚는다. 주택은 명소보다 작게 둔다.
- 물은 실제 해안과 수변에만 배치한다. 육지에는 주변 경관과 어울리는 접지 그림자, 길, 조경을 사용한다. 바닥과 입구, 길과 계단이 연결되는지 확인한다.
- 구매 전 → 네 단계 순으로 대표 구조물을 유지하면서 주변 경관을 추가한다. 단계가 오르면 받침대가 한 층씩 높아지고 주인공도 함께 커져 마지막에는 웅장해 보여야 한다. 단계 이름은 그 장소의 이야기에서 따오며 네 이름이 모두 다르다. 버튼은 한 번만 그린다. 윗줄 지명은 고정하고 건물이 글자를 과하게 가리지 않는지 살핀다.
- 도시 선택 화면과 중앙 지도, 계절별 지도, 확대 및 축소 장면에서 이전 그림이 남아 있지 않은지 확인한다. 태블릿용 그림은 한 장으로 미리 합성한다.
- 새 도시의 첫 명소는 그 도시를 대표하는 곳으로 고른다. 첫 화면의 ‘명소 구경’에서 명소 이름과 소개, 네 단계 그림이 맞는지 차례대로 보고, 실제 판에서 작은 크기로 봐도 단계 간 변화가 드러나는지 확인한다.
- 구매 전에는 흑백 그림만 칸 안에 인쇄한다. 임시로 튀어 오르는 동작과 옥상 불빛도 구매한 뒤부터 허용한다. [경주편 구매 전후 비교](docs/gyeongju-printed.webp)와 [첫 화면](docs/gyeongju-start.webp)을 우선 참고한다. 예전 지역별 비교표의 구매 전 열은 해당 판 제작 당시의 기록이다.
- 칸 그림과 인쇄면은 [scripts/diorama](scripts/diorama/README.md)의 `run.py`와 `press.py`로 만든다. 예전 `render-miniatures.mjs`로 덮어쓰지 않는다. `scripts/tile-life-check.mjs`에서 실제 투명 경계와 흑백, 구매 및 매각 시 동작을 검사하고 `scripts/printed-check.mjs`에서 실제 주사위와 구매 단추를 거쳐 확인한다.

### 주거와 지역별 명소

[주거와 경기장 변경 전후](docs/miniatures.webp) · [대전월드컵경기장 확대 화면](docs/daejeon-stadium.webp)

| 게임판 | 최고 단계 그림 | 구매 전부터 최고 단계까지 |
| --- | --- | --- |
| 당진 | [13곳](docs/dangjin-landmarks.webp) | [65장](docs/dangjin-levels.webp) |
| 충남 | [12곳](docs/chungnam-landmarks.webp) | [60장](docs/chungnam-levels.webp) |
| 평택 | [12곳](docs/pyeongtaek-landmarks.webp) | [60장](docs/pyeongtaek-levels.webp) |
| 순천 | [12곳](docs/suncheon-landmarks.webp) | [60장](docs/suncheon-levels.webp) |
| 서산 | [12곳](docs/seosan-landmarks.webp) | [60장](docs/seosan-levels.webp) |
| 대전 | [12곳](docs/daejeon-landmarks.webp) | [60장](docs/daejeon-levels.webp) |
| 천안 | [12곳](docs/cheonan-landmarks.webp) | [60장](docs/cheonan-levels.webp) |
| 부산 | [12곳](docs/busan-landmarks.webp) | [60장](docs/busan-levels.webp) |
| 삼척 | [12곳](docs/samcheok-landmarks.webp) | [60장](docs/samcheok-levels.webp) |
| 공주 | [12곳](docs/gongju-landmarks.webp) | [60장](docs/gongju-levels.webp) |
| 보령 | [12곳](docs/boryeong-landmarks.webp) | [60장](docs/boryeong-levels.webp) |
| 아산 | [12곳](docs/asan-landmarks.webp) | [60장](docs/asan-levels.webp) |
| 논산 | [12곳](docs/nonsan-landmarks.webp) | [60장](docs/nonsan-levels.webp) |
| 계룡 | [12곳](docs/gyeryong-landmarks.webp) | [60장](docs/gyeryong-levels.webp) |
| 서울 | [12곳](docs/seoul-landmarks.webp) | [60장](docs/seoul-levels.webp) |
| 충주 | [12곳](docs/chungju-landmarks.webp) | [60장](docs/chungju-levels.webp) |
| 제천 | [12곳](docs/jecheon-landmarks.webp) | [60장](docs/jecheon-levels.webp) |
| 세종 | [12곳](docs/sejong-landmarks.webp) | [60장](docs/sejong-levels.webp) |
| 춘천 | [12곳](docs/chuncheon-landmarks.webp) | [60장](docs/chuncheon-levels.webp) |
| 원주 | [12곳](docs/wonju-landmarks.webp) | [60장](docs/wonju-levels.webp) |
| 강릉 | [12곳](docs/gangneung-landmarks.webp) | [60장](docs/gangneung-levels.webp) |
| 동해 | [12곳](docs/donghae-landmarks.webp) | [60장](docs/donghae-levels.webp) |
| 태백 | [12곳](docs/taebaek-landmarks.webp) | [60장](docs/taebaek-levels.webp) |
| 속초 | [12곳](docs/sokcho-landmarks.webp) | [60장](docs/sokcho-levels.webp) |

**전국편 70개 도시** — 도시마다 한 줄, 명소 열두 곳의 최고 단계다. 가운데 지도는 [도시 제작 기준](docs/city-creation.md)의 '등고선 지도'를 따른다.

| 도시 | 최고 단계 그림 |
| --- | --- |
| 포항, 대구, 인천, 광주, 울산, 세종, 수원, 성남, 의정부, 안양 | [120곳](docs/nation-1.webp) |
| 부천, 광명, 동두천, 안산, 고양, 과천, 구리, 남양주, 오산, 시흥 | [120곳](docs/nation-2.webp) |
| 군포, 의왕, 하남, 용인, 파주, 이천, 안성, 김포, 화성, 광주 | [120곳](docs/nation-3.webp) |
| 양주, 포천, 여주, 춘천, 원주, 강릉, 동해, 태백, 속초, 청주 | [120곳](docs/nation-4.webp) |
| 충주, 제천, 전주, 군산, 익산, 정읍, 남원, 김제, 목포, 여수 | [120곳](docs/nation-5.webp) |
| 나주, 광양, 김천, 안동, 구미, 영주, 영천, 상주, 문경, 경산 | [120곳](docs/nation-6.webp) |
| 창원, 진주, 통영, 사천, 김해, 밀양, 거제, 양산, 제주, 서귀포 | [120곳](docs/nation-7.webp) |

- 공통 주거와 명소의 원화는 `scripts/places/`와 `scripts/daejeon-art/`에 있다. 실제 지형과 건축물의 특징을 작은 칸에 맞게 그렸으며 조경과 부속 시설은 게임용으로 각색했다. 충남과 서산에 함께 나오는 마애여래삼존상은 같은 원화에 다른 길과 조경을 입힌다.
- `scripts/printed-face.js`에서 구매 전 사진을 칸에 맞춰 인쇄하고, 구매 후에는 `scripts/inlay.js`에서 그린 옆면과 바닥을 쓴다. 두 그림의 가로·세로축과 중심점을 맞춘다. `scripts/places.js`에서 지형과 장식, `scripts/daejeon.js`에서 경기장 조명과 성심당 성장 단계를 지정한다. 경기장 지붕과 잔디의 방향을 함께 맞추고 깃발, 투광등, 우승컵이 추가되는 순서를 확인한다.
- 윗줄 주거 1~3단계는 `land-north`를 쓴다. 같은 바닥에 건물의 높이만 따로 맞춘다. 구매 전과 구매 직후에는 일반 칸과 같은 그림을 쓴다. 지명을 움직이거나 폭을 줄이지 않는다.
- 원화와 조명은 제작할 때 합성한다. 화면에는 칸마다 해당 단계의 624×768 WebP 한 장을 표시한다. 바깥선은 도트 한 알이 화소 두 개이고, 속은 매끄럽게 그린다. 원화, 지면 무늬와 그림자를 게임 안에서 다시 계산하지 않는다.
- ‘화려하게’ 모드에서는 구매한 칸마다 117×144 크기의 투명 캔버스에 작은 움직임만 그린다. 새 명소는 `src/living/tile-life.js`에 조명이나 움직이는 부분의 위치를 등록한다. 지붕 여백과 지면 경계, 건축 전후의 정렬을 확인한다. 확대, 주사위 조준, 이동, 건축 중에는 장식을 쉬고 가벼운 모드와 동작 줄이기에서는 끈다.
- `CHROMIUM=/usr/bin/chromium node scripts/tile-life-check.mjs http://127.0.0.1:4289/dongne/`로 로컬 미리보기의 전체 칸과 단계를 확인한다. 검사는 지역팩 폴더에서 새 판을 자동으로 찾는다. [최종 단계 그림 모음](docs/city-models.webp)

칸 그림(집, 명소, 네 귀퉁이)은 [기념품 디오라마](scripts/diorama/README.md)로 굽고, 아래 명령은 가운데 지도를 다시 만들 때만 쓴다. 이어서 `press.py`를 돌려야 칸 그림이 새 그림으로 남는다.

```sh
export CHROMIUM=/usr/bin/chromium
node scripts/pt-board.mjs daejeon
```

### 충남 다섯 도시 · 공주, 보령, 아산, 논산, 계룡

| 게임판 | 첫 명소 | 그림 | 조사표 |
| --- | --- | --- | --- |
| 공주 | 무령왕릉 | [구매 전](docs/gongju-start.webp) · [실제 판](docs/gongju-board.webp) · [단계별 60장](docs/gongju-levels.webp) · [명소 확대](docs/gongju-landmarks.webp) | [벽돌로 쌓은 왕릉에서 금강 꽃섬까지](docs/소개글-출처-공주.md) |
| 보령 | 대천해수욕장 | [구매 전](docs/boryeong-start.webp) · [실제 판](docs/boryeong-board.webp) · [단계별 60장](docs/boryeong-levels.webp) · [명소 확대](docs/boryeong-landmarks.webp) | [바다 밑을 달려 섬으로 가는 여름 도시](docs/소개글-출처-보령.md) |
| 아산 | 외암민속마을 | [구매 전](docs/asan-start.webp) · [실제 판](docs/asan-board.webp) · [단계별 60장](docs/asan-levels.webp) · [명소 확대](docs/asan-landmarks.webp) | [돌담 마을을 지나 임금님의 온천으로](docs/소개글-출처-아산.md) |
| 논산 | 관촉사 | [구매 전](docs/nonsan-start.webp) · [실제 판](docs/nonsan-board.webp) · [단계별 60장](docs/nonsan-levels.webp) · [명소 확대](docs/nonsan-landmarks.webp) | [큰 돌부처가 반기는 딸기 고장](docs/소개글-출처-논산.md) |
| 계룡 | 사계고택 | [구매 전](docs/gyeryong-start.webp) · [실제 판](docs/gyeryong-board.webp) · [단계별 60장](docs/gyeryong-levels.webp) · [명소 확대](docs/gyeryong-landmarks.webp) | [용의 전설과 새 도읍의 꿈을 찾아서](docs/소개글-출처-계룡.md) |

- 다섯 판 모두 `?pack=<도시>`의 명소 구경과 `?pack=<도시>&scene=workshop`이 표의 첫 명소부터 시작한다. 도착 안내는 기기 한국어 음성 합성과 자막을 사용한다.
- 바다 없는 도시(공주, 아산, 논산, 계룡)는 강과 호수 물가의 다섯 칸을 `waterfront`로 적어 이순신의 거북선이 쓸모 있게 했다.
- `atlas.py`는 칸 자리를 보고 늘이고 줄일 곳을 스스로 정한다. 바다가 있는 쪽은 `SEASIDE`, 호수는 `LAKES`, 먼 섬을 뺄 때는 `CLIP`을 지도 설정에 적는다.

### 삼척편 · 동굴 속 폭포에서 바다 위 하늘길까지

[구매 전](docs/samcheok-start.webp) · [실제 판](docs/samcheok-board.webp) · [단계별 60장](docs/samcheok-levels.webp) · [명소 확대](docs/samcheok-landmarks.webp) · [조사표와 다시 만드는 순서](docs/소개글-출처-삼척.md)

- `?pack=samcheok`의 명소 구경과 `?pack=samcheok&scene=workshop`은 죽서루부터 시작한다. 도착 안내는 기기 한국어 음성 합성과 자막을 사용한다.
- 가운데 지도까지 [기념품 디오라마](scripts/diorama/README.md) 방식으로 빚은 첫 판이다. 새 도시는 `scripts/diorama/maps/<도시>.py`에 늘이고 줄일 곳, 권역, 물길, 길, 동네를 적고 `atlas.py`를 돌린다.

### 부산편 · 바다 위에 뜬 판

[구매 전](docs/busan-start.webp) · [실제 판](docs/busan-board.webp) · [단계별 60장](docs/busan-levels.webp) · [명소 확대](docs/busan-landmarks.webp) · [조사표와 다시 만드는 순서](docs/소개글-출처-부산.md)

- `?pack=busan`의 명소 구경과 `?pack=busan&scene=workshop`은 해운대해수욕장부터 시작한다. 도착 안내는 기기 한국어 음성 합성과 자막을 사용한다.
- 탁자 대신 바다가 깔리고 테두리, 상자 벽, 칸 받침, 동네 그림이 모두 다르다. 고장별 겉모습은 `src/living/city-skin.js`에 적는다. 적지 않은 고장은 원래 모습 그대로다.
- 그림은 `scripts/busan/`의 블렌더 스크립트로 모형을 세워 굽는다. 기울기와 접지점은 `city.js`의 `placement`와 같고, 지도와 테두리는 `bake.py`가 판 좌표로 옮긴다.

### 경주편 · 돌계단에서 연못까지

[전국 지도](docs/gyeongju-atlas.webp) · [첫 판](docs/gyeongju-start.webp) · [실제 판](docs/gyeongju-board.webp) · [네 모서리](docs/gyeongju-corners.webp) · [단계별 60장](docs/gyeongju-levels.webp) · [명소 확대](docs/gyeongju-zoom.webp) · [조사표](docs/소개글-출처-경주.md)

- `?pack=gyeongju`의 명소 구경은 불국사부터 시작한다. `?pack=gyeongju&scene=workshop`은 불국사의 성장 장면이다. 도착 안내는 기기 한국어 음성 합성과 자막을 사용한다.
- 앞쪽 석단과 계단, 첨성대의 열린 꼭대기, 황리단길 지붕 사이로 이어지는 골목, 월지의 반사광을 기준으로 시점을 대조한다. 명소 전용 원화는 `scripts/gyeongju-art`에 두고 경주타워는 `scripts/gyeongju-tower.js`에서 판의 축에 맞춰 만든다. 단계별 조경은 `scripts/gyeongju.js`에서 합성한다.

```sh
python3 scripts/pt-geometry.py HangJeongDong_ver20250101.geojson gyeongju
node scripts/render-miniatures.mjs /path/to/three.min.js --pack=gyeongju
node scripts/pt-board.mjs gyeongju
convert scripts/gyeongju-art/cheom.webp -resize 100x100 -quality 94 public/img/destinations/gyeongju.webp
```

### 천안편 · 옛길과 철길

[전국 지도](docs/cheonan-atlas.webp) · [실제 판](docs/cheonan-board.webp) · [네 모서리](docs/cheonan-corners.webp) · [천안호두과자와 천안삼거리의 네 단계](docs/cheonan-pair.webp) · [명소 선정 근거와 교과 연결](docs/소개글-출처-천안.md)

- `?pack=cheonan`에서 명소 구경을 열면 천안호두과자가 가장 먼저 나온다. `?pack=cheonan&scene=workshop`으로 건설 장면을 본다. 도착 안내는 한국어 음성 합성과 자막을 사용한다.
- 천안삼거리는 능수버들이 선 세 갈래 길에서 흥타령 춤판이 점점 커진다. 천안호두과자는 가게 앞에 수레와 선물 상자, 손님이 늘어난다. 긴 이름은 중앙 지도와 테두리에서만 줄였다.
- `scripts/cheonan-art`에 원화와 소품을 두고 `scripts/cheonan.js`에서 단계마다 배치한다. [가격 산정](docs/regional-market.md)에 이어 아래 명령으로 그림을 다시 만든다.

```sh
python3 scripts/pt-geometry.py HangJeongDong_ver20250101.geojson cheonan
node scripts/render-miniatures.mjs /path/to/three.min.js --pack=cheonan
node scripts/pt-board.mjs cheonan
convert scripts/cheonan-art/walnut.webp -resize 100x100 -quality 90 public/img/destinations/cheonan.webp
```

### 전국 여행 지도와 서울편

[시작 화면](docs/travel-map.webp) · [서울편 주사위와 필살기 선택](docs/seoul-turn.webp) · [모든 건물을 올린 서울편](docs/seoul-board.webp) · [매입 자금 부족](docs/seoul-saving.jpg) · [강남구 땅과 한옥 구매](docs/land-offer.jpg)

- 전국 지도는 통계청 SGIS 경계 자료를 참고한 게임용 삽화다. 지형과 명소는 식별하기 쉽게 과장했다. 지도 위 점과 선택 단추의 중심은 각각 그림 너비와 높이에 대한 백분율이다. 새 도시를 추가하면 `src/living/atlas.ts`의 `stops`와 `public/img/destinations/`의 작은 그림도 함께 추가한다.
- 첫 화면에서는 국토 삽화, 작은 명소 그림과 선택한 판의 좌표를 읽는다. 서울 등 도시별 좌표는 Vite가 분리한다. 당진과 충남의 공통 판 구성과 각 지역의 규칙·설명은 본문에 포함한다. 게임판 큰 그림은 ‘게임판 보기’, 명소 그림은 ‘명소 구경’, 바탕과 흑백 조각은 게임 시작 시 읽는다. Android 앱은 오프라인용으로 전체 그림을 포함한다.
- 서울 25개 구를 다섯 생활권의 15칸으로 묶었다. 칸 이름은 대표 구이며 여러 구가 있는 칸은 소개에 포함된 구를 함께 기록했다. 관광지 12곳은 4단계로 성장한다. 남산서울타워는 전망대에서 시작해 소나무 산책길과 사랑의 자물쇠, 케이블카가 있는 야경으로 이어진다.
- 서울의 일반 땅은 대표 구별 아파트 전용면적 ㎡당 매매가 중앙값이 낮은 순서로 배치했다. 구로구에서 시작해 송파구, 서초구, 강남구로 끝난다. 구로구는 95만 원, 강남구는 331만 원이다. 서울편은 물가를 8배로 놓아 처음 돈 1,000만 원, 명소 200만 원이고 월급은 90만 원이다. 서울 세금 칸에서는 토지 정가와 건물값(명소는 증축분)을 합산해 10%를 부과한다. 서울의 다섯 생활권은 같은 규칙을 쓴다. 한 사람이 같은 색 세 땅을 모두 가졌을 때만 독점으로 기본 통행료가 2배가 된다. 송파·서초·강남도 월급날 증축할 수 있다.
- [자료와 집계 기간](public/img/sl/source.txt)에 있는 공개 거래 자료로 `python3 scripts/seoul-market.py pipeline.db`를 실행하면 [서울 가격표](src/packs/seoul/market.json)를 재현할 수 있다. `sales`는 거래 건수, `median`은 만 원/㎡ 단위 중앙값, `price`는 게임 기본가(만 원)다. 순위가 바뀌면 판 순서와 도착 대사를 같이 옮기고 아래 지도 생성 절차와 시티투어 검사를 다시 실행한다.
- 윗줄 이름표는 앞면의 모서리 두 점을 이은 선에 맞춘다. 두 귀퉁이는 바깥쪽에 남긴다. 확대용 합성 그림과 평상시 그림을 모두 확인한다.
- `?pack=seoul`로 시작한다. 명소의 각 단계를 확인하려면 `?pack=seoul&scene=workshop`을 사용한다. 서울 안내 음성은 지원되는 기기의 한국어 음성 합성을 이용한다.

```sh
# 지도 경계를 변경할 때만 실행
python3 scripts/pt-geometry.py HangJeongDong_ver20250101.geojson seoul

export CHROMIUM=/usr/bin/chromium
node scripts/render-miniatures.mjs /path/to/three.min.js --pack=seoul
node scripts/pt-board.mjs seoul

# 빌드와 미리보기 서버 실행 후
node scripts/atlas-check.mjs http://localhost:4181/dongne/
node scripts/tablet-check.mjs http://localhost:4181/dongne/ seoul
node scripts/landmark-check.mjs http://localhost:4181/dongne/ seoul
node scripts/gpu-loss-check.mjs http://localhost:4181/dongne/ seoul
```

### 태블릿의 그래픽 메모리

2026년 12월 30일 교실 태블릿에서 화면이 깜박인 뒤 책상과 가운데 지도가 까맣게 남았다. 메모리가 모자라면 기기가 그래픽 장치를 끊었다 다시 잇는데, 그때 캔버스는 모두 비고 `<img>`만 살아난다. 캔버스를 새로 쓸 때 지킬 것은 다음과 같다.

- 계속 두고 쓰는 캔버스는 [canvas-care.ts](src/living/canvas-care.ts)의 `watchLoss`로 지켜보고, 돌아오면 `<img>` 원본에서 다시 그린다. 한 번 그려 두는 작은 그림은 `willReadFrequently: true`로 일반 메모리에 둔다.
- 잠깐 쓰는 캔버스는 `remove()` 대신 `drop()`으로 치운다. 그냥 떼어 내면 메모리가 한참 남는다.
- 큰 그림에 색을 입힌 사본을 쌓아 두지 않는다. 다가갈 때는 `tint`로 그리면서 입힌다.
- 램이 4GB 이하인 기기(`gfx.ts`의 `lowMemory`)에서는 지도를 칠하는 일꾼을 쉬는 동안 내보내고, 풀어 둔 칸 그림도 적게 둔다. 새로 붙이는 큰 그림도 이 값을 보고 줄인다.
- 고친 뒤에는 `gpu-loss-check.mjs`를 돌린다. 그래픽 장치를 일부러 끊어 보고 화면이 그대로인지 본다. 실제 기기에서는 주소에 `?fps=1`을 붙이면 끊긴 횟수가 보인다.

### 대전편의 시점 맞추기

- [수정 전후 비교](docs/daejeon-projection.webp)와 [은행동 한옥 옆의 성심당](docs/daejeon-shop.webp)을 기준으로 삼는다. 앞면의 가로선은 오른쪽으로 갈수록 약 12도 내려간다. 수직 기둥은 곧게 서고 지붕 윗면과 건물 오른쪽 벽이 보여야 한다.
- `scripts/daejeon-relief.js`는 주택과 같은 직교 카메라를 쓴다. 건물 원화를 바꾸면 `djAnchors`에 오른쪽 앞 모서리, 처마 높이, 접지점과 두 수평축 기울기를 기록한다. 성심당은 네 단계의 지붕과 가게 폭이 달라 각각 맞춘다. 원형 탑과 자연 지형은 아래쪽 윤곽을 따라 그림자를 드리운다.
- 그림자를 받는 바닥은 깊이 버퍼에 쓰지 않는다. 대청댐 물줄기와 옛 충남도청 계단처럼 바닥과 만나는 부분이 줄무늬로 끊기지 않는지 확인한다. 최고 단계에서 윗줄 네 지명을 읽을 수 있어야 한다.

### 대전편 다시 만들기

대전은 5개 구의 행정동을 15개 권역으로 묶었다. 경계를 바꿀 때만 [원자료와 이용 조건](public/img/dj/source.txt)을 확인하고 Shapely 2와 NumPy를 설치한 뒤 `python scripts/pt-geometry.py HangJeongDong_ver20250101.geojson daejeon`을 실행한다.

명소 원화는 `scripts/daejeon-art`, 바닥과 조경은 `scripts/seosan.js`와 `scripts/daejeon.js`, 지도 원화는 `scripts/atlas/dj.webp`에 있다. Three.js r160과 Chromium, ImageMagick으로 게임에서 표시할 WebP를 미리 합성한다.

```sh
export CHROMIUM=/usr/bin/chromium
node scripts/render-miniatures.mjs /path/to/three.min.js
node scripts/pt-board.mjs daejeon
npm test
npm run build
npm run preview -- --port 4181
```

다른 터미널에서 아래 명령을 실행한다. 태블릿 검사는 Chromium에서 화면 크기와 터치 입력을 재현한다.

```sh
export CHROMIUM=/usr/bin/chromium
node scripts/landmark-check.mjs http://localhost:4181/dongne/ daejeon
node scripts/album-check.mjs http://localhost:4181/dongne/
node scripts/tablet-check.mjs http://localhost:4181/dongne/ daejeon
```

- 첫 화면에서 대전편 → 명소 구경을 누르면 성심당부터 볼 수 있다. [성심당 네 단계](docs/daejeon-bakery.webp)와 [명소 12곳](docs/daejeon-landmarks.webp), [구매 후 단계별 그림](docs/daejeon-levels.webp)을 비교한다.
- `?pack=daejeon&scene=workshop`에서 성심당이 건축되는 과정을 확인한다. [전체 판](docs/daejeon-board.webp)에서는 아래쪽 모서리와 윗줄 지명이 잘리지 않는지 살펴본다.
- 대전의 전용 안내는 녹음 파일이 없을 때 기기에 설치된 한국어 음성을 사용한다. 음성 지원이 없어도 차례가 진행돼야 한다. 이순신의 거북선 보호는 강과 호수 주변 다섯 칸에 적용한다.

### 서산편 다시 만들기

서산은 `scripts/places/`의 원화에 `scripts/seosan-art/`의 소나무와 바위 등을 배치한다. 대전과 같은 제작 환경에서 실행한다.

```sh
node scripts/render-miniatures.mjs /path/to/three.min.js --pack=seosan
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
- 마을 그림은 가로 4칸, 세로 3칸으로 나눠 `settlements`로 각 땅에 연결한다. 명소는 각 도시의 `r/` 폴더에 있는 개별 그림을 `models.json` 순으로 읽는다.
- 원화를 고치면 아래 명령으로 첫 화면, 기본판, 흑백과 계절별 조각을 함께 다시 만든다. 원화는 제작할 때만 사용한다.

```sh
for city in pyeongtaek seosan suncheon
do
  node scripts/pt-board.mjs "$city"
done
```

검수할 때는 구매 전 흑백 화면과 구매 후 컬러 화면, 확대 화면을 비교한다. 지명과 명소의 짝, 해안선과 칠해지는 영역의 경계, 축제와 여행 칸의 상징을 확인한다.
