"""포항편 받침: 짙은 강판에 리벳을 두르고, 용광로 쇳물처럼 달아오른 띠를 한 줄 넣는다. 나머지 공구는 부산편 것을 함께 쓴다."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "busan"))
from fine import *
import kit


def plinth(depth_px=43, crown=False):
    H = depth_px/ZP
    steel = mat('#39444e', .38, metal=.55, vary=.16, scale=2.2, bump=.12, bscale=30, coat=.15, edge=.5, dirt=.45)
    dark = mat('#20282f', .45, metal=.4, vary=.12, edge=.4)
    pale = mat('#c9d2d6', .3, metal=.5, vary=.06, coat=.3, edge=.4)
    gold = mat('#f4b53c', .3, metal=.45, vary=.05, coat=.3)
    hot = mat('#ff7a1c', .5, vary=.1, glow=2.6 if crown else 1.5, edge=0, dirt=0)
    plate(-H, -H+.16, 0, dark)
    plate(-H+.16, -.60, .02, steel)
    plate(-.60, -.53, -.03, pale, .03)
    plate(-.53, -.36, .03, hot, .02)
    plate(-.36, -.29, -.03, pale, .03)
    plate(-.29, -.2, .0, dark)
    ring(-.2, -.03, .19, .26, gold if crown else pale, .05)
    ring(-.2, .16, .12, .22, dark, .03)
    # 앞면의 강판 이음매와 리벳
    zc, zh = (-H+.16-.60)/2, (H-.76)
    n = 5
    for i in range(1, n):
        x = -4.4+8.8*i/n
        box(x, -D/2+.0, -H+.17, .035, .06, zh, dark, .005)
    for i in range(n):
        for q in (.10, .90):
            for z in ((zc,) if zh < .5 else (zc-zh*.27, zc+zh*.27)):
                x = -4.4+8.8*(i+q)/n
                beam((x, -D/2+.05, z), (x, -D/2-.06, z), .075, pale, n=14, r2=.05)


kit.plinth = plinth
