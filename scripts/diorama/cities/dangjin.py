"""당진: 안국사지, 필경사, 아미미술관, 면천읍성, 장고항 노적봉, 왜목마을, 신리성지, 합덕제, 놀이동산, 한진포구, 솔뫼성지, 출렁다리, 제철소."""
from parts import *
from sigs import SIG, blob
from cities.more import butterflies
from cities.asan import ginkgo

STEP3 = ((0, -4.45), (.12, -3.75), (-.05, -3.05))


# 명소 열두 곳은 cities/spots_d.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'spot_1': 'spot_1', 'spot_2': 'spot_2', 'spot_3': 'spot_3', 'spot_4': 'spot_4', 'steel': 'steel', 'spot_5': 'spot_5', 'spot_6': 'spot_6', 'spot_7': 'spot_7', 'spot_8': 'spot_8', 'spot_9': 'spot_9', 'spot_10': 'spot_10', 'spot_11': 'spot_11', 'spot_12': 'spot_12'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_d'), SPOTS[name])
    raise AttributeError(name)
