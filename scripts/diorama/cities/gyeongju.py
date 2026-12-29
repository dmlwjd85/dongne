"""경주 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY


# 명소 열두 곳은 cities/spots_b.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'yangnam': 'yangnam', 'munmu': 'munmu', 'gampo': 'gampo', 'yangdong': 'yangdong', 'gjexpo': 'gjexpo', 'grotto': 'grotto', 'cheom': 'cheom', 'bellgj': 'bellgj', 'wolji': 'wolji', 'hwangri': 'hwangri', 'daereung': 'daereung', 'bulguk': 'bulguk'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_b'), SPOTS[name])
    raise AttributeError(name)
