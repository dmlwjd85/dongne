# 기념품 디오라마 그림 만들기

3D 프린터로 뽑아 책상에 두고 싶은 기념품처럼, 둥글고 통통하게 빚은 칸 그림을 만든다.
상자나 원기둥을 쌓지 않고 찰흙처럼 이어 붙인 뒤 한 겹 껍질로 뜬다. 외부 그림 생성 도구는 쓰지 않는다.
게임의 빈 땅, 한옥, 아파트, 신도시, 부산 집, 명소 193곳, 네 귀퉁이, 무인도 구덩이, 터파기 그림이 모두 여기서 나온다.

- `clay.py` 빚기 도구(모양, 색, 땅), `toys.py`·`parts.py` 사람, 나무, 배, 기와집, 등대 같은 부품
- `land/home.py` 모든 도시가 함께 쓰는 빈 땅, 한옥, 아파트, 신도시, 터파기
- `land/action.py` 찬스 칸과 세금 칸
- `cities/<도시>.py` 명소, `cities/corners.py` 네 귀퉁이와 무인도 구덩이
- `atlas.py`·`atlas_relief.py`·`maps/<도시>.py` 가운데 그림 지도와 판(구역 좌표, 표고를 따라 빚은 땅, 단청 테두리, 계절판)
- `hammer.py` 집을 지을 때 내려치는 메와 때릴 때 튀는 불꽃. 3D로 빚은 메를 각도마다 찍어 도트로 줄인다(`python hammer.py <작업 폴더>`, 약 3분. 불꽃만은 뒤에 `hit`)
- `oven.py` 촬영, `run.py` 굽기, `press.py` 게임에 넣기

```
gcc -O3 -march=native -ffast-math -shared -fPIC fast.c -o fast.so
python run.py <구운 폴더> daejeon seoul/namsan land homes action corners pits
python press.py <구운 폴더> geo.json [도시 ... land]
```

`run.py`는 이름을 여러 개 받는다. 도시만 적으면 그 도시 명소를 모두 굽는다(두 코어에서 한 곳에 약 20~50초).
`press.py`는 단계 그림, 사기 전 흑백 인쇄면, 귀퉁이를 `public/img`에 넣는다. `geo.json`은 실행 중인 게임에서 뽑은
`{도시: {corners: {칸: [x,y,w,h]}, tiles: [{c,q}]}}`이다. bpy, numpy, scikit-image, opencv, shapely가 필요하다.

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
- 자리를 옮기면 `src/living/tile-life.js`의 불빛과 물결 좌표도 함께 옮긴다.
- `pohang/homigot.py`는 포항편 호미곶 시안이다. 포항편을 이어서 만들 때 `cities/pohang.py`로 옮긴다.
