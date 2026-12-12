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
