"""전국 도시의 명소와 귀퉁이를 자료표에서 읽어 빚는다.

  python nation.py <구운 폴더> [도시 ...]     nation/*.txt에 적힌 도시를 굽는다. 이미 구운 칸은 건너뛴다

자료표 한 줄: 칸 번호, 장면 식(scenes.py) | 소개 | 한마디 더. @로 시작하는 줄이 도시, C로 시작하는 줄이 귀퉁이다.
여러 개를 동시에 켜면 남은 칸을 나누어 굽는다.
"""
import os, re, sys, json, glob, time, zlib, inspect, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SPOT = (5, 7, 10, 12, 13, 14, 19, 22, 25, 28, 32, 35)


def table(where=os.path.join(HERE, 'nation')):
    out = {}
    for p in sorted(glob.glob(os.path.join(where, '*.txt'))):
        c = None
        for ln in open(p, encoding='utf8'):
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'):
                continue
            if ln[0] == '@':
                k, hook, body = ln[1:].split('|')[:3]
                c = out[k.strip()] = dict(hook=hook, body=body, spots={}, corner={})
            elif ln.startswith('C '):
                c['corner'] = dict(t.split('=', 1) for t in ln[2:].split())
            else:
                n, r = ln.split(' ', 1)
                e, a, b = r.split('|')[:3]
                c['spots'][int(n)] = (e.strip(), a.strip(), b.strip())
    return out


def extras(S):
    """장면 식에 자주 나오지만 상징물 모음에 없던 것."""
    C, K, E, R, B, H, TOY, blob, math = (S[k] for k in ('C', 'K', 'E', 'R', 'B', 'H', 'TOY', 'blob', 'math')); D = C.disc
    RED, BLU, YEL, WHT, GRN = (S[k] for k in ('RED', 'BLU', 'YEL', 'WHT', 'GRN'))
    def note(x, y, z, s=1, rz=0):
        blob([(E((-.45, 0, .30), (.36, .24, .26)), '#7a5cc8'), (E((.55, 0, .42), (.36, .24, .26)), '#7a5cc8', .02), (K((-.14, 0, .34), (-.14, 0, 1.75), .09), '#7a5cc8', .02), (K((.86, 0, .46), (.86, 0, 1.9), .09), '#7a5cc8', .02), (R([(-.14, 0, 1.7), (.35, 0, 1.95), (.86, 0, 1.85)], .17), '#9a7ce0', .03)], x, y, z, s, rz)
    def candle(x, y, z, s=1, rz=0):
        blob([(K((0, 0, .1), (0, 0, 1.25), .34, .32), '#fff6e6'), (E((0, 0, .06), (.56, .56, .12)), '#e8b84a', .02), (E((.12, -.1, 1.22), (.22, .2, .18)), '#fffdf6', .05), (E((0, 0, 1.62), (.17, .17, .33)), '#ffb53d', .02), (E((0, -.06, 1.55), (.09, .13, .18)), '#fff3a0', .01)], x, y, z, s, rz)
    def toilet(x, y, z, s=1, rz=0):
        blob([(E((0, -.1, .72), (.62, .72, .36)), WHT), (K((0, 0, .05), (0, 0, .6), .34, .42), WHT, .06), (B((0, .62, 1.15), (.56, .20, .52), .12), WHT, .05), (H((0, -.12, .98), .46, .12, squash=1.12), '#8fc4e0', .02), (E((0, -.12, .94), (.36, .42, .08)), '#5cc2d2', .01), (E((.3, .42, 1.62), (.12, .08, .06)), '#c8ccd4', .01)], x, y, z, s, rz)
    def moon(x, y, z, s=1, rz=0):
        blob([(E((0, 0, 1.0), (.95, .55, .95)), '#ffe9a0'), (E((-.3, -.4, 1.25), (.2, .12, .2)), '#f0cf70', .02), (E((.35, -.42, .75), (.26, .12, .24)), '#f0cf70', .02)], x, y, z, s, rz)
    def squirrel(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .55), (.38, .34, .52)), '#c98a55'), (E((0, -.12, 1.18), (.34, .32, .30)), '#c98a55', .06), (E((0, -.26, .5), (.24, .14, .34)), '#fff0d8', .03), (R([(.15, .3, .15), (.45, .5, .8), (.35, .5, 1.45), (.05, .35, 1.6)], .27), '#a8683a', .06), (E((-.2, -.1, 1.48), (.09, .07, .13)), '#a8683a', .02), (E((.2, -.1, 1.48), (.09, .07, .13)), '#a8683a', .02), (E((-.13, -.42, 1.22), (.05, .04, .06)), '#2a2a33', .005), (E((.13, -.42, 1.22), (.05, .04, .06)), '#2a2a33', .005), (E((0, -.42, .72), (.15, .12, .15)), '#8a5a3c', .01)], x, y, z, s, rz)
    def flag_(x, y, z, s=1, rz=0):
        S['flags']([(x-.45*s, y, z), (x+.45*s, y+.1, z)], (RED, YEL), 2.6*s)
    def lamp_(x, y, z, s=1, rz=0):
        S['lantern'](x, y, z, 1.45*s)
    def house_(x, y, z, s=1, rz=0):
        S['cottage'](x, y, z, 1.0*s, '#fff3dc', '#d9573f') if 'cottage' in S else S['cottage_'](x, y, 1)
    def pav_(x, y, z, s=1, rz=0):
        S['pavilion'](x, y, z, 1.05*s)
    def light_(x, y, z, s=1, rz=0):
        S['lighthouse'](x, y, z, 2.9*s, .46*s)
    def ferry_(x, y, z, s=1, rz=0):
        S['_ferry'](x, y, .95*s)
    def bigpine(x, y, z, s=1, rz=0):
        S['oldpine'](x, y, z-.03, 3.8*s, 4, 1)
    def bigtree(x, y, z, s=1, rz=0):
        S['tree'](x, y, z-.05, 4.6*s, S['GOLD'], 5)
    def hwaro(x, y, z, s=1, rz=0):
        S['firework'](x, y, z+3.3*s, .95*s); S['firework'](x-1.6*s, y+.2, z+2.5*s, .65*s, (BLU, '#ff9dbd', WHT))
    ORG, PNK, GRY = S['ORG'], S['PNK'], S['GRY']
    def flower_(c, mid='#ffd23d', n=6):
        def f(x, y, z, s=1, rz=0):
            blob([(K((0, .05, 0), (0, .05, 1.0), .09), '#4f9a48')]+[(E((.52*math.cos(2*math.pi*i/n), 0, 1.45+.52*math.sin(2*math.pi*i/n)), (.34, .20, .34)), c, .05) for i in range(n)]+[(E((0, -.12, 1.45), (.30, .22, .30)), mid, .03), (E((.38, 0, .45), (.36, .14, .14)), '#5fae52', .04)], x, y, z, s, rz)
        return f
    def lotus_(x, y, z, s=1, rz=0):
        S['lotus'](x, y, z+.05, .95*s)
    def turtleship(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .45), (1.55, .72, .52)), '#8a5a3c'), (E((0, 0, .92), (1.35, .66, .42)), '#4f7a5a', .05)]+[(K((-.9+.45*i, 0, 1.2), (-.9+.45*i, 0, 1.55), .07, .02), '#d8d4c8', .01) for i in range(5)]+[(R([(1.35, 0, .8), (1.8, 0, 1.15), (1.75, 0, 1.6), (2.05, 0, 1.75)], .20), '#d9a13a', .05), (E((2.1, 0, 1.75), (.30, .22, .20)), '#e8b84a', .05), (E((2.1, -.2, 1.85), (.05, .05, .06)), '#2a2a33', .005)]+[(K((-.9+.6*i, -.6, .35), (-1.1+.6*i, -1.15, .02), .06), '#d9a066', .01) for i in range(4)]+[(K((-.35, 0, 1.2), (-.35, 0, 2.6), .06), '#8a5a3c', .01), (B((-.35, 0, 2.05), (.50, .05, .42), .06), '#f3e2c0', .01)], x, y, z, .85*s, rz)
    def gem(x, y, z, s=1, rz=0):
        for u, v, q, c in ((0, 0, 1.0, '#6fd0ff'), (-.85, .1, .62, '#ff8fc0'), (.85, -.1, .70, '#b98cff')):
            blob([(S['S']((0, 0, 0), [(0, .30), (.75, .62), (1.05, .60), (1.45, .10)]), c), (E((-.18, -.45, .95), (.13, .08, .22)), WHT, .02)], x+u*s, y+v*s, z, q*s, rz)
    def bowl(x, y, z, s=1, rz=0):
        blob([(S['S']((0, 0, 0), [(0, .38), (.12, .42), (.55, .92), (.85, 1.0)]), '#e8b84a'), (E((0, 0, .82), (.86, .86, .10)), '#fff6e0', .02), (E((0, 0, .95), (.60, .60, .20)), '#fffdf6', .04)], x, y, z, s, rz)
    def bicycle(x, y, z, s=1, rz=0):
        q = S['pi']/2
        blob([(H((-.75, 0, .62), .55, .08, (q, 0, 0)), '#3a3a46'), (H((.75, 0, .62), .55, .08, (q, 0, 0)), '#3a3a46'), (K((-.75, 0, .62), (-.15, 0, 1.25), .07), RED, .01), (K((-.15, 0, 1.25), (.6, 0, 1.25), .07), RED, .02), (K((.75, 0, .62), (.55, 0, 1.5), .07), RED, .02), (K((-.15, 0, 1.25), (.05, 0, .6), .07), RED, .02), (K((.05, 0, .6), (.6, 0, 1.25), .07), RED, .02), (K((-.75, 0, .62), (.05, 0, .6), .06), RED, .02), (E((-.2, 0, 1.45), (.26, .14, .08)), '#6a4a3a', .01), (K((.35, 0, 1.58), (.75, 0, 1.52), .06), '#6a4a3a', .01)], x, y, z, s, rz)
    def gull_(x, y, z, s=1, rz=0):
        S['rocks']([(x, y, z, .55*s)], 4); S['gull'](x-.05, y-.05, z+.55*s, 1.55*s)
    def tent_(x, y, z, s=1, rz=0):
        blob([(S['S']((0, 0, 0), [(0, 1.05), (.5, .72), (1.05, .28), (1.25, .06)]), '#ff8a5a'), (E((0, -.82, .32), (.34, .28, .48)), '#6a4a3a', .02), (E((0, 0, 1.3), (.09, .09, .12)), '#ffd23d', .01)], x, y, z, s, rz)
    def helmet(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .55), (.80, .80, .62)), '#ffb52e'), (E((0, -.25, .28), (.98, 1.0, .12)), '#ffb52e', .05), (R([(0, -.75, .55), (0, -.2, 1.2), (0, .5, 1.05)], .10), WHT, .02), (E((0, -.78, .62), (.18, .10, .18)), RED, .02)], x, y, z, s, rz)
    def palm(x, y, z, s=1, rz=0):
        blob([(R([(0, 0, 0), (.12, 0, .9), (.02, 0, 1.9), (.2, 0, 2.7)], .16), '#b8824e')]+[(R([(.2, 0, 2.7), (.2+.7*math.cos(a), .5*math.sin(a), 3.0), (.2+1.35*math.cos(a), .9*math.sin(a), 2.45)], .17), ('#4f9a48', '#6ab558')[i % 2], .03) for i, a in enumerate((0, 1.05, 2.1, 3.14, 4.2, 5.2))]+[(E((.05, -.18, 2.6), (.16, .16, .18)), '#a8683a', .02), (E((.38, -.18, 2.55), (.16, .16, .18)), '#a8683a', .02)], x, y, z, s, rz)
    def giraffe(x, y, z, s=1, rz=0):
        c, d = '#f0c25a', '#b8783a'
        blob([(E((0, .1, 1.0), (.62, .40, .42)), c)]+[(K((u, v, 0), (u*.8, v, .9), .11), c, .05) for u in (-.4, .4) for v in (-.12, .3)]+[(K((.45, 0, 1.15), (.72, -.1, 2.5), .19, .15), c, .08), (E((.86, -.2, 2.62), (.34, .22, .20)), c, .06), (K((.66, 0, 2.75), (.64, 0, 3.0), .05), d, .01), (K((.84, .02, 2.75), (.86, .02, 3.0), .05), d, .01), (E((.86, -.40, 2.70), (.05, .04, .06)), '#2a2a33', .005)]+[(E((u, -.28, w), (.14, .08, .14)), d, .01) for u, w in ((-.3, 1.1), (.05, .95), (.3, 1.2))]+[(E((.52+.08*i, -.16-.03*i, 1.5+.35*i), (.10, .07, .12)), d, .01) for i in range(3)], x, y, z, s, rz)
    def elephant(x, y, z, s=1, rz=0):
        c = '#a9b4c6'
        blob([(E((0, .15, .95), (.85, .62, .68)), c)]+[(K((u, v, 0), (u, v, .7), .24), c, .08) for u in (-.45, .45) for v in (-.1, .5)]+[(E((.55, -.3, 1.35), (.52, .46, .48)), c, .10), (E((.15, -.42, 1.45), (.34, .14, .42)), '#c0c9d8', .04), (R([(.85, -.6, 1.2), (1.1, -.75, .8), (1.15, -.8, .4), (1.4, -.85, .35)], .14), c, .06), (E((.78, -.70, 1.52), (.05, .04, .06)), '#2a2a33', .005)], x, y, z, s, rz)
    def swing(x, y, z, s=1, rz=0):
        blob([(K((-1.0, 0, 0), (-.75, 0, 2.6), .11), '#b8743f'), (K((1.0, 0, 0), (.75, 0, 2.6), .11), '#b8743f'), (K((-.85, 0, 2.6), (.85, 0, 2.6), .11), '#b8743f', .03), (K((-.3, 0, 2.55), (-.34, -.45, .75), .04), '#fff3dc', .005), (K((.3, 0, 2.55), (.26, -.45, .75), .04), '#fff3dc', .005), (B((-.04, -.46, .70), (.46, .16, .06), .05), RED, .01)], x, y, z, s, rz)
        S['person'](x-.04*s, y-.46*s, z+.72*s, 1.05*s, 2)
    def mapletree(x, y, z, s=1, rz=0):
        S['tree'](x, y, z-.05, 3.4*s, S['FOREST']['maple'], 5)
    def blossom(x, y, z, s=1, rz=0):
        S['cherry'](x, y, z-.05, 3.5*s, 4)
    def star(x, y, z, s=1, rz=0):
        blob([(E((0, 0, 1.0), (.50, .28, .50)), '#ffd23d')]+[(K((0, 0, 1.0), (.95*math.sin(a), 0, 1.0+.95*math.cos(a)), .34, .09), '#ffd23d', .10) for a in [2*math.pi*i/5 for i in range(5)]]+[(E((-.17, -.30, 1.08), (.06, .05, .09)), '#3a3040', .005), (E((.17, -.30, 1.08), (.06, .05, .09)), '#3a3040', .005)], x, y, z, s, rz)
    def sun(x, y, z, s=1, rz=0):
        blob([(E((0, 0, 1.05), (.72, .40, .72)), '#ff9a3a')]+[(E((1.02*math.cos(a), 0, 1.05+1.02*math.sin(a)), (.17, .13, .17)), '#ffc53a', .01) for a in [2*math.pi*i/9 for i in range(9)]]+[(E((-.22, -.40, 1.12), (.06, .05, .09)), '#3a3040', .005), (E((.22, -.40, 1.12), (.06, .05, .09)), '#3a3040', .005)], x, y, z, s, rz)
    def bench_(x, y, z, s=1, rz=0):
        S['bench'](x, y, z, 1.25*s, .1)
    def fount(x, y, z, s=1, rz=0):
        S['fountain'](x, y, z, 1.05*s)
    def castle(x, y, z, s=1, rz=0):
        blob([(B((0, 0, .55), (.95, .5, .55), .10), '#d9cbb8')]+[(K((u, v, 0), (u, v, 1.45), .32), '#e6dac6', .03) for u, v in ((-.95, 0), (.95, 0), (0, .3))]+[(S['S']((u, v, 1.42), [(0, .42), (.7, .05)]), c, .02) for u, v, c in ((-.95, 0, '#e8604c'), (.95, 0, '#4f94d0'), (0, .3, '#ffb53d'))]+[(E((0, -.52, .3), (.24, .12, .36)), '#6a4a3a', .01)], x, y, z, s, rz)
    def frog(x, y, z, s=1, rz=0):
        c = '#6fbf52'
        blob([(E((0, 0, .45), (.62, .55, .42)), c), (E((0, -.2, .85), (.50, .42, .34)), c, .08), (E((-.26, -.3, 1.18), (.17, .16, .18)), c, .05), (E((.26, -.3, 1.18), (.17, .16, .18)), c, .05), (E((-.26, -.45, 1.2), (.09, .05, .10)), WHT, .01), (E((.26, -.45, 1.2), (.09, .05, .10)), WHT, .01), (E((-.26, -.50, 1.2), (.05, .03, .06)), '#2a2a33', .004), (E((.26, -.50, 1.2), (.05, .03, .06)), '#2a2a33', .004), (E((0, -.42, .42), (.36, .20, .30)), '#e6f0b8', .03), (E((-.58, -.1, .2), (.26, .36, .16)), c, .05), (E((.58, -.1, .2), (.26, .36, .16)), c, .05)], x, y, z, s, rz)
    def bat(x, y, z, s=1, rz=0):
        c = '#d9a13a'
        blob([(E((0, 0, 1.3), (.30, .26, .38)), c), (E((0, -.06, 1.72), (.26, .24, .24)), c, .05), (K((-.14, 0, 1.85), (-.2, 0, 2.12), .09, .03), c, .02), (K((.14, 0, 1.85), (.2, 0, 2.12), .09, .03), c, .02)]+[(E((q*.62, .05, 1.42), (.48, .09, .26)), '#8a5a3c', .04) for q in (-1, 1)]+[(E((q*1.12, .05, 1.32), (.30, .08, .20)), '#8a5a3c', .04) for q in (-1, 1)]+[(E((q*.1, -.28, 1.76), (.05, .04, .06)), '#2a2a33', .004) for q in (-1, 1)]+[(K((0, .1, 0), (0, .1, 1.0), .05), '#c9b8a0', .005)], x, y, z, s, rz)
    def fan(x, y, z, s=1, rz=0):
        blob([(E((0, 0, 1.25), (.95, .10, .85)), '#fff6e6'), (R([(-.6, -.12, 1.1), (-.1, -.14, 1.6), (.55, -.12, 1.2)], .10), RED, .02), (E((.2, -.13, .95), (.22, .07, .20)), BLU, .02), (K((0, 0, .45), (0, 0, 0), .10), '#a8683a', .02)], x, y, z, s, rz)
    def cloudsun(x, y, z, s=1, rz=0):
        blob([(E((.45, .2, 1.65), (.52, .32, .52)), '#ffb53d'), (E((-.35, -.1, 1.15), (.55, .36, .42)), WHT, .03), (E((.25, -.1, 1.05), (.55, .36, .36)), WHT, .10), (E((-.05, -.12, 1.4), (.45, .34, .38)), WHT, .10), (K((-.4, -.1, .55), (-.45, -.1, .3), .07), '#5fb4e8', .005), (K((0, -.1, .5), (-.05, -.1, .25), .07), '#5fb4e8', .005), (K((.4, -.1, .55), (.35, -.1, .3), .07), '#5fb4e8', .005)], x, y, z, s, rz)
    def cotton(x, y, z, s=1, rz=0):
        blob([(K((0, 0, 0), (0, 0, 1.0), .08), '#8a5a3c')]+[(E((u, 0, w), (.34, .30, .32)), WHT, .06) for u, w in ((-.3, 1.25), (.3, 1.25), (0, 1.55), (0, 1.1))]+[(E((0, .05, .9), (.5, .2, .14)), '#8a5a3c', .02), (E((.4, 0, .4), (.34, .12, .14)), '#5fae52', .03)], x, y, z, s, rz)
    def ray(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .35), (1.05, .70, .20)), '#c98a9a'), (E((0, -.35, .42), (.45, .45, .20)), '#c98a9a', .08), (R([(0, .6, .35), (.1, 1.2, .4), (-.1, 1.7, .5)], .07), '#a86a7c', .03), (E((-.2, -.65, .60), (.08, .06, .08)), WHT, .01), (E((.2, -.65, .60), (.08, .06, .08)), WHT, .01)], x, y, z, s, rz)
    def seaweed(x, y, z, s=1, rz=0):
        for i in range(3):
            blob([(B((-.75+.75*i, 0, .85), (.30, .07, .75), .05), '#2f4a3c'), (E((-.75+.75*i, -.08, 1.1), (.12, .03, .2)), '#4a6a55', .02)], x, y, z, s, rz)
        blob([(K((-1.2, .1, 1.65), (1.2, .1, 1.65), .07), '#b8743f'), (K((-1.15, .1, 0), (-1.15, .1, 1.7), .07), '#b8743f'), (K((1.15, .1, 0), (1.15, .1, 1.7), .07), '#b8743f')], x, y, z, s, rz)
    def gimbap(x, y, z, s=1, rz=0):
        for u, w in ((-.62, .5), (.62, .5), (0, 1.35)):
            blob([(D((0, 0, w), .56, .36, .10), '#2f3a36'), (D((0, -.12, w), .46, .34, .08), '#fffdf6', .01), (E((0, -.36, w), (.13, .10, .13)), ORG, .01), (E((.18, -.36, w+.1), (.10, .09, .10)), '#ffd23d', .01), (E((-.16, -.36, w-.08), (.11, .09, .10)), '#5fae52', .01)], x+u*s, y, z, s, rz)
    def shark(x, y, z, s=1, rz=0):
        c = '#7f9ab4'
        blob([(E((0, 0, .75), (1.25, .45, .45)), c), (E((.1, -.12, .58), (1.0, .38, .28)), WHT, .04), (S['S']((-.05, 0, 1.0), [(0, .32), (.6, .06)]), c, .05), (E((-1.3, 0, 1.0), (.18, .12, .48)), c, .08), (E((.35, -.52, .55), (.34, .28, .09)), c, .04), (E((.92, -.34, .92), (.06, .05, .07)), '#2a2a33', .004)], x, y, z, s, rz)
    def surf(x, y, z, s=1, rz=0):
        blob([(E((0, 0, 1.25), (.42, .12, 1.25)), '#5cc2d2'), (E((0, -.08, 1.25), (.10, .09, 1.15)), WHT, .02), (E((0, -.1, 1.7), (.24, .06, .2)), YEL, .02)], x, y, z, s, rz)
    def skewer(x, y, z, s=1, rz=0):
        for i, u in enumerate((-.5, .05, .6)):
            blob([(K((0, 0, .1), (.12, 0, 2.1), .05), '#d9b066')]+[(E((.02+.06*j, 0, .75+.36*j), (.24, .18, .17)), ('#e0523a', '#e8743a', '#d9452f')[j % 3], .03) for j in range(4)], x+u*s, y+.1*i*s, z, s, rz)
    def pterosaur(x, y, z, s=1, rz=0):
        c = '#c98a55'
        blob([(E((0, 0, 1.4), (.42, .28, .26)), c), (E((.52, -.05, 1.72), (.26, .18, .18)), c, .08), (K((.68, -.08, 1.7), (1.25, -.1, 1.6), .10, .03), '#e8b84a', .03), (K((.42, 0, 1.85), (.05, 0, 2.15), .10, .03), RED, .03)]+[(E((q*.7-.05, .1, 1.62), (.62, .22, .10)), c, .05) for q in (-1, 1)]+[(E((q*1.35-.05, .15, 1.75), (.36, .16, .08)), '#a8683a', .05) for q in (-1, 1)]+[(K((-.1, .1, 0), (-.1, .1, 1.2), .06), '#c9b8a0', .005)], x, y, z, s, rz)
    def sweetpotato(x, y, z, s=1, rz=0):
        blob([(E((-.35, 0, .38), (.75, .36, .34)), '#b0486a'), (E((.45, .1, .75), (.70, .34, .32)), '#c45a7c', .02), (E((.95, -.12, .8), (.20, .25, .24)), '#ffd76a', .02)], x, y, z, s, rz)
    def angel(x, y, z, s=1, rz=0):
        blob([(E((q*.62, 0, 1.35-.32*i), (.55-.12*i, .10, .24)), WHT, .04) for q in (-1, 1) for i in range(3)]+[(H((0, 0, 2.05), .32, .07, squash=.5), '#ffd23d', .01), (B((0, .15, 1.0), (1.35, .10, 1.0), .08), '#8fc4e0', .0)], x, y, z, s, rz)
    def jujube(x, y, z, s=1, rz=0):
        blob([(E((u, v, w), (.36, .34, .46)), c, .02) for u, v, w, c in ((-.45, 0, .45, '#a8382c'), (.4, .05, .45, '#c4502f'), (0, -.2, .95, '#8f2f2a'))]+[(E((.35, 0, 1.4), (.34, .12, .14)), '#5fae52', .03), (K((0, -.1, 1.35), (.05, 0, 1.6), .05), '#8a5a3c', .02)], x, y, z, s, rz)
    def ice(x, y, z, s=1, rz=0):
        for u, v, w, q in ((-.5, 0, 0, .9), (.45, .1, 0, 1.0), (0, -.1, .85, .8)):
            blob([(B((0, 0, .45), (.42, .38, .42), .10), '#bfe8f8'), (E((-.15, -.38, .62), (.12, .05, .10)), WHT, .02)], x+u*s, y+v*s, z+w*s, q*s, rz)
    def gamepad(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .85), (.95, .24, .48)), '#5b6fc8'), (E((-.72, 0, .62), (.36, .24, .46)), '#5b6fc8', .08), (E((.72, 0, .62), (.36, .24, .46)), '#5b6fc8', .08), (B((-.45, -.25, .92), (.22, .06, .07), .04), WHT, .01), (B((-.45, -.25, .92), (.07, .06, .22), .04), WHT, .01), (E((.38, -.26, .98), (.10, .06, .10)), RED, .01), (E((.62, -.26, .84), (.10, .06, .10)), YEL, .01)], x, y, z, s, rz)
    def baobab(x, y, z, s=1, rz=0):
        blob([(S['S']((0, 0, 0), [(0, .62), (.8, .58), (1.7, .42), (2.1, .30)]), '#b89a7c')]+[(K((0, 0, 1.9), (.85*math.cos(a), .4*math.sin(a), 2.6), .14, .07), '#b89a7c', .05) for a in (0, 1.2, 2.2, 3.14, 4.6)]+[(E((.95*math.cos(a), .45*math.sin(a), 2.75), (.42, .34, .22)), ('#5fae52', '#7fc45e')[i % 2], .03) for i, a in enumerate((0, 1.2, 2.2, 3.14, 4.6))], x, y, z, s, rz)
    def yacht_(x, y, z, s=1, rz=0):
        S['yacht']([(x, y, 1.35*s, WHT)])
    def boat_(x, y, z, s=1, rz=0):
        S['boat'](x, y, z, 1.15*s, .15)
    def gift(x, y, z, s=1, rz=0):
        for u, w, c, q in ((-.42, 0, RED, .9), (.5, 0, '#4f94d0', .8), (0, .98, '#ffd23d', .7)):
            blob([(B((0, 0, .55), (.55, .50, .55), .10), c), (B((0, -.02, .55), (.12, .53, .57), .04), WHT, .01), (E((-.16, 0, 1.2), (.18, .10, .12)), WHT, .02), (E((.16, 0, 1.2), (.18, .10, .12)), WHT, .02)], x+u*s, y, z+w*s, q*s, rz)
    def watermelon(x, y, z, s=1, rz=0):
        blob([(E((0, 0, .75), (.82, .78, .74)), '#4f9a48')]+[(R([(.8*math.sin(a)*.2, -.75*math.cos(a), 1.35), (.8*math.sin(a), -.75*math.cos(a), .75), (.8*math.sin(a)*.3, -.75*math.cos(a), .15)], .08), '#2f6a38', .03) for a in (-1.0, -.35, .35, 1.0)]+[(K((0, 0, 1.45), (.1, 0, 1.7), .06), '#8a5a3c', .02)], x, y, z, s, rz)
    def cabbage(x, y, z, s=1, rz=0):
        for u, v, q in ((-.6, .1, .85), (.55, 0, .9), (0, -.5, .7)):
            blob([(E((0, 0, .5), (.55, .55, .55)), '#cfe6a0')]+[(E((.42*math.cos(a), .42*math.sin(a), .42), (.32, .32, .42)), '#8fc45e', .05) for a in (.3, 1.6, 2.9, 4.2, 5.4)], x+u*s, y+v*s, z, q*s, rz)
    def reed(x, y, z, s=1, rz=0):
        S['silvergrass']([(x-.8*s+.4*i*s, y+.15*(i % 2), z, 1.9*s) for i in range(5)], 3)
    def rope_(x, y, z, s=1, rz=0):
        blob([(H((0, 0, .5), .9, .32, squash=.7), '#e0b060'), (H((0, 0, 1.0), .62, .28, squash=.7), '#d49a45', .04)], x, y, z, s, rz)
    S['SIG'].update(flower=flower_('#ff8fb4'), rose=flower_('#e0385a', '#ff8a9a', 7), camellia=flower_('#e0303a', '#ffd23d', 5), azalea=flower_('#ff7fb0', '#fff0c0', 5), lotus=lotus_, turtleship=turtleship, gem=gem, bowl=bowl, bicycle=bicycle, gull=gull_, tent=tent_, helmet=helmet, palm=palm, giraffe=giraffe, swing=swing, maple=mapletree, star=star, bench=bench_, castle=castle, frog=frog, elephant=elephant, blossom=blossom, sun=sun, bat=bat, fan=fan, cloudsun=cloudsun, cotton=cotton, fountain=fount, ray=ray, seaweed=seaweed, gimbap=gimbap, shark=shark, surf=surf, skewer=skewer, pterosaur=pterosaur, sweetpotato=sweetpotato, angel=angel, jujube=jujube, ice=ice, gamepad=gamepad, baobab=baobab, yacht=yacht_, boat=boat_, gift=gift, watermelon=watermelon, cabbage=cabbage, reed=reed, rope=rope_)
    S['SIG'].update(note=note, candle=candle, toilet=toilet, moon=moon, squirrel=squirrel, flag=flag_, lantern=lamp_, house=house_, pavilion=pav_, lighthouse=light_, ferry=ferry_, oldpine=bigpine, oldtree=bigtree, firework=hwaro)
    import zoo
    zoo.extras(S['SIG'])
    S['SIG'].update(oldpine=bigpine, oldtree=bigtree, house=house_, pavilion=pav_)


ALIAS = dict(clam='shell', grill='fire', dove='gull', ferriswheel='wheel', musicnote='note', trumpet='note', music='note', seagull='penguin', lampstone='lantern', stupa='tower3', torch='fire', sesame='onggi', ricecake='stew', heron='crane', hangul='book', cruise='ferry', wallstone='none', hanbok='none', gate='none', heart2='heart')


def scene(expr, seed):
    """식을 돌린다. 모르는 상징물 이름과 모르는 값은 빼고 그린다."""
    import scenes
    S = scenes.__dict__
    if 'oldpine' not in S['SIG']:
        extras(S)
    scenes.SEED[0] = seed

    def fix(s):
        if isinstance(s, str):
            s = ALIAS.get(s, s)
            return s if s in S['SIG'] and s != 'none' else None
        if isinstance(s, (list, tuple)):
            q = [(fix(n), float(x), float(y), float(k)) for n, x, y, k in s]
            return [t for t in q if t[0] and t[3] > 0] or None
        return None
    env = dict(S)

    def mod(city, fn, like=None, sea=False):                      # like와 sea는 자료표가 읽는다: 어떤 종류의 곳인지, 흑백 면에 물을 그릴지
        import importlib
        return getattr(importlib.import_module('cities.'+city), fn)()
    env['mod'] = mod
    for n, f in list(S.items()):
        if inspect.isfunction(f) and f.__module__ == 'scenes' and 'sig' in inspect.signature(f).parameters:
            def g(*a, _f=f, **k):
                P = inspect.signature(_f).parameters
                for q in [q for q in k if q not in P]:
                    print('  빼는 값', _f.__name__, q, flush=True); k.pop(q)
                if k.get('floor') == 'way':
                    k.pop('floor')
                if k.get('cols') == 'basalt':
                    k['cols'] = ('#5a545c', '#6d666e', '#47424a')
                if 'sig' in k:
                    was = k['sig']; k['sig'] = fix(k['sig'])
                    if was and not k['sig'] and was not in ('none',):
                        print('  없는 상징물', was, flush=True)
                return _f(*a, **k)
            env[n] = g
    return eval(expr, env)


# ------------------------------------------------------------------ 귀퉁이
def corner(city, kind, C_, seed):
    import scenes
    keep = scenes.FINALE                                         # 귀퉁이는 위가 잘리므로 높이 뜨는 연출을 쓰지 않는다
    scenes.FINALE = [f for f in keep if f[0] in ('줄전구 켠 밤', '축제 여는 날')]
    try:
        return corner_(city, kind, C_, seed)
    finally:
        scenes.FINALE = keep


def corner_(city, kind, C_, seed):
    import scenes
    from cities import corners as K
    S = scenes.__dict__
    if 'oldpine' not in S['SIG']:
        extras(S)
    scenes.SEED[0] = seed
    r = S['RR'](9)
    sig = lambda n, x, y, z, s: S['SIG'][ALIAS.get(n, n)](x, y, z, s) if ALIAS.get(n, n) in S['SIG'] and ALIAS.get(n, n) != 'none' else None
    P, zz = S['person'], (lambda z, x, y: z(x, y))
    own = C_.get(f'c{kind}')
    if own:                                                      # 손으로 빚은 귀퉁이: c17=chungbuk.f_cheongju
        import importlib
        m, f = own.split('.')
        return getattr(importlib.import_module('cities.'+m), f)()
    if kind == 0:                                                # 시청 앞 출발
        z = K.startyard()
        w, g, rf = r.choice(['#f3e6d0', '#fbefd9', '#f7f0e4', '#ffe9d2', '#eaf0f2', '#f4e2d6']), r.choice(['#8fc4e0', '#8fd0e4', '#9fc8d8', '#a8d4cc']), r.choice([None, None, '#4d6f92', '#4a7a6a', '#b8604a'])
        shape = r.randrange(5)
        A = [((-2.2, 2.6, 1.6, 1.0, 2.0, 2, 4), (2.2, 2.6, 1.6, 1.0, 2.0, 2, 4), (0, 2.5, 1.5, 1.1, 2.9, 3, 4)), ((-1.75, 1.9, 1.15, 1.1, 5.2, 5, 3), (1.75, 1.9, 1.15, 1.1, 5.2, 5, 3), (0, 2.3, 1.0, .8, 2.4, 2, 3)),
             ((-2.1, 2.6, 1.7, 1.0, 2.0, 2, 4), (1.9, 2.6, 1.5, 1.0, 2.6, 3, 4), (-.1, 2.5, .95, 1.1, 3.5, 4, 2)), ((-1.6, 2.4, 2.2, 1.1, 2.2, 2, 5), (2.0, 2.4, 1.2, 1.1, 4.4, 4, 3)), ((0, 2.3, 3.2, 1.1, 2.5, 3, 7), (0, 2.6, 1.0, .9, 3.9, 4, 2))][shape]
        K.cityhall(A, z, wall=w, glass=g, roof=rf if shape in (0, 2) else None)
        K.porch(A[-1][0] if shape != 3 else -1.6, 1.1 if shape not in (1,) else .5, .15, 1.15)
        S['tree'](-3.9, .7, z(-3.9, .7), 2.7, S['GREEN'], 2); S['tree'](3.9, .5, z(3.9, .5), 2.6, S['GREEN'], 4)
        if C_.get('mark'):
            sig(C_['mark'], 2.9, -1.0, z(2.9, -1.0), .8)
        P(1.6, -2.5, z(1.6, -2.5), 1.35, 1); P(-1.2, -3.4, z(-1.2, -3.4), 1.35, 3)
    elif kind == 9:                                              # 섬
        sea, _, what = C_.get('isle', 'sea:pine').partition(':')
        tone = dict(sea='sea', lake='pond', river='river')[sea]
        z = K.isle(seed % 9+2, sea=tone, c=('#bda99c', '#a69490', '#cfbcab') if sea == 'sea' else ('#a9ad92', '#8f9a80', '#bcbf9c'))
        if what == 'light':
            S['lighthouse'](-.5, 1.4, z(-.5, 1.4)-.05, 3.9, .60, r.choice(['#d9443a', '#fffaf2']), '#fff3e0' if r.random() < .6 else '#d9443a', r.random() < .4)
            K.cottage_(1.2, 1.0, seed % 3) if hasattr(K, 'cottage_') else S['oldpine'](1.3, .9, z(1.3, .9)-.03, 2.2, 3, -1)
        elif what in ('pavilion', 'pav'):
            S['pavilion'](-.2, 1.3, z(-.2, 1.3)-.05, 1.55, 6); S['oldpine'](1.5, 1.4, z(1.5, 1.4)-.03, 2.7, 3, -1)
        elif what in ('duck', 'swan', 'otter', 'bird', 'heron', 'dragon', 'turtle'):
            S['tree'](-1.2, 1.7, z(-1.2, 1.7)-.05, 3.0, S['GREEN'], 3); S['tree'](.2, 2.0, z(.2, 2.0)-.05, 2.6, S['LIME'], 5)
            sig(dict(bird='crane', heron='crane').get(what, what), 1.2, .9, z(1.2, .9), .85)
        else:
            S['oldpine'](-1.0, 1.4, z(-1.0, 1.4)-.03, 3.6, 3, 1); S['oldpine'](.9, 1.9, z(.9, 1.9)-.03, 2.9, 5, -1); S['tent'](1.3, .5, z(1.3, .5), .8) if 'tent' in S else None
        P(.4, -.1, z(.4, -.1), 1.35, r.randrange(4))
        if sea == 'sea':
            S['boat'](-2.9, -2.4, .02, 1.05, .2); S['gull'](2.9, -2.2, .2, 1.3)
        elif sea == 'lake':
            sig('duck', -2.8, -2.4, .03, .55); sig('duck', -2.0, -2.8, .03, .36); S['pads']([(2.7, -2.5, .36), (3.3, -2.0, .28)], 3)
        else:
            S['canoe'](-2.7, -2.5, .02, 1.05, .2, 0)
    elif kind == 17:                                             # 축제
        z = S['ground'](tone='spring', way=lambda x, y: S['np'].abs(y+.55)-1.0, pave=None)
        n = C_.get('fest', 'drum')
        if n == 'fire':
            S['firework'](-1.8, 2.4, 2.9, 1.1); S['firework'](1.7, 2.6, 3.2, 1.15, (S['BLU'], '#ff9dbd', S['WHT'])); S['firework'](.0, 2.0, 1.9, .7, (S['YEL'], S['GRN'], S['RED']))
        elif n in ('music', 'note', 'song', 'film', 'camera', 'light'):
            S['blob']([(S['B']((0, 0, .3), (2.5, 1.1, .30), .14), '#c98a55'), (S['B']((0, .95, 1.9), (2.4, .16, 1.35), .14), '#5b4a9c', .02), (S['B']((0, .78, 1.9), (2.0, .08, 1.05), .08), '#8f7fe0', .01)], 0, 2.4, z(0, 2.4), 1.0)
            sig('film' if n in ('film', 'camera') else 'note', 0, 2.2, z(0, 2.2)+.6, 1.25)
            P(-1.4, 1.9, z(-1.4, 1.9)+.62, 1.25, 1); P(1.5, 1.9, z(1.5, 1.9)+.62, 1.25, 3)
        elif n in ('blossom', 'azalea', 'scholar', 'reed', 'loco'):  # 키가 커서 위가 잘리는 것은 앞으로 당기고 옆으로 편다
            from cities import more as M
            if n == 'blossom':
                sig('blossom', -1.35, 1.0, z(-1.35, 1.0), 1.30); sig('blossom', 1.45, 1.3, z(1.45, 1.3), 1.45)
            elif n == 'azalea':
                M.azalea([(u, v, z(u, v), q) for u, v, q in ((-2.5, 2.9, 1.15), (-1.3, 3.1, 1.25), (0, 3.0, 1.3), (1.3, 3.1, 1.25), (2.5, 2.9, 1.15), (-1.95, 1.9, 1.25), (-.65, 2.0, 1.4), (.65, 2.0, 1.4), (1.95, 1.9, 1.25), (-1.2, .95, 1.3), (0, .85, 1.45), (1.2, .95, 1.3))], 4)
            elif n == 'scholar':
                sig('scholar', .25, 1.0, z(.25, 1.0), 1.42); sig('book' if C_.get('mark') == 'book' else 'brush', -1.75, .55, z(-1.75, .55), .95)
            elif n == 'reed':
                M.silvergrass([(u, v, z(u, v), q) for u, v, q in ((-2.6, 3.0, 1.35), (-1.3, 3.2, 1.45), (.1, 3.1, 1.5), (1.4, 3.2, 1.45), (2.7, 3.0, 1.35), (-2.0, 2.0, 1.5), (-.6, 2.1, 1.6), (.8, 2.0, 1.6), (2.1, 2.0, 1.5), (-1.3, 1.0, 1.55), (.1, .9, 1.7), (1.5, 1.0, 1.55))], 3)
            else:
                sig('loco', .1, .9, z(.1, .9), 1.62)
        else:
            sig({'rope': 'none', 'hangul': 'book', 'flower': 'none', 'garlic': 'garlic'}.get(n, n), 0, 1.9, z(0, 1.9), 2.1)
            if n == 'rope':
                S['blob']([(S['R']([(-3.4, 0, .5), (-1.6, .25, 1.0), (0, 0, 1.6), (1.6, .25, 1.0), (3.4, 0, .5)], .42), '#e0b060'), (S['H']((0, -.1, 1.9), .85, .26, (S['pi']/2, 0, 0)), '#d49a45', .05)], 0, 1.9, z(0, 1.9), 1.0)
            if n == 'flower':
                S['bush']([(-2.4+.8*i, 1.6+.35*(i % 2), .1, 1.0, 1) for i in range(7)], 4)
        K.bunting(-4.2, 4.2, -1.9, z(0, -1.9), 2.5, .4)
        for i, (x, y) in enumerate(((-3.0, -.2), (-1.9, -.9), (2.0, -.8), (3.1, -.2), (-2.4, -3.2), (.4, -3.6), (2.6, -3.2))):
            P(x, y, z(x, y), 1.35, i)
        sig('drum', -3.2, 1.7, z(-3.2, 1.7), .85); S['cart'](3.2, 1.3, z(3.2, 1.3), 1.2)
        S['tree'](-3.9, 3.6, z(-3.9, 3.6), 2.6, S['GREEN'], 2); S['tree'](3.9, 3.7, z(3.9, 3.7), 2.5, S['GREEN'], 4)
    else:                                                        # 여행
        go = C_.get('go', 'ktx')
        if go in ('air', 'port', 'bus'):
            if go == 'port':
                S['harbor'](boats=1, shops=2, big='ship')
            elif go == 'air':
                S['port'](air=True)
            else:
                z = S['ground'](pave=S['ALL'])
                K.cityhall(((0, 2.5, 3.3, 1.1, 2.1, 2, 6),), lambda x, y: .15, wall='#f3e6d0', flag=False); K.porch(0, 1.0, .15, 1.5)
                sig('bus', -1.6, -.6, .15, 1.25); sig('bus', 1.9, -1.4, .15, 1.15)
                P(-.6, -3.0, .15, 1.35, 0); P(.5, -3.4, .15, 1.35, 2); K.luggage(1.9, -3.4, .15, 1.2)
        else:
            tone = r.choice([('#4f9fb0', '#fff3dc'), ('#5f7f8c', '#fff3dc'), ('#e8743a', '#fff3dc'), ('#4f9a78', '#fff3dc'), ('#7a6ab8', '#fff3dc')])
            if go == 'old':
                S['station_']('old', band=r.choice(['#3f6fc4', '#c8453c', '#4f9a78']))
            else:
                K._station(tone, r.choice(['#3f6fc4', '#c8453c', '#4f9a78', '#7a5cc8', '#e8a23c']) if go != 'subway' else r.choice(['#e8a23c', '#3f8fd0', '#4f9a78', '#c8453c']))


def jobs(T, only):
    for c in ([k for k in only if k in T] if only else T):
        for i in SPOT:
            if i in T[c]['spots']:
                yield c, i
        for n in (0, 9, 17, 26, 'pit'):
            yield c, f'c{n}'


def main(out, only):
    import oven
    from oven import FINE, lifted
    from cities import corners as K
    FINE[0] = float(os.environ.get('FINE', 2.0))
    dead = set()
    lock = os.path.join(out, '.claim'); os.makedirs(lock, exist_ok=True)
    quiet = lambda *a, **k: None
    while True:
        T, did = table(), False
        for c, i in jobs(T, only):
            sig_ = zlib.crc32(repr((T[c]['spots'][i][0] if isinstance(i, int) else T[c]['corner'], 1)).encode())
            tag = f'{c}-{i}-{sig_:08x}'
            if tag in dead or os.path.exists(os.path.join(lock, tag)):
                continue
            try:
                os.close(os.open(os.path.join(lock, tag), os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            t, seed = time.time(), zlib.crc32(f'{c}{i}'.encode()) % 9973
            try:
                if isinstance(i, int):
                    e, got = T[c]['spots'][i][0], {}
                    oven.quick(os.path.join(out, c), f'{c}{i}', lambda: got.update(n=scene(e, seed)), 'spot', log=quiet)
                    json.dump(got.get('n'), open(os.path.join(out, c, f'{c}{i}.json'), 'w'), ensure_ascii=False)
                else:
                    n = i[1:]
                    if n == 'pit':
                        oven.quick(os.path.join(out, 'corners'), f'{c}_pit', lambda: K.pit(lambda: corner(c, 9, T[c]['corner'], seed_(c, 9))), 'land', (2,), lifted(2), hole=True, log=quiet)
                    else:
                        oven.quick(os.path.join(out, 'corners'), f'{c}_{n}', lambda: corner(c, int(n), T[c]['corner'], seed_(c, int(n))), 'land', (2,), lifted(2), log=quiet)
                print(f'{c} {i} {time.time()-t:.1f}', flush=True)
            except Exception as ex:
                dead.add(tag); os.remove(os.path.join(lock, tag))
                print('FAIL', c, i, repr(ex)[:200], flush=True)
                traceback.print_exc()
            did = True
            break                                                # 자료표를 다시 읽고 앞의 빈칸부터 잇는다
        if not did:
            if os.path.exists(os.path.join(out, '.stop')) or '--once' in sys.argv:
                return
            time.sleep(2)


def seed_(c, n):
    return zlib.crc32(f'{c}{n}'.encode()) % 9973


if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    main(a[0], a[1:])
    os._exit(0)
