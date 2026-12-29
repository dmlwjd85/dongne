"""아산 12곳."""
from cities.more import *
from cities.gongju import *                                     # 밤송이, 돌짐승 같은 부품도 빌려 쓴다
from cities.more import person, statue


# 명소 열두 곳은 cities/spots_e.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'yeongin': 'yeongin', 'gongseri': 'gongseri', 'bonggok': 'bonggok', 'hyeonchungsa': 'hyeonchungsa', 'gokgyo': 'gokgyo', 'flowerhouse': 'flowerhouse', 'onyangjang': 'onyangjang', 'folkmuseum': 'folkmuseum', 'onyangspa': 'onyangspa', 'maengssi': 'maengssi', 'jijunghae': 'jijunghae', 'oeam': 'oeam'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_e'), SPOTS[name])
    raise AttributeError(name)
