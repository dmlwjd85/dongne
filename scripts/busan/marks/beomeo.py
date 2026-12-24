"""22 범어사 조계문: 배흘림 돌기둥 넷이 한 줄로 서서 무거운 다포와 맞배지붕을 받친다. 편액 셋, 양옆의 둥근 풍판."""
from fine import *


def pillar(x, y, z, h, r, seed):
    """거칠게 다듬은 통돌 기둥. 넷이 조금씩 다르다."""
    rr = random.Random(seed)
    off = Vector((seed*2.3, seed, 0))

    def f(u, v):
        a = 2*pi*u
        R = r*(1+.10*math.sin(pi*min(1, v*1.15))-.10*v**3-.05*(1-v)**4)
        n = Vector((math.cos(a)*1.4, math.sin(a)*1.4, v*2.6))+off
        R *= 1+.05*noise.noise(n)+.035*noise.noise(n*3.7)+.02*noise.noise(n*9)
        return (x+R*math.cos(a), y+R*math.sin(a), z+h*v)
    m = mat('#b7a183', .95, vary=.34, scale=2.4, bump=1, bscale=13, edge=.3, dirt=.7)
    surface(f, 40, 26, m)
    cyl(x, y, z+h-.03, r*.95, .05, m, n=24)
    prism([(x+(r*1.35+rr.uniform(-.08, .12))*math.cos(a*pi/5), y+(r*1.2+rr.uniform(-.08, .1))*math.sin(a*pi/5)) for a in range(10)], z-.06, .13, mat('#a89a82', **STONE), .04)


def stone_lamp(x, y, z, s=1.0, lit=True):
    m = mat('#c9c0ae', .9, vary=.25, scale=4, bump=.6, bscale=16)
    g = mat('#ffdf9a' if lit else '#6e6655', .4, vary=0, glow=5 if lit else 0)
    with group(at(x, y, z, 0, s)):
        cyl(0, 0, 0, .34, .1, m, n=8, smooth=False)
        cyl(0, 0, .1, .27, .1, m, r2=.2, n=8, smooth=False)
        for k in range(8):                                   # 연꽃 받침
            a = k*pi/4
            ball(.17*math.cos(a), .17*math.sin(a), .22, .08, m, 1, 1, .7, sub=2)
        cyl(0, 0, .2, .1, .62, m, n=8, smooth=False)
        for k in range(8):
            a = k*pi/4
            ball(.16*math.cos(a), .16*math.sin(a), .84, .085, m, 1, 1, .7, sub=2)
        cyl(0, 0, .84, .24, .07, m, n=8, smooth=False)
        cyl(0, 0, .91, .12, .3, g, n=8)
        with Bits(.006) as b:
            for k in range(4):
                a = pi/4+k*pi/2
                b.box(.15*math.cos(a), .15*math.sin(a), .91, .075, .075, .3, m)
        cyl(0, 0, 1.21, .36, .06, m, n=8, smooth=False)
        cyl(0, 0, 1.27, .35, .15, m, r2=.09, n=8, smooth=False)
        ball(0, 0, 1.47, .075, m, sub=2)
        cyl(0, 0, 1.5, .03, .1, m, r2=.005, n=6)


def stone_pagoda(x, y, z, s=1.0):
    """통일신라 삼층석탑: 두 단 기단, 다섯 단 옥개받침, 살짝 들린 지붕돌."""
    m = mat('#cfc5b1', .9, vary=.24, scale=3, bump=.6, bscale=12, edge=.4)
    with group(at(x, y, z, 0, s)):
        with Bits(.012) as b:
            b.box(0, 0, 0, 1.75, 1.75, .14, m)
            for w, z0, h in ((1.35, .14, .34), (1.02, .60, .5)):
                b.box(0, 0, z0, w, w, h, m)
                for i in (-1, 0, 1):                          # 귀기둥과 가운데 기둥
                    for q in (-1, 1):
                        b.box(i*(w/2-.05), q*w/2, z0, .1, .05, h, m)
                        b.box(q*w/2, i*(w/2-.05), z0, .05, .1, h, m)
                b.box(0, 0, z0+h, w+.2, w+.2, .09, m)
            zz = 1.19
            for i in range(3):
                w, h = .78-.16*i, (.5, .2, .17)[i]
                b.box(0, 0, zz, w, w, h, m)
                for q in (-1, 1):
                    for k in (-1, 1):
                        b.box(q*(w/2-.03), k*(w/2-.03), zz, .09, .09, h, m)
                zz += h
                for k in range(4):
                    b.box(0, 0, zz+k*.035, w+.1+.09*k, w+.1+.09*k, .036, m)
                zz += .14
                b.box(0, 0, zz, w+.52, w+.52, .06, m)
                b.box(0, 0, zz+.06, w+.5, w+.5, .15, m, taper=.5)
                for q in (-1, 1):
                    for k in (-1, 1):
                        b.box(q*(w+.44)/2, k*(w+.44)/2, zz+.045, .09, .09, .06, m)
                zz += .22
        for k, r in enumerate((.12, .09, .07, .05)):
            ball(0, 0, zz+.04+k*.1, r, m, 1, 1, .7, sub=2)
        cyl(0, 0, zz+.4, .02, .2, m, n=6)


def wisteria(x, y, z, seed=1):
    """등나무 시렁: 보랏빛 꽃송이가 늘어진다."""
    w = planks('#9a6b43', '#5c3d25', .3, 'z')
    with Bits(.01) as b:
        for a in (-.72, .72):
            for c in (-.45, .45):
                b.box(x+a, y+c, z, .11, .11, 1.35, w)
        for c in (-.45, .45):
            b.box(x, y+c, z+1.35, 1.8, .09, .1, w)
        for i in range(7):
            b.box(x-.78+i*.26, y, z+1.45, .06, 1.25, .07, w)
    tube([(x-.72, y-.45, z), (x-.6, y-.3, z+.5), (x-.8, y-.5, z+1.0), (x-.3, y-.2, z+1.5)], .045, mat('#7a5a3e', .95, vary=.3, bump=.8))
    leaves([(x-.4, y, z+1.6, .55, .55, .16), (x+.4, y+.05, z+1.6, .55, .5, .17)], 'light', .1, 170, seed, core=False)
    rr = random.Random(seed)
    vs, fs = [], []
    for _ in range(26):
        px, py, L = x+rr.uniform(-.85, .85), y+rr.uniform(-.62, .5), rr.uniform(.35, .62)
        for k in range(22):
            t = k/22
            r = .085*(1-t*.85)
            a = rr.uniform(0, 6.28)
            q = (px+r*math.cos(a), py+r*math.sin(a), z+1.46-t*L)
            n = len(vs)
            s = .045*(1-t*.4)
            vs.extend(((q[0]-s, q[1]-.01, q[2]), (q[0], q[1]-.03, q[2]-s), (q[0]+s, q[1]-.01, q[2]), (q[0], q[1]-.03, q[2]+s)))
            fs.append((n, n+1, n+2, n+3))
    mesh(vs, fs, isles(('#8d62c9', '#b18be0', '#d4bdf2', '#9f77d6'), .6, .2))


def mossy(x, y, r, seed):
    """이끼 낀 계곡 바위."""
    crag(x, y, -.05, r, seed, ('#a39b8b', '#c3baa6', '#7c7566'), .72)
    rr = random.Random(seed)
    P = []
    for _ in range(int(90*r)):
        a, d = rr.uniform(0, 2*pi), r*.62*math.sqrt(rr.random())
        P.append((x+d*math.cos(a), y+d*math.sin(a)*.85, r*.72*math.sqrt(max(0, 1-(d/r)**2))-.09))
    tufts(P, .075, ('#6f9a3a', '#8fb54a', '#a9c95c'), seed, 5, .05)
    for k in range(5):
        a = k*1.26+rr.random()
        tufts([(x+r*1.02*math.cos(a), y+r*.9*math.sin(a), 0)], .2, seed=seed+k, n=8)


def fern(x, y, r, seed):
    """고사리: 활처럼 휜 잎이 사방으로."""
    rr = random.Random(seed)
    vs, fs = [], []
    for k in range(9):
        a = k*.7+rr.uniform(-.2, .2)
        L = r*rr.uniform(.8, 1.15)
        for i in range(9):
            u = (i+.6)/9
            c = Vector((x+L*u*math.cos(a), y+L*u*math.sin(a), .04+r*.95*(u-u*u*.72)))
            w = .30*r*(1-u*.85)
            for q in (-1, 1):
                n = len(vs)
                e = c+Vector((-math.sin(a)*q*w+math.cos(a)*w*.35, math.cos(a)*q*w+math.sin(a)*w*.35, -.02))
                vs.extend((c-Vector((math.cos(a), math.sin(a), 0))*.02, e, c+Vector((math.cos(a), math.sin(a), 0))*.045))
                fs.append((n, n+1, n+2))
    mesh(vs, fs, isles(('#4f8a34', '#6aa540', '#8abf50'), .6, .25))


def rail_fence(pts):
    """밧줄 난간: 짧은 돌기둥에 굵은 줄."""
    m, r = mat('#cbbfa8', **STONE), mat('#c9a56a', .9, vary=.2)
    for x, y in pts:
        cyl(x, y, 0, .075, .42, m, r2=.06, n=10)
        ball(x, y, .43, .07, m, 1, 1, .6, sub=2)
    for (a, b), (c, d) in zip(pts, pts[1:]):
        tube([(a, b, .36), ((a+c)/2, (b+d)/2, .27), (c, d, .36)], .02, r)


def notice(x, y):
    """나무 안내판: 작은 기와지붕을 얹었다."""
    w = planks('#9a6b43', '#5c3d25', .2, 'z')
    with Bits(.01) as b:
        for s in (-1, 1):
            b.box(x+s*.42, y, 0, .09, .09, 1.15, w)
        b.box(x, y, .42, .8, .06, .6, mat('#f3ead2', .8, vary=.06))
        for k in range(4):
            b.box(x-.16, y-.035, .52+k*.12, .36-.07*(k % 2), .01, .035, mat('#5a5046', .8, vary=0))
        b.box(x+.24, y-.035, .54, .24, .01, .34, mat('#7fae6b', .8, vary=.2))
        for s in (-1, 1):
            b.box(x, y+s*.1, 1.12, 1.12, .28, .06, mat(TILE, .7, vary=.2, edge=.4), rx=-s*.5)
        b.box(x, y, 1.19, 1.16, .08, .07, mat(TILE, .7, vary=.2, edge=.4))


def oval(cx, cy, a, b, n=22, k=.62):
    f = lambda v: math.copysign(abs(v)**k, v)
    return [(cx+a*f(math.cos(2*pi*i/n)), cy+b*f(math.sin(2*pi*i/n))) for i in range(n)]


BEDS = (oval(-3.2, -3.1, 1.28, 1.42), oval(3.25, -3.15, 1.22, 1.38))
inbed = lambda x, y: any(((x-cx)/a)**4+((y-cy)/b)**4 < .8 for cx, cy, a, b in ((-3.2, -3.1, 1.28, 1.42), (3.25, -3.15, 1.22, 1.38)))


def build(t):
    soil = mat('#8fae55', **GRASS)
    floor(soil)
    # 금정산 자락
    hills = [(-3.6, 3.7, 1.25, .95, .8), (-1.6, 4.0, 1.4, .8, 1.0), (.9, 4.05, 1.5, .8, .85), (3.3, 3.75, 1.3, .95, .95)]
    for i, (x, y, rx, ry, rz) in enumerate(hills):
        ball(max(-3.55, min(3.55, x)), y-.25, -.1, 1, mat('#6f9446', **GRASS), rx, ry*.95, rz, sub=4, rough=.08, seed=i)
    inpath = lambda x, y: abs(x) < 1.55 and y < 1.0
    pad = lambda x, y: abs(x) < 4.05 and -.55 < y < 2.2
    lawn(lambda x, y: inbed(x, y) or (y > -.55 and not pad(x, y)), lambda x, y: .16 if y < -.6 else max(0, .55*math.sin(max(0, min(1, (y-2.6)/1.4))*pi/2)), 3400 if t else 3000, .15, 3, flowers=('#ffffff', '#ffd95a', '#f3a6c0') if t else None)
    # 기단과 길
    st = brick('#cbbfa8', '#b3a58d', '#81735f', .62, .19, .02)
    box(0, .8, 0, 8.0, 2.75, .3, st, .04)
    pave(-3.95, 3.95, -.55, 2.15, .3, ('#d6cab3', '#c4b69c', '#e0d6c2', '#cbbda3'), .55, jitter=.25)
    stairs(0, -1.5, 0, 3.3, 3, .1, .32, mat('#d5cab6', .9, vary=.18, scale=4, bump=.4), side=mat('#bfb39d', **STONE))
    pave(-4.42, 4.42, -4.55, -.62, .0, ('#d6cab3', '#c4b69c', '#e0d6c2', '#bfb197', '#cdbfa6'), .56, jitter=.42)
    curb = mat('#b9ad97', **STONE)
    for pts in BEDS:                                         # 앞마당 양쪽의 화단: 막돌을 두르고 흙을 돋웠다
        ob = prism(pts, 0, .16, soil, .05)
        n = len(pts)
        for i in range(n):
            a, b = Vector(pts[i]), Vector(pts[(i+1) % n])
            k = max(1, round((b-a).length/.30))
            for j in range(k):
                q = a.lerp(b, (j+.5)/k)
                ball(q.x, q.y, .09, .17, curb, 1, .85, .75, sub=2, rough=.25, seed=i*9+j)
    z = .33
    y0 = .95
    X = (-2.75, -.95, .95, 2.75)
    for i, x in enumerate(X):
        pillar(x, y0, z, 2.1, .47, i+2)
    zb = z+2.08
    red = mat('#8f2f22', .65, vary=.14, edge=.3)
    for x in X:
        cyl(x, y0, zb, .30, .72, red, n=20)
        cyl(x, y0, zb, .315, .05, dcol('ochre'), n=20)
        cyl(x, y0, zb+.5, .315, .1, dcol('green'), n=20)
    beam_paint(0, y0, zb+.42, 6.5, .30, .26, seed=1)
    with Bits(.01) as b:                                     # 기둥머리의 낙양각: 붉은 테를 두른 초록 덩굴
        for x in X:
            for s in (-1, 1):
                for k in range(5):
                    b.box(x+s*(.34+.02*k), y0-.13, zb+.38-k*.11, .20-.034*k, .07, .115, dcol('green'))
                    b.box(x+s*(.34+.02*k+(.10-.017*k)), y0-.17, zb+.38-k*.11, .03, .03, .115, dcol('red'))
                    b.box(x+s*(.34+.02*k+(.125-.017*k)), y0-.165, zb+.38-k*.11, .02, .025, .115, dcol('white'))
    beam_paint(0, y0, zb+.68, 6.9, .52, .15, ends=False)
    zt = gongpo(0, y0-.2, zb+.83, 6.75, 11, 4, .175, .37, .4)
    beam_paint(0, y0-.75, zt-.03, 7.0, .14, .14, ends=False)
    gable_roof(0, y0, zt+.27, 6.8, 1.2, 1.0, over=.44, lift=.3, sag=.2, side=.66, r=.066)
    # 편액 셋. 옛 방식대로 오른쪽부터 읽는다
    signboard('寺魚梵山井金', -2.02, y0-1.12, zb+1.02, 2.2, .5, size=.37, spacing=.88, tilt=.34)
    signboard('山本大刹禪', 2.02, y0-1.12, zb+1.02, 2.0, .5, size=.37, spacing=.92, tilt=.34)
    signboard('門溪曹', 0, y0-.62, zb+.74, 1.0, .40, ink='#f0c65a', frame='#c8973c', size=.27, tilt=.26)
    for s in (-1, 1):                                        # 풍경
        cyl(s*3.95, y0-1.05, zt+.12, .055, .1, mat('#8a7a4a', .4, metal=.6, vary=.1), r2=.03, n=10)
    if not kit.NOFLOOR:
        for x, y, r, k in ((-3.75, -2.35, .62, 3), (-3.15, -2.2, .42, 4), (3.95, -2.5, .58, 6), (-2.45, -4.0, .40, 8), (2.45, -4.05, .44, 9), (4.2, 1.3, .42, 12), (-4.25, 1.75, .4, 14)):
            if t < 3 or x > -3.9 or y < 0:
                mossy(x, y, r, k)
        for x, y, r, k in ((-2.6, -2.45, .46, 2), (3.2, -2.35, .46, 5), (-3.75, -4.0, .42, 7), (3.95, -4.0, .42, 11), (-4.15, 2.35, .4, 13)):
            fern(x, y, r, k)
    shrub(-4.1, .2, 0, .34, 4, 'light')
    shrub(4.15, .45, 0, .32, 5, 'broad')
    if t >= 1:
        haesong(-3.95, 3.0, .15, 4.3, 3)
        haesong(3.95, 3.1, .15, 4.0, 2)
        haesong(4.0, -2.6, .1, 2.5, 5, pads=6)
        folk(.7, -2.4, .03, 1.0, '#8f949b', '#7d828a', 3, dress=True, pose='walk', hair='#d9a67e', bag='#6d4a33')
        notice(2.5, -1.45)
        for x, y, k in ((-2.75, -3.1, 21), (2.7, -3.0, 22), (-3.9, -3.2, 23), (3.75, -3.4, 24)):
            shrub(x, y, .12, .34, k, 'dark', flowers=('#ff6fa0', '#ff9dc0', '#f2508a'))
        folk(-2.05, .1, .33, .98, '#f2b632', '#4a5f7f', 15, pose='wave', face=-pi/2, bag='#c8503a')
    if t >= 2:
        stone_lamp(-2.05, -2.05, 0, 1.05, t >= 3)
        stone_lamp(1.95, -1.95, 0, 1.05, t >= 3)
        wisteria(-3.2, -3.35, .12, 4)
        wisteria(3.25, -3.4, .12, 9)
        folk(-.5, -3.5, .03, .98, '#e9654f', '#3f5f8f', 8, pose='walk', face=pi/2, bag='#f2b632')
        folk(-.98, -3.4, .03, .7, '#4aa3c8', '#5c4a3a', 9, pose='walk', face=pi/2)
        folk(1.15, -4.1, .03, .95, '#6f8f6a', '#4a4038', 18, pose='walk', face=-pi/2+.4, hat='#d9c79a', bag='#8a4a30')
    if t >= 3:
        folk(-1.2, -4.3, .03, .98, '#9a9ea3', '#878b92', 21, dress=True, pose='work', face=0, hair='#d9a67e')
        beam((-.95, -4.33, .5), (-.55, -4.38, .04), .02, mat('#a9713f', .8, vary=.2))
        cyl(-.62, -4.37, .02, .04, .22, mat('#d9b05c', .9, vary=.2), r2=.02, n=8, rot=(0, -1.0, 0))
        stone_pagoda(-3.65, -.95, 0, .92)
        leafy(-4.0, 1.2, 0, 1.9, 6, 'maple', size=.12)
        pole = mat('#6d4325', .7, vary=.15)
        for s in (-1, 1):
            beam((s*1.72, -1.72, 0), (s*1.72, -1.72, 1.75), .035, pole)
        paper_lamps((-1.72, -1.72, 1.75), (1.72, -1.72, 1.75), 8, .16, r=.13)
        for s in (-1, 1):
            flowerbed(s*2.6, -3.75, .14, .36, ('#ff7f9a', '#ffd34d', '#ffffff'), 3+s)
        folk(.2, -.25, .33, .98, '#f3efe4', '#d9d3c6', 12, dress=True, face=pi/2)
