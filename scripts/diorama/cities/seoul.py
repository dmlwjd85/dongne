"""서울 12곳."""
from parts import *
from parts import stadium as _stadium
from cities.chungnam import slabs_, STEP, WAY
from cities.cheonan import _ball, _cup


# 명소 열두 곳은 cities/spots_a.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'lotte': 'lotte', 'forest': 'forest', 'ddp': 'ddp', 'bukchon': 'bukchon', 'palace': 'palace', 'bukhansan': 'bukhansan', 'sangam': 'sangam', 'botanic': 'botanic', 'assembly': 'assembly', 'banpo': 'banpo', 'museum': 'museum', 'namsan': 'namsan'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_a'), SPOTS[name])
    raise AttributeError(name)
