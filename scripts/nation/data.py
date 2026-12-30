"""python data.py [도시 ...]   도시 자료를 게임이 읽는 파일로 쓴다. 여러 번 돌려도 된다."""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys, os, re, json, csv, io, math, zlib, glob, importlib, contextlib
sys.path.insert(0,str(_P(__file__).resolve().parent)); sys.path.insert(0,ROOT_+'scripts/diorama'); sys.path.insert(0,str(_P(__file__).resolve().parent/'hand'))
import numpy as np, shapely as S
from shapely.geometry import Point
with contextlib.redirect_stdout(io.StringIO()):
    from lands import *
import nation
TITLE={'gwangjugg':'경기 광주'}  # 같은 이름의 도시가 또 있을 때 화면에 쓰는 이름. 녹음하는 글은 region을 쓴다
R=ROOT=ROOT_+''; T=nation.table(); INFO=json.load(open(WORK_+'info.json')); MAP=json.load(open(R+'scripts/diorama/nation/map.json')); BAKE=WORK_+'bake/'
ROUTES=json.load(open(WORK_+'seek/routes.json')) if os.path.exists(WORK_+'seek/routes.json') else {}
COL=['#a6c982','#80bed4','#e3a272','#d6bd61','#d990ab']
SHORT={'구룡포 근대역사거리':'구룡포 거리','연오랑세오녀공원':'연오랑공원','포항국제불빛축제':'불빛축제','포항가속기연구소':'가속기연구소','호미곶 해맞이광장':'호미곶','국채보상운동기념공원':'국채보상공원','장생포 고래문화마을':'고래문화마을','세종국책연구단지':'국책연구단지','수원월드컵경기장':'월드컵경기장','성남하이테크밸리':'하이테크밸리','한국학중앙연구원':'한국학연구원','의정부예술의전당':'예술의전당','의정부미술도서관':'미술도서관','의정부음악도서관':'음악도서관','김중업건축박물관':'건축박물관','안양천생태이야기관':'생태이야기관','안양농수산물도매시장':'농수산물시장','고강선사유적공원':'선사유적공원','부천자연생태공원':'자연생태공원','광명업사이클아트센터':'업사이클센터','경기북부어린이박물관':'어린이박물관','동두천락페스티벌':'락페스티벌','시화호조력발전소':'조력발전소','가와지볍씨박물관':'볍씨박물관','아쿠아플라넷 일산':'아쿠아플라넷','고양어린이박물관':'어린이박물관','과천공연예술축제':'공연예술축제','고구려대장간마을':'대장간마을','구리코스모스축제':'코스모스축제','구리한강시민공원':'한강시민공원','거북섬 웨이브파크':'웨이브파크','방짜유기 전수교육관':'방짜유기관','군포문화예술회관':'문화예술회관','군포복합물류터미널':'물류터미널','의왕어린이철도축제':'철도축제','바라산자연휴양림':'바라산휴양림','용인미르스타디움':'미르스타디움','삼성전자 기흥사업장':'반도체 공장','안성3·1운동기념관':'3·1운동기념관','한강야생조류공원':'야생조류공원','애기봉평화생태공원':'애기봉','왕실도자페스티벌':'왕실도자축제','아우라지 베개용암':'베개용암','금은모래강변공원':'금은모래공원','애니메이션박물관':'만화영화박물관','막국수체험박물관':'막국수박물관','도째비골 스카이밸리':'도째비골','천곡황금박쥐동굴':'황금박쥐동굴','태백산 하늘전망대':'하늘전망대','고생대자연사박물관':'고생대박물관','365세이프타운':'세이프타운','속초시외버스터미널':'속초터미널','오창과학산업단지':'오창산업단지','청풍호반 케이블카':'청풍케이블카','청풍문화유산단지':'청풍문화단지','제천국제음악영화제':'음악영화제','군산시간여행축제':'시간여행축제','신흥동 일본식 가옥':'신흥동 옛집','군산근대역사박물관':'근대역사박물관','고도리 석조여래입상':'고도리 돌부처','국가식품클러스터':'식품클러스터','동학농민혁명기념관':'동학기념관','국립전북기상과학관':'기상과학관','천곡사지 칠층석탑':'천곡사지 탑','남원항공우주천문대':'남원천문대','여수세계박람회장':'여수박람회장','한반도지형 전망대':'한반도 전망대','광양숯불구이축제':'숯불구이축제','김천세계도자기박물관':'세계도자기관','광덕리 석조보살입상':'광덕리 돌보살','안동탈춤페스티벌':'안동탈춤축제','지산샛강생태공원':'지산샛강','근대역사문화거리':'근대문화거리','보현산댐 출렁다리':'보현산 다리','운주산승마자연휴양림':'운주산휴양림','낙동강생물자원관':'생물자원관','삼성현역사문화공원':'삼성현공원','스트로마톨라이트':'옛 화석','청동기문화박물관':'청동기박물관','소망진산 유등공원':'유등공원','익룡발자국전시관':'익룡전시관','통영여객선터미널':'여객선터미널','창선·삼천포대교':'삼천포대교','사천바다케이블카':'바다케이블카','밀양아리랑대축제':'밀양아리랑축제','옥포대첩기념공원':'옥포대첩공원','넥슨컴퓨터박물관':'컴퓨터박물관'}
BASE=dict(temple=('고요한 절집','조용한 절 마당','숲속 작은 절'),fort=('든든한 성문','굳게 선 성벽'),ruinfort=('산등성이 성벽','옛 성터의 아침'),oldhouse=('아담한 옛집','햇볕 드는 마당'),seowon=('글 읽는 마당','조용한 배움터'),office=('원님의 관아','넓은 관청 마당'),cliffhouse=('벼랑 위 누각','물가의 누각'),lakehouse=('연못가 정자',),stones=('돌이 전하는 이야기','옛 돌 앞뜰'),tombs=('둥근 무덤 언덕','잔디 고운 언덕'),village=('정겨운 마을','골목 어귀'),mountain=('우뚝 솟은 봉우리','산으로 가는 길'),falls=('쏟아지는 폭포',),valley=('맑은 골짜기',),cave=('신비한 동굴',),shore=('조용한 바닷가','파도 치는 모래밭'),harbor=('작은 포구','배 들어온 항구'),seacliff=('바위 선 물가','파도 맞는 바위'),bridge=('물 위의 다리',),cablecar=('하늘길 정거장',),lake=('잔잔한 물가','바람 부는 물가'),damsite=('물을 막은 둑',),garden_=('꽃 피는 뜰','향기 나는 뜰'),forest=('푸른 숲길','나무 그늘 길'),farm=('너른 밭','햇살 드는 밭'),wetland=('갈대 우거진 습지',),salt=('하얀 소금밭',),museum=('문 여는 전시관','이야기를 모은 집','새 전시관'),market=('시장 들머리','북적이는 시장'),street=('이야기 있는 거리',),plant=('문 여는 일터',),port=('문 여는 항구',),park=('문 여는 놀이터',),arena=('문 여는 무대',),tower=('언덕 위 전망대',),station_=('작은 기차역',),church=('종탑 있는 집',),oreum=('바다 곁 봉우리',),snowhill=('하얀 눈 언덕',),windhill=('바람 부는 언덕',),campus=('배움의 뜰',),memorial=('기억의 마당',),kiln=('불 지핀 가마',),spring_=('따뜻한 온천',),shipyard=('배 짓는 바닷가',),track=('철길 위 작은 차',),plaza_=('너른 광장',))
WET=('shore','harbor','seacliff','port','shipyard')
def bat(s): c=ord(s[-1]); return (c-0xAC00)%28 if 0xAC00<=c<=0xD7A3 else (1 if s[-1] in '013678LMNR' else 0)
def j(s,a,b): return s+(a if bat(re.sub(r'[^가-힣0-9A-Z]','',s) or s) else b)
def ro(s): b=bat(s); return s+('으로' if b and b!=8 else '로')
K=np.load(WORK_+'korea.npz'); HH=K['h'].astype(np.float32); LL=K['land']; AC=K['acc']; X0,Y0,ZZ=int(K['x0']),int(K['y0']),int(K['z'])
def cell(lon,lat):
    n=2**ZZ; return int(((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-Y0)*256),int(((lon+180)/360*n-X0)*256)
def facts(g):
    import cv2
    x0,y0,x1,y1=g.bounds; r0,c0=cell(x0,y1); r1,c1=cell(x1,y0); r0-=2;c0-=2;r1+=3;c1+=3
    m=np.zeros((r1-r0,c1-c0),np.uint8)
    for p in S.get_parts(g):
        if p.geom_type=='Polygon': cv2.fillPoly(m,[np.array([cell(a,b)[::-1] for a,b in p.exterior.coords],np.int32)-[c0,r0]],1)
    if not m.any(): m[m.shape[0]//2,m.shape[1]//2]=1
    h=HH[r0:r1,c0:c1]; l=LL[r0:r1,c0:c1]; a=AC[r0:r1,c0:c1]; on=m>0
    near=cv2.dilate(m,np.ones((3,3),np.uint8))>0
    hv=h[on]; gy,gx=np.gradient(cv2.GaussianBlur(h,(0,0),1.0)); sl=np.hypot(gx,gy)[on]
    return dict(mean=float(hv.mean()),hi=float(np.percentile(hv,95)),slope=float(sl.mean()),coast=int(((l==0)&near).sum()),river=float(a[on].max()),n=int(on.sum()))
DIR8=['동쪽','동북쪽','북쪽','서북쪽','서쪽','서남쪽','남쪽','동남쪽']
def landtext(city,name,f,d,spots,nb,top,rr,used):
    kind='마을' if name.endswith('리') or name.endswith('마을') else '고장' if name.endswith(('면','읍')) else '동네'
    where=f'{city} {d}의' if d else f'{city} 한가운데의'
    if f['coast']>3: A=['바다를 마주한','파도 소리가 들리는','바닷바람이 부는']
    elif f['slope']>16 and f['mean']>130: A=['높은 산에 둘러싸인','산이 깊은','푸른 산이 품은']
    elif f['slope']>9: A=['산자락에 자리한','낮은 산과 골짜기가 있는','뒷산이 포근한']
    elif f['river']>30000: A=['큰 강이 지나는','강바람이 부는','강가에 자리한']
    elif name.endswith(('면','읍','리')): A=['너른 들이 펼쳐진','논과 밭이 이어지는','들길이 시원한']
    else: A=['사람들이 많이 모여 사는','집과 가게가 옹기종기 모인','길이 여러 갈래로 이어지는']
    one=f'{where} {A[rr%len(A)]} {kind}예요.' if kind in('동네',) else f'{where} {A[rr%len(A)]} {kind}이에요.'
    if top: two='이 여행에서 땅값이 가장 높은 곳이에요.'
    elif spots: two=[f'{j(spots[0],"이","가")} 여기 있어요.',f'{j(spots[0],"을","를")} 보러 사람들이 찾아와요.',f'발길을 옮기면 {j(spots[0],"을","를")} 만나요.'][rr//3%3]
    elif len(nb)>1: two=[f'{j(nb[0],"과","와")} {nb[1]} 사이에 있어요.',f'길을 나서면 {nb[0]}, {ro(nb[1])} 이어져요.',f'{nb[0]}, {j(nb[1],"과","와")} 이웃해 있어요.'][rr//3%3]
    elif nb: two=f'{j(nb[0],"과","와")} 이웃해 있어요.'
    else: two='천천히 걸으며 동네 이름의 뜻을 찾아봐요.'
    return one+' '+two
def split(n):
    q=n.replace('(',' (')
    if len(n)<=5: return None
    if ' ' in n:
        i=min((k for k,c in enumerate(n) if c==' '),key=lambda k:abs(k-len(n)/2)); return i+1 if 1<i<len(n)-1 else None
    if '·' in n: return None
    for s in ('국립수목원','자연휴양림','해수욕장','도매시장','문화예술회관','초등학교','테마파크','테마공원','생태공원','역사공원','호수공원','박물관','미술관','과학관','기념관','전시관','도서관','문학관','천문대','전망대','수목원','휴양림','식물원','케이블카','출렁다리','중앙시장','공설시장','어시장','동물원','발전소','제철소','산성','읍성','향교','서원','공원','시장','마을','대교','동굴','폭포','계곡','해변','고택','축제','광장','항구','온천','호수','습지','센터','거리','다리','타워'):
        if n.endswith(s) and 2<=len(n)-len(s)<=6: return len(n)-len(s)
    return None
PAL={'절':'leaf'}
LIFE=dict(shore=('wave',50,90),harbor=('wave',52,92),seacliff=('wave',50,92),lake=('wave',52,84),cliffhouse=('wave',50,92),port=('wave',50,94),shipyard=('wave',52,92),bridge=('wave',48,90),lakehouse=('wave',56,82),damsite=('wave',54,92),wetland=('leaf',74,50),falls=('wave',58,80),valley=('wave',58,84),salt=('glint',50,60),temple=('leaf',70,50),seowon=('leaf',30,50),forest=('leaf',40,48),garden_=('motes',60,60),mountain=('leaf',66,58),ruinfort=('leaf',30,48),fort=('window',58,56),oldhouse=('leaf',72,48),office=('window',58,60),tombs=('leaf',28,52),village=('smoke',44,48),market=('smoke',52,56),street=('window',58,54),plant=('smoke',34,26),kiln=('smoke',64,34),museum=('window',58,62),campus=('window',58,60),arena=('motes',58,52),tower=('glint',60,34),station_=('smoke',50,54),church=('window',58,58),stones=('motes',58,50),cave=('motes',58,60),park=('motes',60,46),farm=('motes',58,62),cablecar=('motes',60,40),oreum=('motes',58,44),snowhill=('motes',58,60),windhill=('motes',58,56),memorial=('motes',58,50),spring_=('smoke',58,60),track=('leaf',48,52),plaza_=('motes',58,54))
OLD=re.compile('역사')
def season(tile,fn):
    P=[('spring',('garden_','lake','track','campus','oldhouse','fort','ruinfort','lakehouse'),'꽃 핀 {} 걷기'),('summer',('shore','falls','valley','seacliff','cave','harbor','park','bridge','lake'),'시원한 {} 나들이'),('autumn',('mountain','temple','seowon','forest','tombs','wetland','farm','cliffhouse','stones'),'단풍 물든 {} 보기'),('winter',('museum','market','street','arena','spring_','plant','station_','tower','campus','church','kiln'),'따뜻하게 {} 둘러보기')]
    used=set(); out=[]
    for _,ks,t in P:
        c=[i for k in ks for i in nation.SPOT if fn[i]==k and i not in used]
        c+= [i for i in nation.SPOT if i not in used and i not in c]
        row=[]
        for i in c[:2]:
            used.add(i); row.append(dict(tile=i,text=(t if fn[i] in ks else '{} 천천히 둘러보기').format(tile[i])))
        out.append(row)
    return out
STAR=dict(chinatown='street',mireuk='stones',gat='stones',seoseok='mountain',yongdu='seacliff',warship='port',dinoegg='stones',strom='stones',windcliff='windhill',udo='seacliff')   # 손으로 빚은 대표 명소가 속하는 장면 종류
LOOKS=json.load(open(R+'scripts/diorama/nation/looks.json'))   # 손으로 빚은 칸의 단계 이름과 움직임 자리
def kind_(e):
    m=re.search(r"like='(\w+)'",e) or re.match(r"mod\('stars','(\w+)'\)",e)
    return STAR.get(m.group(1),m.group(1)) if m else re.match(r'(\w+)\(',e).group(1)
def build(c):
    rows={int(r[3]):r for r in ROWS[c]}; reg=rows[0][1].split('(')[0]
    order=INFO[c]['order']; U={int(k):S.from_wkb(bytes.fromhex(v)) for k,v in json.load(open(WORK_+f'area/{c}.json')).items()}
    cn=None
    if c in('cheongju','chungju','jecheon'): cn=importlib.import_module(c)
    cnt={i:t for i,t in enumerate(cn.TILES)} if cn else {}
    land={o[0]:o for o in order}; names={}; market={}
    for t,n,g,med,sales,how in order:
        lf='대지' in how; m=float(med)
        market[n]=dict(sales=int(float(sales)),median=round(m,2),**({'landFactor':6.054} if lf else {}),price=max(3,round(m*(6.054 if lf else 1)/10.534)))
        names[t]=n
    inf=max(1,int(sum(v['price'] for v in market.values())/len(market)/21*5+.5)/5)
    groups=[]; 
    for k in range(5): groups.append(land[LAND[k*3]][2])
    for i in nation.SPOT:
        n=rows[i][5].strip()
        if cn: n=cnt[i][1]
        names[i]=n
    co=[re.sub(r'^[^(]*\(|\)$','',rows[i][5]) if '(' in rows[i][5] else rows[i][5] for i in (0,9,18,27)]
    if cn: co=[re.search(r'\((.*)\)',cnt[i][1]).group(1) for i in (0,9,18,27)]
    F={t:facts(g) for t,g in U.items()}
    whole=S.union_all(list(U.values())); hub=Point(MAP[c]['corners']['0']) if '0' in MAP[c]['corners'] else whole.centroid
    cen=Point((hub.x+whole.centroid.x)/2,(hub.y+whole.centroid.y)/2); rad=math.sqrt(whole.area/math.pi)
    sp={int(k):Point(v) for k,v in MAP[c]['spots'].items()}
    coast=any(f['coast']>3 for f in F.values()) and c not in ('gwangju',)
    fn={i:kind_(T[c]['spots'][i][0]) for i in nation.SPOT}
    expr={i:T[c]['spots'][i][0] for i in nation.SPOT}
    # 물가 칸
    wet=[i for i in nation.SPOT if fn[i] in (WET if coast else ('lake','lakehouse','damsite','wetland','valley','bridge','harbor','falls','cliffhouse')) or (coast and ("'sea'" in expr[i] or 'sea=True' in expr[i]))][:5]
    key='coast' if coast else 'river'
    for t in sorted(U,key=lambda t:-F[t][key]):
        if len(wet)>=6: break
        if F[t][key]>(3 if coast else 9000): wet.append(t)
    if len(wet)<2: wet+= [t for t in sorted(U,key=lambda t:-F[t]['river']) if t not in wet][:2-len(wet)]
    assert min(market,key=lambda n:market[n]['median']*market[n].get('landFactor',1))==names[1] or min(v['median']*v.get('landFactor',1) for v in market.values())==market[names[1]]['median']*market[names[1]].get('landFactor',1),c
    tiles=[]; used=set(); life={}
    say=lambda k:dict(start=f'{co[0]}에서 출발해요!',island=f'{co[1]}에서 쉬어 가요.',festival=f'{j(co[2],"이","가")} 열렸어요!',travel=f'{co[3]}에서 여행을 떠나요!')[k]
    KIND='start land chance land land spot land spot land island land spot spot spot spot chance land land festival spot land land spot chance land spot land travel spot land tax land spot chance land spot'.split()
    KIND=['start','land','chance','land','land','spot','land','spot','land','island','spot','land','spot','spot','spot','chance','land','land','festival','spot','land','land','spot','chance','land','spot','land','travel','spot','land','tax','land','spot','chance','land','spot']
    nmspot={}
    for i,p in sp.items():
        t=min(U,key=lambda t:U[t].distance(p)); 
        if U[t].distance(p)<.004: nmspot.setdefault(t,[]).append(names[i])
    stagenames={}
    for i,k in enumerate(KIND):
        if k in('start','island','festival','travel'):
            pre=dict(start='출발',island='무인도',festival='축제',travel='여행')[k]; q=['start','island','festival','travel'].index(k)
            tiles.append(dict(kind=k,name=f'{pre}({co[q]})',say=say(k)))
        elif k in('chance','tax'): tiles.append(dict(kind=k))
        elif k=='land':
            n=names[i]; g=U[i]; ce=g.centroid; dx,dy=(ce.x-cen.x)*.8,ce.y-cen.y; dd=math.hypot(dx,dy)
            d='' if dd<rad*.22 else DIR8[int(round(math.degrees(math.atan2(dy,dx))/45))%8]
            nb=sorted((names[t] for t in U if t!=i and U[t].distance(g)<2e-4),key=lambda s:zlib.crc32((s+n).encode()))[:2]
            old=next((v for v in cnt.values() if v[0]=='land' and v[1]==n),None)
            text=old[3] if old else landtext(reg,n,F[i],d,nmspot.get(i,[]),nb,i==34,zlib.crc32((c+n).encode())%997,used)
            assert 20<=len(text)<=86,(c,n,len(text),text)
            tiles.append(dict(kind='land',name=n,group=LAND.index(i)//3,intro=text,**({'water':1} if i in wet else {})))
        else:
            e,a,b=T[c]['spots'][i]; old=bool(OLD.search(rows[i][9])) if not cn else cnt[i][3]
            f=f'{BAKE}{c}/{c}{i}.json'; g=json.load(open(f)) if os.path.exists(f) else None
            if cn:
                a,b=cnt[i][4],cnt[i][6][1]
            q=zlib.crc32(f'{c}{i}'.encode()); base=BASE.get(fn[i],('처음 만난 모습',)); 
            st=[base[q%len(base)]]+(g or ['꽃 핀 뜰','나들이 온 가족','축제 여는 날'])
            if fn[i]=='mod': st=list(cnt[i][5])
            look=LOOKS.get(f'{c}{i}')
            if look: st=look['stages']
            st=[('등불 켠 토성' if s=='별 뜬 토성' else s) for s in st]
            assert len(set(st))==4,(c,i,st)
            kd=cnt[i][6][0] if cn else 'old' if old else 'eat' if fn[i]=='market' else 'see'
            assert 20<=len(a)<=86 and len(b)>8,(c,i,a,b)
            tiles.append(dict(kind='spot',name=names[i],intro=a,**({'old':1} if old else {}),stages=st,story=[kd,b],**({'water':1} if i in wet else {})))
            life[f'{c}{i}']=look['life'] if look else list(LIFE.get(fn[i],('motes',58,54)))
            if cn and fn[i]=='mod': pass
    assert len({t['name'] for t in tiles if t['kind'] in('land','spot')})==27,(c,[n for n in names.values() if list(names.values()).count(n)>1])
    short={n:SHORT[n] for n in [*names.values(),*co] if n in SHORT}
    pre=reg+' '
    for n in names.values():
        if n not in short and n.startswith(pre) and len(n)>7: short[n]=n[len(pre):]
    sh=lambda n:short.get(n,n)
    sm=lambda n:(sh(n)[len(reg):] if sh(n).startswith(reg) and len(sh(n))>6 and len(sh(n))-len(reg)>=2 else sh(n))
    spl={}
    for n in {*names.values(),*co,*short.values()}:
        q=split(n)
        if q: spl[n]=q
    p35,p14=names[35],None
    third=[i for i in (25,14,12,32,28,10,22,7,5,13,19) if i!=35]
    pk=[35]+third[:2]
    say16={'temple':'숲속 고요한 절','fort':'든든한 옛 성문','ruinfort':'산등성이 옛 성','oldhouse':'이야기 있는 옛집','seowon':'글 읽던 배움터','office':'고을 원님의 관아','cliffhouse':'물가 벼랑 위 누각','lakehouse':'연못가 정자','stones':'돌에 새긴 이야기','tombs':'둥근 무덤 언덕','village':'정겨운 마을 길','mountain':'시원한 산봉우리','falls':'쏟아지는 물줄기','valley':'맑은 골짜기 물','cave':'신비한 굴속 여행','shore':'파도 소리 바닷가','harbor':'배가 드나드는 항구','seacliff':'파도가 빚은 바위','bridge':'물 위를 건너는 길','cablecar':'하늘을 나는 길','lake':'잔잔한 물가 산책','damsite':'물을 막은 큰 둑','garden_':'꽃과 나무의 뜰','forest':'나무 그늘 숲길','farm':'달콤한 열매 밭','wetland':'새가 쉬는 갈대밭','salt':'하얀 소금밭','museum':'볼거리 가득한 곳','market':'맛있는 냄새 가득','street':'걷기 좋은 거리','plant':'물건이 태어나는 곳','port':'큰 배와 비행기','park':'신나는 놀이터','arena':'함성 가득한 무대','tower':'한눈에 보는 풍경','station_':'기차 이야기','church':'종소리 울리는 집','oreum':'바다 곁 화산','snowhill':'하얀 눈밭','windhill':'바람 부는 언덕','campus':'넓은 배움의 뜰','memorial':'기억하는 마당','kiln':'불과 흙의 솜씨','spring_':'따끈한 온천물','shipyard':'거북선의 고향','track':'철길 위 작은 차','plaza_':'이야기 있는 광장','mod':'꼭 들러 볼 곳'}
    if cn: P=cn.PITCH; pitch=dict(hook=P['hook'],body=P['body'],picks=[list(x) for x in P['picks']],call=P['call'])
    else: pitch=dict(hook=T[c]['hook'],body=T[c]['body'],picks=[[names[i],say16[fn[i]]] for i in pk],call=f'{ro(reg)} 놀러 오세요!')
    assert len(pitch['hook'])<=24 and len(pitch['body'])<=110 and len(pitch['call'])<=30,(c,len(pitch['hook']),len(pitch['body']))
    c8=13; hike=next((i for i in nation.SPOT if fn[i] in('mountain','ruinfort','temple','cablecar','tower')),28); far=5
    titles={1:f'{co[0]}에서 여행을 시작해요!',2:f'{sh(co[2])}에서 상을 받았어요!',3:f'{reg} 들판에 풍년이 들었어요!',4:f'{reg} 명소를 골라 떠나요!',5:f'{sh(co[2])} 무대에 초대됐어요!',8:f'{ro(names[c8])} 나들이를 가요!',9:f'{co[1]}에 안개가 자욱해요',10:'간식을 너무 많이 먹었어요',13:f'{names[far]} 가는 버스를 놓쳤어요',15:f'{names[hike]} 다녀오니 다리가 아파요'}
    old=json.load(open(R+f'src/packs/{c}/city.json')) if os.path.exists(R+f'src/packs/{c}/city.json') else {}
    city=dict(id=c,region=reg,**({'title':TITLE[c]} if c in TITLE else {}),**({'coast':1} if coast else {}),**({'inflation':inf} if inf>1 else {}),groups=[[g,COL[k]] for k,g in enumerate(groups)],tiles=tiles,chance8=c8,titles=titles,effect8=f'{ro(names[c8])} 가요.',season=season(names,fn),
        ui=dict(corners=co,mapNames=[sm(co[0]),sm(co[1]),sm(co[2]),sm(co[3])],splitAt=spl,**({'shortNames':short} if short else {})),pitch=pitch,spring=f'{reg}에 봄이 왔어요! 함께 여행을 떠나요.',routes=ROUTES.get(c) or old.get('routes',[9626,15482,14838,21621]),life=life)
    d=R+f'src/packs/{c}'; os.makedirs(d,exist_ok=True); W=lambda p,s:open(p,'w',encoding='utf8').write(s)
    W(d+'/city.json',json.dumps(city,ensure_ascii=False,indent=1)+'\n'); W(d+'/market.json',json.dumps(market,ensure_ascii=False,indent=2)+'\n'); W(d+'/models.json',json.dumps({names[i]:f'{c}{i}' for i in nation.SPOT},ensure_ascii=False,indent=2)+'\n')
    W(d+'/index.ts',f"import city from './city.json';\nimport market from './market.json';\nimport {{ nationPack }} from '../nation';\n\nexport const {c} = nationPack(city, market);\n")
    return city,market,names,co,rows,F,fn
if __name__=='__main__':
    cs=sys.argv[1:] or list(T); err=[]
    for c in cs:
        try: build(c)
        except Exception as e: err.append((c,repr(e)[:300]))
    for e in err: print(*e)
    print(len(cs)-len(err),'곳')
