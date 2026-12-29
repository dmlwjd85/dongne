"""서산 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY, kkotji, triad
from charm import SIG, blob, hanu, moon, narc, peak, potatoes, saltjar

NARC = ('#ffd83d', '#ffe467', '#ffc928')


# 명소 열두 곳은 cities/spots_d.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'elephant': 'elephant', 'samgilpo': 'samgilpo', 'palbong': 'palbong', 'ganwol': 'ganwol', 'haemi': 'haemi', 'birdland': 'birdland', 'smile': 'smile', 'gaesim': 'gaesim', 'bowon': 'bowon', 'pasture': 'pasture', 'daffodil': 'daffodil', 'dongbu': 'dongbu'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_d'), SPOTS[name])
    raise AttributeError(name)
