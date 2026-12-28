# 기념품 디오라마 그림 만들기

3D 프린터로 뽑아 책상에 두고 싶은 기념품처럼, 둥글고 통통하게 빚은 칸 그림을 만든다.
상자나 원기둥을 쌓지 않고 찰흙처럼 이어 붙인 뒤 한 겹 껍질로 뜬다. 외부 그림 생성 도구는 쓰지 않는다.
게임의 빈 땅, 한옥, 아파트, 신도시, 부산 집, 명소 1,033곳, 네 귀퉁이, 무인도 구덩이, 터파기 그림이 모두 여기서 나온다.

- `clay.py` 빚기 도구(모양, 색, 땅), `toys.py`·`parts.py` 사람, 나무, 배, 기와집, 등대 같은 부품
- `land/home.py` 모든 도시가 함께 쓰는 빈 땅, 한옥, 아파트, 신도시, 터파기
- `land/action.py` 찬스 칸과 세금 칸
- `cities/<도시>.py` 명소, `cities/corners.py` 네 귀퉁이와 무인도 구덩이
- `atlas.py`·`atlas_relief.py`·`maps/<도시>.py` 가운데 그림 지도와 판(구역 좌표, 표고를 따라 빚은 땅, 단청 테두리, 계절판)
- `nation_map.py`·`relief2d.c` 지금 쓰는 가운데 지도. 실제 등고선으로 땅을 쌓고 명소 모형과 인구에 맞춘 집을 올린다. `maphouse.py`는 지도에 세울 한옥·아파트·신도시를 여러 방향으로 굽는다(`python maphouse.py <출력 폴더>`)
- `nation.py`·`nation_make.py`·`nation/` 전국편 도시의 명소 목록과 굽기, 지도, 게임 자료 만들기
- `hammer.py` 집을 지을 때 내려치는 메와 때릴 때 튀는 불꽃. 3D로 빚은 메를 각도마다 찍어 도트로 줄인다(`python hammer.py <작업 폴더>`, 약 3분. 불꽃만은 뒤에 `hit`)
- `dots.py` 도트로 옮기기: 외곽선, 부품이 겹치는 안쪽 선, 색 묶기, 흩뿌림
- `scenes.py`·`sigs.py` 새 도시 명소의 장면 틀(절, 성, 항구, 숲 등)과 그 장소를 알려 주는 상징물
- `charm.py` 한 장면의 주인공으로 크게 세우는 것: 웃는 돌부처, 뾰족한 봉우리, 소, 수선화, 보름달, 항아리, 한복 입은 아이, 뚝배기, 장군, 천마
- `oven.py` 촬영, `run.py` 굽기, `press.py` 게임에 넣기, `check.py` 넣은 그림 검사(도트, 잘린 곳)

```
gcc -O3 -march=native -ffast-math -shared -fPIC fast.c -o fast.so
python run.py <구운 폴더> daejeon seoul/namsan land homes action corners pits
python press.py <구운 폴더> geo.json [도시 ... land]
python check.py [도시 ...]
```

`run.py`는 이름을 여러 개 받는다. 도시만 적으면 그 도시 명소를 모두 굽는다(두 코어에서 한 곳에 약 20~50초).
`press.py`는 단계 그림, 사기 전 흑백 인쇄면, 귀퉁이를 `public/img`에 넣는다. `geo.json`은 실행 중인 게임에서 뽑은
`{도시: {corners: {칸: [x,y,w,h]}, tiles: [{c,q}]}}`이다. bpy, numpy, scikit-image, opencv, shapely가 필요하다.

## 3D 도트

모든 건축물은 3D 도트로 낸다. 3D로 빚은 모형을 찍은 뒤 도트로 옮기므로 덩어리와 그림자는 그대로 남는다.

- 칸 그림은 312×384 도트다. 두 배로 키운 624×768 무손실 webp로 저장한다. 섞어서 줄이면 도트가 뭉개진다.
- 선은 바깥만 두르지 않는다. 지붕과 벽, 사람과 땅처럼 부품이 만나는 안쪽에도 그 색보다 진한 선을 넣는다.
- 면은 색을 몇 단으로 묶고 경계를 도트로 흩뿌린다. 단색 띠로 남기지 않는다.
- 망치는 한 칸 288×288 도트다.
- `python run.py <구운 폴더> --quick <이름>`은 Cycles 대신 C로 해 그림자와 틈 그늘을 계산한다. 한 곳에 3~5초이고 도트로 옮기면 기존 방식과 거의 같다.
- `python run.py <구운 폴더> --dots <이름>`은 이미 구운 그림을 도트로만 다시 옮긴다.

새 도시의 가운데 지도는 네 번에 나눠 만든다. 작업 폴더에는 행정동 경계 `dong.geojson`과 표고 `dem.npz`를 둔다.

```
python atlas.py samcheok dem <작업 폴더>                          # 표고 받기(AWS Terrain Tiles)
python atlas.py samcheok geo <작업 폴더>                          # 구역 좌표와 미리보기 geo.png
python atlas.py samcheok relief <작업 폴더> 1760 24               # 지도 찍기. 먼저 1000 12로 살핀다
python atlas.py samcheok board <작업 폴더> <구운 폴더> geo.json    # press.py 다음에 돌린다
```

단계는 한 함수 안에서 `with at(k):`로 적는다. k단계부터 나타나는 소품을 그 안에 놓는다.

지킬 것
- 기존 칸을 다시 빚을 때는 건물, 나무, 길의 자리를 그대로 두고 각진 느낌만 없앤다.
- 작은 화면에서 읽히도록 부품은 적고 크게 만든다. 판 바닥이 상아색이라 받침은 짙은 청록, 테두리는 벽돌색으로 둔다.
- 북이나 시계처럼 납작한 것은 `C.disc`로 만든다. 양 끝이 둥근 `C.cap`을 쓰면 공처럼 부푼다.
- 작가의 조형물은 본떠 만들지 않는다.
- 자리를 옮기면 `src/living/tile-life.js`의 불빛과 물결 좌표도 함께 옮긴다. 단계에 놓는 것이 달라지면 `src/packs/<도시>/index.ts`의 `stageNames`도 그림에 맞춘다.
- 건물 한 채와 나무 몇 그루로 끝내지 않는다. 그곳 이야기가 담긴 것 하나를 크게 세우고 사람이 무언가를 하게 한다. 도시 안에서도, 이웃 도시와도 주인공이 겹치지 않게 고른다.
- 돛, 천막, 깃발은 휘어진 천 한 장으로 빚는다(`parts.py`의 `ship`, `yacht`). 둥근 덩어리를 쌓으면 도형처럼 보인다.
- 해나 달이 뜬 물은 `pool(sun=(x, y))`로 물 위에 빛길을 낸다. 빠른 촬영에서는 빛나는 물체가 둘레를 밝히지 않는다.
- 뒷줄 귀퉁이(축제, 무인도)는 위쪽 여백이 좁다. 키 큰 것은 앞으로 당기거나 낮춰 `check.py`에서 잘림이 없게 한다. 앞줄 귀퉁이(출발, 여행)의 지붕은 게임이 뒤 칸 앞에 세워 주므로(`app.js`의 `raiseCorner`) 다 보인다.
- `pohang/homigot.py`는 포항편 호미곶 시안이다. 포항편을 이어서 만들 때 `cities/pohang.py`로 옮긴다.
