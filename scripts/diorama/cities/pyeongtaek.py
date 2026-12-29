"""평택 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from cities.suncheon import _hills
from scenery import portcrane as _crane


BOX = ('#e8503a', '#4f94d0', '#ffc247', '#3fae96', '#f2ede2', '#ff8a3a')


# 명소 열두 곳은 cities/spots_c.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'port': 'port', 'marina': 'marina', 'soriteo': 'soriteo', 'gallery': 'gallery', 'farm': 'farm', 'picnic': 'picnic_', 'utdari': 'utdari', 'jinwi': 'jinwi', 'school': 'school', 'sinjang': 'sinjang', 'market': 'market', 'baedari': 'baedari'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_c'), SPOTS[name])
    raise AttributeError(name)
