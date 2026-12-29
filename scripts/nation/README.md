# 전국편 도시를 한꺼번에 만들기

도시마다 손으로 짜던 판을 자료에서 만들어 낸다. 규칙, 승리 조건, 땅값 산식, 화면 코드는 다른 도시와 똑같다.

## 사람이 적는 것

- `docs/전국-칸별-최종안.csv` 칸 이름, 권역, 거래 단가, 명소의 확인한 사실과 출처
- `scripts/diorama/nation/a*.txt` 도시마다 부르는 말과 여행 소개, 명소 열두 곳의 장면 식, 소개글, 한마디 더, 귀퉁이 네 곳의 종류
- `hand/*.py` 청주, 충주, 제천처럼 글을 먼저 손으로 다듬어 둔 도시

장면 식은 `cities/`의 함수를 가리킨다. 상징물 이름은 `sigs.py`와 `zoo.py`에 있다.
작가의 조형물은 장면으로 본뜨지 않는다. 확인하지 못한 사실은 소개글에 적지 않는다.

## 돌리는 순서

작업 폴더를 `NATION`에 적는다. 행정동 경계 `dong.geojson`을 `sgg/<시군구>.pkl`로 나눠 두고, 옮겨 둔 이름표 `names.json`을 함께 둔다.

```
export NATION=/작업/폴더
python scripts/nation/prep.py            # 전국 표고를 받고 물길을 셈한다 (flow.c를 먼저 so로 만든다)
python scripts/nation/coords.py          # 행정동보다 작은 동네의 자리를 거래 자료에서 찾는다
python scripts/nation/gaz.py             # 법정동·리 이름과 자리 표
python scripts/nation/geoauto.py         # 권역 다각형, 칸 차례, 명소 자리 → scripts/diorama/nation/map.json
python -I scripts/nation/pop.py 자료폴더   # 읍면동 주민등록 인구 → pop.pkl
cd scripts/diorama
python maphouse.py $NATION/homes           # 지도에 세울 한옥·아파트·신도시를 여러 방향으로 굽기
python nation.py $NATION/bake            # 명소와 귀퉁이 굽기. 두 개를 함께 켜면 나누어 굽는다
python nation_make.py $NATION/bake geo.json   # 단계 그림, 인쇄면, 귀퉁이, 가운데 지도, 꾸민 판
python ../nation/one.py dangjin cheonan  # 먼저 나온 도시의 지도를 같은 틀로 다시 그린다 (nation/old.json, 모형은 $OLD)
python ../nation/amb.py                  # 지도 위를 오가는 배와 물결. 지도를 새로 그리면 꼭 다시 돌린다
python ../nation/publish.py              # 그림이 다 된 도시만 게임에 등록
python ../nation/docs.py                 # 전국 표 두 장과 도시별 조사표
python ../nation/home.py                 # 첫 화면 '게임판 보기'에 쓰는 꾸민 판 (칸 자리는 tiles.json)
```

`map.json`이 있으면 자리 계산은 다시 하지 않아도 된다. `routes.test.ts.txt`를 `src/zz-seek.test.ts`로 옮겨 돌리면
네 코스가 모든 칸을 도는 관전 여행 번호를 찾는다.

## 인구 자료

읍면동 주민등록 인구는 행정안전부 주민등록 인구통계 2026년 7월 자료다. 경계와 함께 정리해 둔
[spica07/dot-density-map](https://github.com/spica07/dot-density-map)의 `assets/js/dong/*.js`를 읽는다.
한 읍면동이 판의 여러 권역에 걸치면 나누어 담는다. 좁은 시내 쪽에 조금 더 준다(`heads`). 권역별 정확한 인구가 아니라
어느 동네가 붐비는지 보여 주는 값이다.

지도 한 장을 그리는 데 메모리가 2.3GB쯤 든다. 8GB 기기에서는 두 개까지만 함께 켠다.

## 알아 둘 것

- 칸 차례는 권역 세 곳씩이다. 가장 싼 땅이 든 권역이 처음, 가장 비싼 땅이 든 권역이 마지막이고 34번이 가장 비싸다.
  두 땅이 한 권역이면 싼 땅을 이웃 권역의 가장 싼 땅과 맞바꾼다.
- 땅 소개글은 경계와 표고에서 셈한 방향, 산과 들, 물가, 이웃 동네, 그 안의 명소로 만든다.
- 명소의 자리는 읍면동이나 마을을 기준으로 놓았다. 지도 위 위치가 실제와 조금 다를 수 있다.
- 명소 840곳은 모두 `scripts/diorama/cities/`에 손으로 빚은 장면이다. 장면 식은 `mod('<파일>','<함수>',like='<장면 틀>')`이다.
  `like`는 자료표가 읽는 종류다. 물가 칸, 계절 추천, 소개의 짧은 말이 여기서 나온다. 새 도시를 급히 늘릴 때만 `scenes.py`의 장면 틀을 그대로 쓴다.
  흑백 인쇄면의 물은 장면의 `land(water=…)`에서 저절로 나온다. 장면 틀을 쓸 때 틀 이름만으로 알 수 없으면 `sea=True`를 붙인다.
- 칸마다의 이야기, 단계 이름, 움직임 자리는 `scripts/diorama/nation/looks.json`에 모인다. `python scripts/nation/looks.py [도시…]`가 장면 함수와
  구운 자료에서 뽑아 이 파일과 `city.json`, `nationLife.js`에 한꺼번에 적는다. 무엇을 각색했는지(`note`)와 근거 주소(`ref`)만 손으로 적는다.

## 몇 도시의 그림만 바꿀 때

```
python looks.py chungju jecheon sejong     # 단계 이름과 움직임 자리. publish.py를 --life 없이 돌리면 다른 도시의 자료가 지워진다
python data.py chungju jecheon sejong      # 소개글을 고쳤을 때만
python docs.py chungju jecheon sejong      # 조사표
python amb.py chungju jecheon sejong       # 가운데 지도를 새로 그렸을 때
python home.py chungju jecheon sejong      # 첫 화면에 쓰는 꾸민 판
```

행정동 경계는 판마다 묶음이 달라진다. 세종은 2026년 10월판에서 집현동이 나뉘어 땅 소개글이 달라진다. 지금 판은 2026년 7월판에 맞춰져 있다.
