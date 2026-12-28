"""가운데 그림 지도에 흩뿌리는 작은 나무 덩이, 배, 등대, 물결."""
from parts import *
from sigs import SIG
from cities.corners import _ferry
from scenes import BLU, WHT


def grove0():
    for x, y, h, k in ((-1.5, .6, 3.6, 1), (1.3, 1.0, 4.0, 2), (0, -1.1, 3.4, 3)):
        tree(x, y, .1, h, GREEN, k, 1.1)


def grove1():
    for x, y, h, k in ((-1.3, .8, 3.8, 4), (1.5, .4, 3.4, 5), (.1, -1.0, 3.7, 6), (.2, 2.0, 3.6, 7)):
        tree(x, y, .1, h, DARK if k % 2 else GREEN, k, 1.1)


def grove2():
    pines([(-1.7, .3, .1, 3.8), (0, 1.2, .1, 4.6), (1.7, .2, .1, 3.9), (.2, -1.3, .1, 3.5)], 3)


def grove3():
    pines([(-1.2, .8, .1, 4.4), (1.2, .9, .1, 4.0), (0, -.9, .1, 3.6)], 5)


def grove4():
    tree(-1.0, .5, .1, 3.8, LIME, 3, 1.1); tree(1.2, .3, .1, 3.5, GREEN, 5, 1.1)


def bloom0():
    cherry(-.9, .4, .1, 3.7, 3); cherry(1.3, .1, .1, 3.2, 5)


def solo0():
    tree(0, 0, .1, 4.0, GREEN, 3, 1.15)


def solo1():
    pines([(0, 0, .1, 4.4)], 3)


def boat0():
    boat(0, 0, .02, 1.9, .2)


def boat1():
    boat(0, 0, .02, 1.7, 2.9, BLU)


def boat2():
    yacht([(0, 0, 1.9, WHT)])


def boat3():
    _ferry(0, 0, 1.7)


def light0():
    lighthouse(0, 0, 0, 5.2, .80)


def peak0():
    crag(0, .4, 0, 3.4, 1.5, 5.4, 22, 3, moss='#7db556', sharp=1.3, r=.6)


def peak1():
    crag(0, .4, 0, 3.0, 1.4, 4.4, 18, 5, moss='#7db556', sharp=1.2, r=.6)
