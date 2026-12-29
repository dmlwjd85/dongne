"""먼저 나온 열여섯 판의 축제 귀퉁이. 잔치 마당 한가운데에 그 축제의 주인공을 크게 세운다.

이름은 도시_17이다. 위가 잘리므로 주인공의 키는 3.4까지로 잡는다.
"""
from place import *
from scenery import silvergrass, reeds
from fauna import pony, turtle, fish
from goods import UPV, TOV
from net import nrm
import clay
import models as M
import wares
NAVY, BRICK_, SAND_, WHITE_ = '#34507a', '#a8382c', '#c8a03c', '#ece6d8'
UP = ((-.72, -.14, 1.55), (.60, -.34, .74))                      # 한 손 번쩍
WIDE = ((-.82, -.10, 1.50), (.82, -.10, 1.50))                   # 두 팔 활짝
GRIP = ((-.26, -.52, .92), (.30, -.52, .98))                     # 줄을 움켜쥔 두 손
FLAT = lambda h: (lambda x, y: h+0*x)


def braid(P, r, seed=3, cols=('#c4a058', '#b08a44', '#d6b66c'), tight=5.2):
    """새끼 세 가닥을 꼬아 만든 굵은 짚줄. P는 지나는 점들."""
    n = M.Net(seed)
    Q = np.array(M.smooth([tuple(p) for p in P], 22), float)
    T = np.gradient(Q, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1), 1e-6)[:, None]
    a = np.cross(T, (0, 0, 1.))
    a /= np.maximum(np.linalg.norm(a, axis=1), 1e-6)[:, None]
    b = np.cross(a, T)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    for k in range(3):
        t = 2*pi*L/(r*tight)+2*pi*k/3
        n.tube(Q+(a*np.cos(t)[:, None]+b*np.sin(t)[:, None])*r*.50, r*.60, cols[k], 'straw', 13)
    for i in range(0, len(Q), 5):                                # 삐져나온 지푸라기
        for _ in range(2):
            d = np.array([n.r.uniform(-1, 1) for _ in range(3)])
            d /= max(1e-6, np.linalg.norm(d))
            p = Q[i]+d*r*.98
            n.rods([tuple(p)], [tuple(p+d*r*.45+T[i]*r*.5)], .010, '#dcc080', 'straw', 5)
    n.bake()


def puller(x, y, z, s, lean, robe, vest, band, rz=0.0):
    """줄을 잡고 몸을 뒤로 젖힌 줄꾼. lean은 기우는 쪽과 만큼."""
    M.pose(lambda: char(0, 0, 0, 1.0, rz, robe, 'band', band, hands=GRIP, pants=WHITE_, vest=vest, belt=band), x, y, z, 0, lean, 0, s)


def fan(x, y, z, r, c=('#d86a8a', '#e88aa4'), rim='#f0d8dc', a0=.15, a1=3.0, m=18, tilt_=0.0):
    """활짝 편 부채춤 부채. 가장자리에 깃털이 보송보송하다."""
    n = M.Net(4)
    A = LIN(a0, a1, m+1)
    q = lambda t, k, d=0.0: (x+k*r*math.cos(t), y+d, z+k*r*math.sin(t))
    for i in range(m):
        u, v = A[i], A[i+1]
        d = .035 if i % 2 else -.035
        G = np.array([[q(u, k, -d*k) for k in LIN(.10, 1, 9)], [q((u+v)/2, k, 0) for k in LIN(.10, 1, 9)], [q(v, k, d*k) for k in LIN(.10, 1, 9)]])
        for f in (True, False):
            n.grid(G, c[i % 2], 'cloth', flip=f)
    for i in range(m*2+1):
        t = a0+(a1-a0)*i/(m*2)
        n.ball(q(t, 1.03), (r*.075, r*.055, r*.075), rim, 'snow', 9)
    n.rods([q((a0+a1)/2, .02, -.03)], [q((a0+a1)/2, .02, .03)], r*.06, '#a87848', 'wood', 12)
    n.bake()


def horn(x, y, z, s=1.0, c='#d8a83c'):
    """입에 문 나팔(인물의 extra로 준다)."""
    return [(K((x, y, z), (x+.03, y-.62, z-.02), .032, .040), c, .006, 'gold'), (S((x+.03, y-.84, z-.13), [(0, .05), (.10, .09), (.18, .18), (.21, .24)]), c, .012, 'gold')]


# ------------------------------------------------------------------ 당진 · 기지시줄다리기
def dangjin_17():
    """기지시줄다리기: 암줄과 수줄을 비녀장으로 잇고 온 마을이 당기는 날."""
    z = festa(pave=False, crowd=(2, 3, 5), seed=3, stalls_=None); h = z(0, .8)+.72
    braid([(-4.35, 1.05, h-.30), (-2.6, .85, h), (-1.2, .80, h+.02), (-.55, 1.30, h+.10), (.10, 1.28, h+.12), (.42, .80, h+.12), (.05, .34, h+.10), (-.60, .32, h+.06), (-1.2, .72, h)], .30, 3)
    braid([(4.35, 1.05, h-.30), (2.6, .85, h), (1.3, .80, h+.02), (.62, .36, h-.06), (-.02, .40, h-.12), (-.30, .84, h-.10), (.02, 1.24, h-.10), (.64, 1.26, h-.04), (1.3, .86, h)], .30, 5, ('#b8944c', '#a47e3c', '#ccaa60'))
    n = M.Net(6); n.rods([(.06, -.35, h+.02)], [(.06, 1.95, h+.16)], .19, '#8a5c38', 'wood', 20); [n.rods([(.06, y, h+.02+.061*(y+.35))], [(.06, y+.07, h+.03+.061*(y+.35))], .205, '#5f3c24', 'wood', 20) for y in (-.22, 1.78)]; n.bake()
    for q in (-1, 1):
        for i, a in enumerate((1.7, 2.7, 3.7)): braid([(q*a, .85, h-.04*i), (q*(a+.35), .15, h-.32), (q*(a+.62), -.55, z(q*a, -.5)+.08)], .095, 7+i)
    for q, v, c in ((-1, '#3f6fa8', '#3f6fa8'), (1, '#c8443a', '#c8443a')):
        for i, a in enumerate((1.45, 2.40, 3.35)): puller(q*a, 1.72, z(q*a, 1.7), 1.62-.06*i, q*.24, WHITE_, v, c)
    char(.06, .80, h+.26, 1.42, 0, WHITE_, 'band', '#c8443a', hands=((-.76, -.14, 1.55), (.80, -.12, 1.52)), pants=WHITE_, vest=SAND_, belt=BRICK_, extra=[(K((.80, -.14, .90), (.92, -.10, 2.5), .026), '#a87848', .004), (B((1.28, -.10, 2.22), (.36, .015, .24), .01), '#d8a83c', .01, 'cloth'), (K((-.76, -.16, .95), (-.90, -.12, 2.5), .026), '#a87848', .004), (B((-1.26, -.12, 2.22), (.36, .015, .24), .01), '#4f8f5a', .01, 'cloth')])


# ------------------------------------------------------------------ 충남·보령 · 보령머드축제
def mudkid(z, x, y, s, rz, c, hat, hands, sit=False, up=0.0, pants='#e0b03c'):
    M.muddy(lambda: char(x, y, z(x, y)+up, s, rz, c, hat, hands=hands, sit=sit, trad=False, pants=pants))


def chungnam_17():
    """보령머드축제: 진흙을 뒤집어쓰고 내려오는 커다란 미끄럼틀."""
    z = festa('sand', pave=False, crowd=(3, 5), seed=1, stalls_=(('#4f8fb0', WHT), (YEL, WHT))); M.mudslide(.35, 1.45, z(.3, 1.4), 1.08, 4)
    M.muddy(lambda: char(.62, 1.42, z(.6, 1.4)+1.62, 1.12, .15, '#e0b03c', 'short', hands=WIDE, sit=True, trad=False, pants='#3f78a8'))
    mudkid(z, -1.85, .05, 1.72, .30, '#c8443a', 'short', WIDE); mudkid(z, 1.85, -.35, 1.60, -.30, '#3f78a8', 'tails', UP); mudkid(z, -.35, -1.10, 1.25, .1, '#5f9a5a', 'bob', ((-.40, -.48, .60), (.40, -.48, .60)), True)
    M.splash(-.95, .05, z(-.9, 0)+.05, .85)


def boryeong_17():
    """보령머드축제: 갯벌에서 진흙 범벅이 되어 춤추는 사람들."""
    z = festa('sand', pave=False, crowd=(3, 5), seed=6, stalls_=((RED, WHT), ('#4f8fb0', WHT)), water=None)
    n = M.Net(5); U, A = np.meshgrid(LIN(0, 1, 26), LIN(0, 2*pi, 73), indexing='ij'); w = fuzz(U*4*np.cos(A)+3, U*4*np.sin(A), 1.2, 5, 5); R_ = 1+.05*np.sin(A*3+1)+.04*np.sin(A*5)
    n.grid(np.stack([2.95*U*R_*np.cos(A), .35+1.75*U*R_*np.sin(A), z(0, .3)+.13+.12*w-.12*U**6], -1), np.clip(lin('#7d6650')*(.70+.55*w)[..., None], 0, 1), 'soil', flip=False); n.bake()
    mudkid(z, 0, .95, 2.05, 0, '#e0803a', 'cap', WIDE, False, .10); mudkid(z, -1.75, .45, 1.55, .30, '#3f78a8', 'tails', UP, False, .10); mudkid(z, 1.75, .35, 1.60, -.25, '#c8443a', 'short', ((-.72, -.14, 1.30), (.72, -.14, 1.55)), False, .10)
    mudkid(z, -.95, -.62, 1.10, .2, '#5f9a5a', 'bob', ((-.40, -.48, .60), (.40, -.48, .60)), True, .10); swimring(1.05, -.85, z(1, -.8)+.10, .62, '#e8a03c', '#ece6d8'); M.splash(-.65, .15, z(-.6, .1)+.12, .80); M.splash(2.55, .05, z(2.5, 0)+.12, .60, 7)
    parasol(-2.9, 2.7, z(-2.9, 2.7), .92, (RED, WHT), False); parasol(2.9, 2.7, z(2.9, 2.7), .92, ('#4f8fb0', WHT), False)


# ------------------------------------------------------------------ 평택 · 평택농악
def pyeongtaek_17():
    """평택농악: 열두 발 상모를 돌리는 상쇠와 어깨 위의 무동."""
    z = festa(seed=5, crowd=(2, 3, 5)); h = podium(z, 0, 1.5, 2.9, 1.25, .26, '#c89a64', BRICK_)
    T = LIN(.35, 2*pi*1.75, 40); M.silk([(1.95*math.cos(t)*(1-.018*i), 1.20+.55*math.sin(t), h+2.30+.62*math.sin(t*1.0+.6)+.010*i) for i, t in enumerate(T)], .085, '#f4f0e6', '#e8e0d0')
    nong(0, 1.25, h, 1.72, 0, BRICK_, 'gong'); nong(-2.05, .95, h, 1.22, .25, NAVY, 'drum'); nong(2.05, .95, h, 1.22, -.25, SAND_, 'drum')
    sig('janggu', -1.05, .30, h, .82); sig('drum', 1.15, .42, h, .72)


# ------------------------------------------------------------------ 서산 · 서산국화축제
def seosan_17():
    """서산국화축제: 국화로 빚은 커다란 곰과 물 주는 농부."""
    z = festa('autumn', pave=True, crowd=(2, 5), seed=2, trees=('#c8782c', '#d8922c', '#b8642c')); h = podium(z, .55, 1.6, 2.1, 1.05, .22, '#8a6a44', '#5f8a4a'); M.flowerbear(.75, 1.55, h, .98, 4)
    char(-1.55, .55, z(-1.5, .5), 1.70, .35, '#5f8a5a', 'straw', hands=((-.60, -.34, .74), (.70, -.42, 1.12)), pants='#c8b890', beard='#d8d4cc'); M.watercan(-.55, .10, z(-.5, .1)+.62, .52, 0, '#8a9aa0', .35)
    for i, c in enumerate((('#d8a428', '#e8bc3c'), ('#e4dcc8', '#f0ead8'), ('#a8385a', '#c05a78'), ('#c86a2c', '#dc8a3c'))): M.globeflower(z, [(-2.75+1.75*i+.42*(k % 3), -.75-.34*(k//3)-.12*(i % 2)) for k in range(6)], c, .92, 4+i)


# ------------------------------------------------------------------ 순천 · 순천만갈대축제
def suncheon_17():
    """순천만갈대축제: 갈대밭에 내려앉은 흑두루미와 탐조 나온 아이."""
    z = festa('autumn', pave=False, crowd=(5,), seed=4, stalls_=None, water=lambda x, y: ((x-.2)/2.7)**2+((y+1.0)/.95)**2-1, trees=('#c8942c', '#d8a83c', '#b87c2c'))
    r = random.Random(6); reeds([(a, b, z(a, b)-.03) for a, b in [(r.uniform(-4.2, 4.2), r.uniform(.7, 3.6)) for _ in range(150)] if ((a-.45)/1.7)**2+((b-.95)/1.15)**2 > 1 and ((a+2.2)/.8)**2+((b-.35)/.9)**2 > 1], 5, 1.02)
    crane_bird(.35, .55, z(.3, .5), 2.75, .25, False, True, True); crane_bird(2.65, .15, z(2.6, .1), 1.85, -.30, False, True, True)
    char(-2.25, .30, z(-2.2, .3), 1.75, .40, '#c8443a', 'cap', NAVY, hands=((-.18, -.46, 1.60), (.18, -.46, 1.60)), pants='#4a5266', trad=False, extra=[(K((q*.10, -.48, 1.62), (q*.10, -.66, 1.62), .075, .09), '#2c2c32', .01) for q in (-1, 1)])
    sig('duck', .9, -1.25, .03, .60); sig('duck', -.4, -1.05, .03, .45)


# ------------------------------------------------------------------ 경주 · 신라문화제
def gyeongju_17():
    """신라문화제: 말을 탄 화랑과 금관을 쓴 선덕여왕."""
    z = festa(seed=0, crowd=(2, 3, 5)); h = podium(z, 0, 1.55, 2.9, 1.2, .26, '#8a3a34', SAND_)
    pony(-.95, 1.45, h, 1.30, .12, '#e4dccc', '#b8a084', rider=dict(robe='#34507a', hat='plume', hands=((-.60, -.34, .74), (.74, -.16, 1.52)), extra=[(K((.76, -.18, .95), (.80, -.16, 2.7), .028), '#a87848', .004), (B((1.18, -.16, 2.42), (.38, .015, .26), .01), '#c8443a', .01, 'cloth')]), saddle='#a8382c')
    char(1.55, 1.25, h, 1.62, -.2, '#a8382c', 'crown', SAND_, hands=((-.24, -.50, 1.02), (.24, -.50, 1.02)), belt=SAND_, collar=SAND_, hair='#1f1a1c')
    sig('crown', .75, .10, z(.7, .1), .95); flags([(-3.2, 2.5, z(-3.2, 2.5)), (3.2, 2.5, z(3.2, 2.5))], (NAVY, SAND_), 2.6)


# ------------------------------------------------------------------ 부산 · 부산국제영화제
def gullfilm(d, W, H):
    """야외 상영관 화면: 해 지는 바다와 갈매기."""
    for y in range(H):
        t = y/H
        c = (232, 150-int(60*t), 96+int(40*t)) if t < .62 else (52, 96-int(30*(t-.62)), 128)
        d.line([(0, y), (W, y)], fill=c)
    d.ellipse([W*.40, H*.34, W*.60, H*.34+W*.20], fill=(250, 220, 150))
    d.rectangle([0, H*.62, W, H], fill=(48, 88, 122))
    for k in range(7):
        w = W*(.09-.008*k); d.line([(W*.5-w, H*(.66+.045*k)), (W*.5+w, H*(.66+.045*k))], fill=(240, 200, 140), width=max(2, H//70))
    for x, y, s in ((.22, .24, .07), (.76, .18, .06), (.66, .40, .045)):
        d.arc([W*(x-s), H*y, W*x, H*y+W*s*.8], 190, 350, fill=(250, 248, 240), width=max(2, H//55)); d.arc([W*x, H*y, W*(x+s), H*y+W*s*.8], 190, 350, fill=(250, 248, 240), width=max(2, H//55))


def busan_17():
    """부산국제영화제: 붉은 융단을 걷는 배우들과 바닷가 야외 화면."""
    z = festa(seed=7, crowd=(2, 5), stalls_=None); M.board(0, 2.95, z(0, 2.9), 5.6, 2.05, gullfilm, '#2c2c34', legs=.45)
    n = M.Net(4); U, V = np.meshgrid(LIN(-.92, .92, 15), LIN(-4.2, 2.3, 50), indexing='ij'); w = fuzz(U*5, V*5, 2, 4, 5); n.grid(np.stack([U, V, 0*U+z(0, 0)+.185+.012*np.sin(V*3)], -1), np.clip(lin('#a82430')*(.72+.45*w)[..., None], 0, 1), 'cloth', flip=False)
    for q in (-1, 1):
        for i in range(5): y = -3.4+1.35*i; n.rods([(q*1.18, y, z(0, 0))], [(q*1.18, y, z(0, 0)+.78)], .035, SAND_, 'gold', 12); n.ball((q*1.18, y, z(0, 0)+.82), .065, SAND_, 'gold', 12); n.rods([(q*1.18, y, z(0, 0))], [(q*1.18, y, z(0, 0)+.05)], .13, SAND_, 'gold', 18)
        for i in range(4): y = -3.4+1.35*i; n.tube(np.array([(q*1.18, y+1.35*t, z(0, 0)+.74-.55*t*(1-t)) for t in LIN(0, 1, 11)]), .035, '#8a1c28', 'cloth', 8)
    n.bake()
    char(-.45, .15, z(0, 0)+.19, 1.95, .1, '#d8b04a', 'long', hands=((-.76, -.14, 1.52), (.42, -.40, .84)), trad=False); char(.50, .30, z(0, 0)+.19, 2.0, -.1, '#26262e', 'short', hands=((-.60, -.34, .74), (.76, -.14, 1.55)), pants='#26262e', vest='#ece6d8', collar='#a82430', trad=False)
    cam = lambda: [(B((0, -.56, 1.54), (.17, .09, .12), .03), '#2c2c32', .01), (K((0, -.64, 1.54), (0, -.84, 1.54), .075, .085), '#3a3a42', .01), (B((0, -.56, 1.70), (.07, .05, .04), .01), '#e8e4da', .006, 'glow')]
    char(-2.45, -.55, z(-2.4, -.5), 1.55, .55, '#4a5a72', 'cap', '#2c2c32', hands=((-.20, -.48, 1.50), (.20, -.48, 1.50)), pants='#5a5248', trad=False, extra=cam()); char(2.45, -.75, z(2.4, -.7), 1.55, -.55, '#6a5a48', 'bob', hands=((-.20, -.48, 1.50), (.20, -.48, 1.50)), pants='#3f4a5a', trad=False, extra=cam())
    sig('film', 2.75, 1.05, z(2.7, 1), .95); M.sparks([(-2.4, -1.35, 2.5), (2.4, -1.5, 2.5)], 4, 26, '#fff6d8')


# ------------------------------------------------------------------ 천안 · 천안흥타령춤축제
def cheonan_17():
    """천안흥타령춤축제: 능수버들 아래서 커다란 부채를 펴는 춤꾼들."""
    z = festa(seed=1, crowd=(2, 3, 5), trees=('#7a9a4a', '#8fae58', '#6a8a40')); h = podium(z, 0, 1.45, 2.95, 1.25, .26, '#c98a55', '#d87a9a'); wood(FLAT(h), 'willow', (-2.35, 2.35, 2.9), (2.35, 2.35, 2.9))
    hanbok(0, 1.30, h, 2.05, 0, '#d8c04a', '#a8285a', 2, '#7a3a8a', False, True); [fan(q*1.18, 1.02, h+2.52, .98, a0=(.05 if q > 0 else 1.25), a1=(1.90 if q > 0 else 3.09)) for q in (-1, 1)]
    for q in (-1, 1): hanbok(q*1.95, .75, h, 1.45, -.2*q, '#e8d8dc', '#4a7a5a' if q < 0 else '#3f6a94', 2, BRICK_, False, True); [fan(q*1.95+u*.70, .52, h+1.72, .56, ('#e0a03c', '#ecc060') if q < 0 else ('#6aa8c8', '#8cc0d8'), '#f4ecd8', a0=(.05 if u > 0 else 1.25), a1=(1.90 if u > 0 else 3.09), m=12) for u in (-1, 1)]


# ------------------------------------------------------------------ 서울 · 서울세계불꽃축제
def seoul_17():
    """서울세계불꽃축제: 한강 둔치에 앉아 올려다보는 불꽃."""
    z = festa(pave=False, crowd=(5,), seed=2, stalls_=None, water=lambda x, y: .95+.12*np.sin(x*.9)-y); M.cruiseboat(-1.35, 2.20, .03, .82, .06)
    firework(-1.75, 3.1, 2.28, 1.0, ('#e8604c', '#f0c85a', '#fff3dc')); firework(1.75, 3.2, 2.60, 1.10, ('#5aa8d8', '#a8d8f0', '#fff3dc')); firework(.10, 3.3, 2.15, .82, ('#e88ab0', '#f4c8d8', '#fff3dc')); firework(3.45, 3.0, 1.75, .55, ('#8fd08a', '#d8f0b8', '#fff3dc')); firework(-3.55, 3.0, 1.70, .55, ('#f0c85a', '#fff0b8', '#fff3dc'))
    M.glimmer(-1.7, 1.2, 2.8, .40, '#f0c090', .06, 30, 4); M.glimmer(1.7, 1.2, 2.8, .40, '#a8d0f0', .06, 30, 6)
    char(-1.15, -.55, z(-1.1, -.5), 1.80, .15, '#c8443a', 'short', hands=UP, pants='#4a5266', trad=False); char(.35, -.35, z(.3, -.3), 1.90, 0, '#5f7a9a', 'long', hands=((-.60, -.34, .74), (.62, -.20, 1.50)), trad=False); char(1.65, -.65, z(1.6, -.6), 1.45, -.2, '#e0b03c', 'tails', hands=WIDE, trad=False)
    picnic(z, -2.95, -1.55, 0); picnic(z, 2.95, -1.75, 2); lamp([(-3.9, .35, z(-3.9, .3)), (3.9, .35, z(3.9, .3))], 1.7)


# ------------------------------------------------------------------ 대전 · 대전 0시 축제
def daejeon_17():
    """대전 0시 축제: 자정을 알리는 시계탑과 밤 기차, 춤추는 사람들."""
    z = festa(seed=4, crowd=(2, 5), stalls_=None); [flowers([(q*3.7+.2*k, .9-.2*k, z(q*3.7, .9)) for k in range(3)], (RED, YEL, WHT), 5+q, .16) for q in (-1, 1)]
    wares.s_clock(1.95, 2.05, z(1.9, 2.0), 1.72, 0, (0, 0)); sig('loco', -1.10, 1.45, z(-1.1, 1.4), 1.72)
    char(-.75, -.85, z(-.7, -.8), 1.85, .25, '#a8283c', 'perm', hands=((-.76, -.14, 1.52), (.72, -.24, 1.10)), trad=False); char(.75, -.75, z(.7, -.7), 1.95, -.25, '#34507a', 'cap', '#5a4a3a', hands=((-.72, -.24, 1.06), (.76, -.14, 1.55)), pants='#c8b890', vest='#6a5a48', trad=False)
    M.confetti((-3.2, 3.2), (-2.0, 1.2), (1.4, 3.6), 46, (BRICK_, SAND_, NAVY, '#d87a9a')); moon(-2.55, 3.4, 2.95, .55); stars((-1.2, 3.4, 3.2), (.2, 3.5, 2.9), s=1.0)


# ------------------------------------------------------------------ 삼척 · 정월대보름제
def samcheok_17():
    """정월대보름제: 큰 달 아래 게 다리처럼 갈라진 기줄을 당긴다."""
    z = festa(pave=False, crowd=(5,), seed=5, stalls_=None); moon(0, 3.75, 2.00, 1.25); h = z(0, .5)+.55
    n = M.Net(7); r = n.r                                        # 소나무 가지를 세워 엮은 달집
    for i in range(46): a = 2*pi*i/46+r.uniform(-.06, .06); q = 1.0+r.uniform(-.06, .10); n.tube(np.array([(q*math.cos(a), 2.55+q*.8*math.sin(a), z(0, 2.5)), (q*.45*math.cos(a), 2.55+q*.36*math.sin(a), z(0, 2.5)+1.15), (r.uniform(-.12, .12), 2.55, z(0, 2.5)+2.0+r.uniform(-.1, .2))]), [.040, .030, .018], '#6a4a30', 'wood', 7)
    n.leaves([(1.05*(1-t)*math.cos(a), 2.55+.84*(1-t)*math.sin(a), z(0, 2.5)+.15+1.75*t) for t, a in ((r.random()**.8*.92, r.uniform(0, 2*pi)) for _ in range(420))], [(math.cos(a), math.sin(a), .5) for a in (r.uniform(0, 2*pi) for _ in range(420))], .15, '#4d6f3c', 'leaf'); n.bake()
    M.flames([(0, 2.35, z(0, 2.5)+1.0, .85), (-.45, 2.15, z(0, 2.5)+.55, .55), (.48, 2.15, z(0, 2.5)+.55, .55)], 5)
    braid([(-4.35, .55, h-.18), (-2.2, .42, h), (0, .48, h+.04), (2.2, .42, h), (4.35, .55, h-.18)], .27, 4)
    for q in (-1, 1):
        for i, a in enumerate((.75, 1.55, 2.35, 3.15)): braid([(q*a, .40, h), (q*(a+.38), -.25, h-.20), (q*(a+.62), -.95, z(q*a, -.9)+.10)], .085, 8+i)
    for q, c in ((-1, '#c8443a'), (1, '#3f6fa8')):
        for i, a in enumerate((1.15, 2.15, 3.15)): puller(q*a, 1.18, z(q*a, 1.2), 1.52-.05*i, q*.22, WHITE_, c, c)
    for a, y, rz, c in ((-1.05, -1.55, .2, '#e0b03c'), (1.15, -1.60, -.2, '#5f9a5a')):
        char(a, y, z(a, y), 1.45, rz, c, 'braid', hands=UP, pants=WHITE_); g = M.Net(3); k = z(a, y)+1.45*1.55; g.tube(np.array([(a-1.05+.52*math.cos(t), y-.12, k+.35+.52*math.sin(t)) for t in LIN(0, 2*pi, 41)]), list(LIN(.020, .055, 41)), '#f8b84a', 'glow', 8); g.ball((a-1.05+.52, y-.12, k+.35), .085, '#ffe08a', 'glow', 12); g.bake()


# ------------------------------------------------------------------ 공주 · 백제문화제
def gongju_17():
    """백제문화제: 등불 뜬 금강을 건너는 황포돛배와 백제 임금님."""
    z = festa(pave=False, crowd=(2, 5), seed=3, stalls_=None, water=lambda x, y: -(y+.85+.12*np.sin(x*1.1))); ship(1.45, 2.35, .02, 1.30, .06, '#d0a04a', '#8a5a38'); ship(-2.55, 2.75, .02, .82, -.05, '#c8984a', '#7d5232')
    char(-.95, -.95, z(-.9, -1.2), 1.95, .12, '#6a2f6a', 'crown', SAND_, hands=((-.60, -.34, .74), (.72, -.16, 1.48)), belt=SAND_, collar=SAND_, beard='#2c2426'); hanbok(.55, -1.0, z(.5, -1.2), 1.82, -.12, '#e8c878', '#a8283c', 1, SAND_, False, False)
    n = M.Net(5)
    for x, y, c in ((-3.0, .55, '#e8849a'), (-2.4, -.25, '#f0c85a'), (-.2, .55, '#ece6d8'), (-1.6, .95, '#e8849a'), (2.0, -.20, '#f0c85a'), (3.1, .55, '#ece6d8'), (3.3, 2.2, '#e8849a'), (-3.4, 2.3, '#f0c85a')):
        for ring, m, l, up in ((.10, 8, .24, .25), (.06, 7, .20, .75)): [M.leafblade(n, (x+ring*math.cos(a), y+ring*math.sin(a), .06), (math.cos(a), math.sin(a), up), l, .115, c, 'cloth') for a in LIN(0, 2*pi, m, endpoint=False)]
        n.ball((x, y, .17), (.055, .055, .085), '#ffe8a0', 'glow', 10)
    n.bake()


# ------------------------------------------------------------------ 아산 · 성웅 이순신축제
def asan_17():
    """성웅 이순신축제: 거북선을 앞세우고 돌아온 이순신 장군."""
    z = festa(seed=0, crowd=(2, 3, 5), stalls_=None); h = podium(z, 0, 1.6, 2.95, 1.2, .24, '#8a5a38', NAVY); turtleship(1.05, 1.85, h, .98, pi-.12)
    pony(-1.15, .95, h, 1.30, .10, '#8a5a38', '#2c2426', rider=dict(robe='#2a3f6a', hat='helmet', hatc='#3a3f4a', hands=((-.60, -.34, .74), (.74, -.16, 1.52)), beard='#3a3432', vest='#a8382c', extra=[(K((.76, -.18, .95), (.80, -.16, 2.65), .028), '#a87848', .004), (B((1.20, -.16, 2.36), (.40, .015, .28), .01), '#d8a83c', .01, 'cloth')]), armor='#4a4f5c', saddle='#a8382c')
    flags([(-3.2, 2.6, z(-3.2, 2.6)), (3.25, 2.6, z(3.2, 2.6))], (BRICK_, NAVY), 2.7); char(1.35, -.15, z(1.3, -.1), 1.35, -.2, '#3f6fa8', 'band', BRICK_, hands=UP, pants=WHITE_, vest='#26324a', trad=True); char(2.35, -.35, z(2.3, -.3), 1.25, -.3, '#e0b03c', 'braid', hands=WIDE, pants=WHITE_)


# ------------------------------------------------------------------ 논산 · 논산딸기축제
def nonsan_17():
    """논산딸기축제: 어른보다 큰 딸기를 안은 아이와 딸기 농부."""
    z = festa(seed=6, crowd=(2, 3, 5), stalls_=((RED, WHT), ('#5f9a5a', WHT))); h = podium(z, 0, 1.55, 2.75, 1.15, .24, '#c98a55', '#5f8a4a'); M.bigstrawberry(.10, 1.75, h, 1.42, 4); M.bigstrawberry(1.75, 1.10, h, .66, 6); M.bigstrawberry(-1.85, 1.55, h, .58, 8)
    char(-1.05, .75, h, 1.50, .35, '#e88aa4', 'tails', hands=((-.60, -.24, 1.20), (.66, -.10, 1.34)), pants='#4a6f94', trad=False)
    char(1.45, -.35, z(1.4, -.3), 1.62, -.25, '#5f8a5a', 'straw', hands=((-.34, -.50, .92), (.34, -.50, .92)), pants='#c8b890', beard='#d8d4cc', extra=[(S((0, -.62, .74), [(0, .24), (.06, .30), (.22, .36)]), '#b08850', .02, 'straw'), *[(E((.20*math.cos(a), -.62+.16*math.sin(a), 1.00+.05*(k % 2)), (.095, .095, .12)), '#c8283a', .01, 'glaze') for k, a in enumerate(LIN(0, 2*pi, 7, endpoint=False))], (E((0, -.62, 1.10), (.10, .10, .12)), '#d8343f', .01, 'glaze')])


# ------------------------------------------------------------------ 계룡 · 계룡군문화축제
def gyeryong_17():
    """계룡군문화축제: 지휘봉을 치켜든 군악대장과 나팔수."""
    z = festa(seed=2, crowd=(2, 3, 5), stalls_=None); h = podium(z, 0, 1.55, 2.95, 1.2, .24, '#5a6248', SAND_); C1, C2 = '#8a2430', '#2a3350'
    char(0, .95, h, 1.95, 0, C1, 'cap', '#ece8e0', hands=((-.60, -.34, .74), (.76, -.14, 1.55)), pants=C2, belt='#ece8e0', collar=SAND_, trad=False, extra=[(K((.76, -.16, .95), (.80, -.14, 2.30), .030), '#d8c078', .004, 'gold'), (E((.80, -.14, 2.38), (.085, .085, .10)), SAND_, .006, 'gold')])
    for q in (-1, 1): char(q*1.10, 1.75, h, 1.55, -.05*q, C1, 'cap', '#ece8e0', hands=((-.18, -.56, 1.34), (.18, -.56, 1.34)), pants=C2, belt='#ece8e0', collar=SAND_, trad=False, extra=horn(0, -.36, 1.38))
    n = M.Net(4)
    for q in (-1, 1): x, y = q*2.15, 1.05; char(x, y+.30, h, 1.50, -.15*q, C1, 'cap', '#ece8e0', hands=((-.66, -.40, .98), (.66, -.40, .98)), pants=C2, belt='#ece8e0', collar=SAND_, trad=False); n.rods([(x, y-.55, h+.92)], [(x, y-.18, h+.92)], .46, '#ece6d8', 'plaster', 40); [n.rods([(x, u, h+.92)], [(x, u+.05, h+.92)], .49, C1, 'glaze', 40) for u in (y-.57, y-.21)]; n.rods([(x, y-.60, h+.92)], [(x, y-.575, h+.92)], .43, '#f0ece2', 'cloth', 40); n.ball((x, y-.605, h+.92), (.16, .012, .16), SAND_, 'gold', 18)
    n.bake(); taegeuk(-3.05, 2.6, z(-3, 2.6), 2.7); taegeuk(3.05, 2.6, z(3, 2.6), 2.7); M.confetti((-3, 3), (-1.6, 1.4), (1.8, 3.3), 34, (BRICK_, SAND_, NAVY))


# ------------------------------------------------------------------ 전국편에서 다시 빚은 축제
def f_cheongju():
    """초정약수축제: 톡 쏘는 샘물을 마시러 온 세종대왕."""
    z = festa(seed=1, crowd=(2, 3, 5)); n = M.Net(5); x, y, h = -1.10, 1.30, z(-1.1, 1.3)
    for k in range(3): M.ring(n, x, y, 1.42, h+.22*k, .22, .30, ('#a89c8c', '#96897a', '#b8ac9c'), .42)
    n.rods([(x, y, h+.40)], [(x, y, h+.50)], 1.18, '#7fb0b4', 'water', 56)
    for _ in range(70): a, q = n.r.uniform(0, 2*pi), n.r.uniform(0, 1.0); n.ball((x+q*math.cos(a), y+q*math.sin(a), h+.52+n.r.uniform(0, 1.5)*n.r.random()), n.r.uniform(.022, .060), '#e4f2f4', 'glass', 8)
    n.bake(); M.waterjets([(x-.45, y, h+.5, .75, -.10, '#dcecee'), (x, y+.1, h+.5, 1.15, 0, '#dcecee'), (x+.45, y, h+.5, .75, .10, '#dcecee')], 4)
    char(1.15, .65, z(1.1, .6), 2.05, -.2, '#a8282c', 'king', hands=((-.62, -.42, 1.16), (.60, -.30, .74)), beard='#3a3234', belt=SAND_, collar=SAND_, extra=[(S((-.62, -.52, 1.10), [(0, .07), (.05, .13), (.13, .17)]), '#c89a58', .01, 'wood'), (K((-.62, -.40, 1.18), (-.40, -.36, 1.30), .026), '#c89a58', .005, 'wood')])


def drama(d, W, H):
    """야외 영화 화면: 노을 진 호수에서 바이올린을 켜는 사람."""
    for y in range(H):
        t = y/H; d.line([(0, y), (W, y)], fill=(58+int(170*t), 62+int(96*t), 108+int(10*t)) if t < .66 else (38, 62, 88))
    d.ellipse([W*.60, H*.30, W*.76, H*.30+W*.16], fill=(248, 214, 140))
    d.polygon([(0, H*.66), (W*.16, H*.44), (W*.34, H*.62), (W*.52, H*.48), (W*.74, H*.63), (W, H*.46), (W, H*.68), (0, H*.68)], fill=(40, 46, 70))
    for k in range(5): w = W*(.07-.010*k); d.line([(W*.68-w, H*(.71+.05*k)), (W*.68+w, H*(.71+.05*k))], fill=(238, 200, 130), width=max(2, H//60))
    x, y = W*.27, H*.92
    d.ellipse([x-W*.034, y-H*.62, x+W*.034, y-H*.62+W*.075], fill=(26, 22, 30)); d.polygon([(x-W*.05, y), (x-W*.045, y-H*.42), (x+W*.045, y-H*.42), (x+W*.06, y)], fill=(26, 22, 30))
    d.line([(x+W*.03, y-H*.40), (x+W*.12, y-H*.44)], fill=(150, 80, 40), width=max(4, H//22)); d.line([(x+W*.02, y-H*.24), (x+W*.12, y-H*.58)], fill=(230, 220, 200), width=max(2, H//80))


def f_jecheon():
    """제천국제음악영화제: 밤하늘 아래 큰 화면 앞에서 피아노를 치는 음악가."""
    z = festa(seed=2, crowd=(1, 2, 5), stalls_=None); M.board(0, 2.95, z(0, 2.9), 5.4, 2.15, drama, '#2c2c34', legs=.40); h = podium(z, 0, 1.15, 2.75, 1.0, .24, '#5a4a4a', '#34507a')
    M.grandpiano(.85, 1.15, h, .92, -.1); char(-.95, .95, h, 1.55, .5, '#26262e', 'short', hands=((-.20, -.52, .96), (.46, -.46, .98)), pants='#26262e', sit=False, vest=WHITE_, collar='#a82430', trad=False); sig('film', -2.35, .55, z(-2.3, .5), .95)
    for x, c in ((-1.5, '#a8382c'), (.1, '#34507a'), (1.7, '#a8382c')): bench(x, -1.55, z(x, -1.5), .95); person(x-.25, -1.45, z(x, -1.5)+.10, 1.15, int(x*3) % 6, pi); person(x+.30, -1.45, z(x, -1.5)+.10, 1.10, int(x*5+2) % 6, pi)
    sig('note', 2.45, .35, z(2.4, .3)+1.2, .70); stars((-1.6, 3.4, 3.3), (1.8, 3.4, 3.1), s=.8)


def f_daegu():
    """대구핫페스티벌: 까만 안경을 낀 해님과 신나게 춤추는 사람들."""
    z = festa(seed=1, crowd=(2, 3, 5)); h = podium(z, 0, 1.6, 2.7, 1.15, .28, '#c8743a', BRICK_); k = clay.sky(0, 2.2, h+1.65, 1.60); M.sunball(0, 2.2, k, .98, '#e8932c'); n = M.Net(3)
    T, U_ = nrm(np.array(TOV, float)), np.array(UPV, float); P = lambda u, v, w: tuple(np.array((0, 2.2, k))+T*w+U_*v+np.array((u, 0, 0)))
    for q in (-1, 1):
        G = np.array([[P(q*.36+.29*math.cos(t)*d, .14+.22*math.sin(t)*d, 1.04-.05*d*d) for t in LIN(0, 2*pi, 33)] for d in LIN(0, 1, 9)]); [n.grid(G, '#1c1a20', 'glaze', flip=f) for f in (False, True)]
        n.tube(G[-1], .034, '#34323a', 'glaze', 7, cap=False); n.tube(np.array([P(q*(.62+.10*t), .16, .96-.35*t) for t in LIN(0, 1, 5)]), .035, '#1c1a20', 'glaze', 7)
    n.tube(np.array([P(-.10, .18, 1.02), P(0, .21, 1.03), P(.10, .18, 1.02)]), .035, '#1c1a20', 'glaze', 7); n.tube(np.array([P(.34*math.sin(t), -.22-.16*math.cos(t), 1.0) for t in LIN(-1.15, 1.15, 19)]), .034, '#7a2a1c', 'cloth', 8); n.bake()['air'] = .8
    char(-1.70, .75, h, 1.62, .2, '#d85a7a', 'long', hands=((-.76, -.14, 1.52), (.72, -.24, .96)), trad=False); char(1.70, .75, h, 1.68, -.2, '#3f78a8', 'cap', SAND_, hands=((-.72, -.24, .96), (.76, -.14, 1.55)), pants='#4a5266', trad=False); M.confetti((-3, 3), (-1.4, 1.2), (1.6, 3.3), 34, (BRICK_, SAND_, NAVY))


def f_gwangju():
    """고싸움놀이: 볏짚으로 엮은 커다란 고 두 개가 맞부딪치는 순간."""
    z = festa(seed=0, pave=False, crowd=(2, 3, 5), stalls_=None); h = z(0, 1.4)
    for q, c, v in ((-1, '#c8443a', '#a8382c'), (1, '#3f6fa8', '#34507a')):
        R_ = [(q*(1.12-1.0*math.cos(t)), 1.35+.46*math.sin(t), h+1.42+.84*math.sin(t)) for t in LIN(-2.50, 2.50, 15)]
        braid([(q*4.4, 1.95, h+.25), (q*3.4, 1.72, h+.62), (q*2.55, 1.45, h+.98)]+R_+[(q*2.62, 1.35, h+1.08), (q*3.5, 1.55, h+.66)], .25, 5+q)
        n = M.Net(4+q); [n.rods([(q*(1.05+.62*i), .75, h+.03)], [(q*(.95+.62*i), 1.45, h+.72+.10*i)], .055, '#8a5c38', 'wood', 10) for i in range(3)]; n.bake()
        char(q*2.72, 1.42, h+1.10, 1.20, -q*.30, WHITE_, 'band', c, hands=((-.72, -.14, 1.50), (.66, -.26, 1.20)), pants=WHITE_, vest=v, belt=c)
        for i, a in enumerate((2.75, 3.65)): puller(q*a, .15-.05*i, z(q*a, .1), 1.50-.08*i, -q*.14, WHITE_, v, c)

def f_taebaek():
    """태백산 눈축제: 눈으로 빚은 커다란 용과 눈썰매."""
    z = festa('snow', False, (2, 3, 5), 0, None); n = M.Net(5)
    for x, y, h, w, d in ((0, 1.65, .32, 2.45, 1.15),): U, A = np.meshgrid(LIN(0, 1, 18), LIN(0, 2*pi, 61), indexing='ij'); R_ = 1+.05*np.sin(A*5+1)+.04*np.sin(A*3); n.grid(np.stack([x+w*U*R_*np.cos(A), y+d*U*R_*np.sin(A), z(0, 1.6)+h*(1-U**4)+.03*np.sin(U*9+A*4)], -1), '#e6edf4', 'snow', flip=False)
    n.bake(); M.petrify(lambda: sig('dragon', 0, 1.55, z(0, 1.6)+.26, 2.05), '#c8dcec', 'snow', .30)
    char(-2.35, .45, z(-2.3, .4), 1.65, .3, '#c8443a', 'fur', '#ece6d8', hands=((-.72, -.14, 1.50), (.60, -.34, .80)), pants='#34507a', collar=WHITE_, trad=False); char(2.35, .35, z(2.3, .3), 1.55, -.3, '#3f78a8', 'fur', '#c8a878', hands=((-.60, -.34, .80), (.72, -.20, 1.36)), pants='#5a4a4a', trad=False, extra=[(E((.72, -.26, 1.44), (.13, .13, .13)), '#f0f4f8', .01, 'snow')])
    M.sled(-1.10, -1.35, z(-1.1, -1.3), 1.0, .2); sig('snowman', 1.55, -1.35, z(1.5, -1.3), .85); M.snowfall((-3.6, 3.6), (-2.6, 3.4), (.6, 3.4), 70, 5)


def f_wonju():
    """댄싱카니발: 깃털을 활짝 펴고 춤추는 사람들."""
    z = festa(seed=2, crowd=(2, 3, 5)); h = podium(z, 0, 1.4, 2.85, 1.25, .28, '#a83a5a', SAND_); n = M.Net(5)
    for x, y, s, c, k in ((-1.80, 1.35, 1.50, '#c8963a', ('#c8443a', '#d86a5a')), (0, 1.15, 1.85, '#a8283c', ('#3f8fa8', '#6ab0c4')), (1.80, 1.35, 1.50, '#4f8a6a', ('#d87a9a', '#e8a4bc'))):
        for i, a in enumerate(LIN(-.05, pi+.05, 11)): [M.leafblade(n, (x+.10*s*math.cos(a), y+.30*s, h+1.05*s+.06*math.sin(a)), (math.cos(a), .10, math.sin(a)+.15), L*s*(1+.12*math.sin(a)), .105*s, k[(i+j) % 2], 'cloth', .10, (0, -1., .2)) for j, L in enumerate((1.02, .74))]
        for i, a in enumerate(LIN(.5, pi-.5, 5)): M.leafblade(n, (x+.13*s*math.cos(a), y-.02, h+1.93*s), (math.cos(a)*.7, .05, math.sin(a)), .40*s, .055*s, k[i % 2], 'cloth', .05, (0, -1., 0))
        char(x, y, h, s, -.06*x, c, 'long', hands=((-.82, -.16, 1.40), (.82, -.16, 1.50)), belt=SAND_, trad=False, extra=[(H((0, .02, 1.93), .215, .030), SAND_, .006, 'gold')])
    n.bake(); M.confetti((-3, 3), (-1.6, .6), (1.6, 3.3), 34, (BRICK_, SAND_, NAVY, '#d87a9a'))


def f_gunsan():
    """군산시간여행축제: 옛 전차를 타고 떠나는 시간 여행."""
    z = festa(seed=2, crowd=(2, 5), stalls_=None); n = M.Net(3); h = z(0, 1.5)
    for v in (-.42, .42): n.rods([(-4.1, 1.75+v, h+.13)], [(4.1, 1.75+v, h+.13)], .045, '#8a8f94', 'iron', 8)
    for i in range(17): n.box((-4.0+.5*i, 1.75, h+.06), (.10, .72, .05), '#6a4a34', 'wood', .01)
    n.bake(); M.tramcar(-.65, 1.75, h+.16, 1.25, .02, '#8a3a34'); wares.s_clock(2.75, 1.05, z(2.7, 1), 1.55)
    char(-.35, -.55, z(-.3, -.5), 1.85, .1, '#5a4a3a', 'gat', '#3a3230', hands=((-.60, -.34, .74), (.74, -.16, 1.50)), pants='#4a4038', vest='#8a6a44', trad=False); char(.85, -.65, z(.8, -.6), 1.75, -.15, '#c8a86a', 'bob', hands=((-.18, -.50, .92), (.18, -.50, .92)), trad=False); luggage(-1.85, -.75, z(-1.8, -.7), 1.25)


def f_iksan():
    """익산서동축제: 꽃가마를 타고 온 선화공주와 마를 캐는 서동."""
    z = festa(seed=0, crowd=(2, 3, 5)); h = podium(z, 0, 1.5, 2.85, 1.2, .24, '#8a5a38', '#d87a9a'); M.palanquin(.15, 1.95, h, 1.85, 0, '#a8322a', '#2f4a3c'); hanbok(-.75, .75, h, 1.80, .12, '#f0d8a8', '#a8285a', 0, SAND_, False, True, None)
    char(1.35, .70, h, 1.75, -.2, '#b89468', 'band', '#4f7a5a', hands=((-.34, -.50, .92), (.34, -.50, .92)), pants=WHITE_, belt='#6a4a34', extra=[(S((0, -.62, .74), [(0, .22), (.06, .30), (.22, .34)]), '#b08850', .02, 'straw'), *[(K((-.20+.13*k, -.62, .98), (-.26+.17*k, -.66, 1.34+.05*(k % 2)), .060, .045), '#c0a078', .01, 'wood') for k in range(4)]])
    wood(FLAT(h), 'cherry', (-2.35, 1.95, 1.9), (2.45, 1.95, 1.9))


def f_jeongeup():
    """정읍사문화제: 달을 보며 남편이 돌아오기를 비는 여인."""
    z = festa(seed=1, crowd=(2, 3, 5)); mound(-.35, 1.75, 2.15, .95, z=z(0, 1.7)-.1); hanbok(-.45, 1.25, z(0, 1.4)+.78, 1.80, 0, '#e8d8dc', '#a8485a', 0, BRICK_, False, False)
    moon(1.55, 3.4, 2.75, .92); sig('candle', -1.75, .35, z(-1.7, .3), .85); lantern(1.65, .35, z(1.6, .3), 1.35); wood(z, 'pine', (-2.6, 2.6, 2.2)); n = M.Net(4); [n.ball((n.r.uniform(-3, 3), n.r.uniform(-1.2, 1.4), n.r.uniform(.8, 3.0)), .042, '#f4e89a', 'glow', 7) for _ in range(22)]; n.bake()


def f_donghae():
    """동해무릉제: 큰 거북을 타고 물결을 가르는 용왕님."""
    z = festa(seed=2, crowd=(2, 3, 5), stalls_=None, water=lambda x, y: ((x)/3.6)**2+((y-1.45)/1.55)**2-1); M.breaker(-2.7, 2.7, 2.35, .05, 1.10, 4); turtle(.10, 1.15, .05, 2.35, .1)
    char(.15, 1.20, 1.28, 1.72, 0, '#2f7f7a', 'crown', SAND_, hands=((-.62, -.36, .74), (.72, -.26, 1.24)), beard=WHITE_, belt=SAND_, collar=SAND_, extra=[(K((.76, -.30, .15), (.76, -.30, 2.05), .040), SAND_, .005, 'gold')]); M.splash(-1.75, .65, .06, .95); M.splash(1.95, .60, .06, .95, 6); fish(-2.55, .15, .30, .75, .2); crests([(-1.2, .25, .5), (1.4, .20, .5)], 3)


def f_gimje():
    """지평선축제: 볏짚으로 엮은 쌍룡과 줄다리기."""
    z = festa(seed=1, crowd=(2, 3, 5), stalls_=None); h = z(0, .5)+.60
    for q in (-1, 1): M.petrify(lambda q=q: sig('dragon', q*1.65, 2.25, z(q*1.6, 2.2), 1.62), '#c8a458', 'straw', .45)
    braid([(-4.35, .75, h-.22), (-2.2, .62, h), (0, .70, h+.05), (2.2, .62, h), (4.35, .75, h-.22)], .25, 4)
    for q, c in ((-1, '#c8443a'), (1, '#3f6fa8')):
        for i, a in enumerate((.95, 1.95, 2.95)): puller(q*a, 1.32, z(q*a, 1.3), 1.40-.05*i, q*.22, WHITE_, c, c)
    M.sheaf([(-3.6, -.55, z(-3.6, -.5), 1.15), (3.6, -.65, z(3.6, -.6), 1.15)], 4)


def f_gangneung():
    """강릉단오제: 그네 뛰는 처녀와 샅바를 맞잡은 씨름꾼."""
    z = festa(seed=1, crowd=(2, 3, 5)); n = M.Net(4); x, y, h = -1.35, 1.75, z(-1.3, 1.7)
    for q in (-1, 1): n.rods([(x+q*1.30, y, h)], [(x+q*1.02, y, h+3.15)], .11, '#8a6040', 'wood', 14, r2=.085); n.rods([(x+q*.42, y, h+3.10)], [(x+q*.36, y-.62, h+1.02)], .028, '#d8c8a0', 'straw', 8)
    n.rods([(x-1.22, y, h+3.10)], [(x+1.22, y, h+3.10)], .095, '#96693f', 'wood', 14); n.box((x, y-.64, h+1.00), (.48, .16, .045), '#a8382c', 'wood', .01); n.bake()
    hanbok(x, y-.64, h+1.05, 1.12, 0, '#e8c860', '#a8285a', 2, NAVY, False, True)
    n = M.Net(6); U, A = np.meshgrid(LIN(0, 1, 18), LIN(0, 2*pi, 61), indexing='ij'); f = fuzz(U*4*np.cos(A)+2, U*4*np.sin(A), 1.4, 5, 4); n.grid(np.stack([1.45+1.55*U*np.cos(A), .95+1.15*U*np.sin(A), z(1.4, 1)+.16-.10*U**6+.04*f], -1), np.clip(lin('#d0b484')*(.72+.45*f)[..., None], 0, 1), 'soil', flip=False); n.bake(); M.wrestlers(1.45, .95, z(1.4, 1)+.15, 1.25)


def f_chungju():
    """우륵문화제: 커다란 가야금을 타는 우륵과 춤추는 아이들."""
    z = festa(seed=0, crowd=(2, 3, 5)); h = podium(z, 0, 1.5, 2.9, 1.25, .26, '#c98a55', NAVY); [hanbok(x, 2.25, h, 1.40, k, a, b, 2, SAND_, False, True) for x, a, b, k in ((-1.85, '#ece6d8', '#a8382c', .12), (1.85, '#ece6d8', '#4f8a5a', -.12))]
    char(0, 1.75, h, 1.72, 0, '#4a7a9a', 'gat', '#26222a', hands=((-.44, -.56, .92), (.44, -.56, .92)), beard='#8a8488', belt=SAND_)
    n = M.Net(5); y, b = .62, h+.42
    U, V = np.meshgrid(LIN(-2.35, 2.35, 60), LIN(-1, 1, 17), indexing='ij'); f = fuzz(U*1.2, V*5, 1.5, 6, 4)
    n.grid(np.stack([U, y+.46*V, b+.16+.14*(1-V**2)], -1), np.clip(lin('#b07a44')*(.62+.6*f)[..., None], 0, 1), 'wood', flip=False); n.box((0, y, b+.06), (2.35, .46, .13), '#7a4a2c', 'wood', .03)
    [n.box((q*1.75, y, h+.17), (.14, .42, .17), '#5f3a24', 'wood', .02) for q in (-1, 1)]; n.box((-2.42, y, b+.10), (.12, .50, .20), '#5f3a24', 'wood', .03)
    for i in range(12): v = -.38+.069*i; n.tube(np.array([(-2.2, y+v, b+.33), (-1.45+.22*i, y+v, b+.43), (2.25, y+v, b+.32)]), .010, '#f0e6cc', 'straw', 5); n.rods([(-1.45+.22*i, y+v, b+.28)], [(-1.45+.22*i, y+v, b+.425)], .040, '#e0cfa8', 'wood', 9, r2=.014)
    n.bake()
