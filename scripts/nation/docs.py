"""전국 표 두 장과 도시별 조사표를 게임 자료에 맞춰 쓴다."""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys, csv, io, json, os, re, collections
R=ROOT_+''; ids=sys.argv[1:] or sorted(p for p in os.listdir(R+'src/packs') if os.path.exists(R+f'src/packs/{p}/city.json'))
rd=lambda p: open(R+p,encoding='utf8').read()
def wr(p,s): open(R+p,'w',encoding='utf8').write(s)
fields=lambda l: next(csv.reader([l]))
def join(f):
    b=io.StringIO(); csv.writer(b,lineterminator='').writerow(f); return b.getvalue()
OR=WORK_+'orig-tiles.csv'
if not os.path.exists(OR): open(OR,'w',encoding='utf8').write(rd('docs/전국-칸별-최종안.csv'))
orig=collections.defaultdict(dict)
for l in open(OR,encoding='utf8').read().split('\n')[1:]:
    if l.strip():
        f=fields(l); orig[f[2]][int(f[3])]=f
INFO=json.load(open(WORK_+'info.json'))
import importlib; sys.path.insert(0,str(_P(__file__).resolve().parent/'hand')); sys.path.insert(0,R+'scripts/diorama'); import nation
T=nation.table(); LOOKS=json.load(open(R+'scripts/diorama/nation/looks.json'))   # 손으로 빚은 칸
SC=dict(temple='절집과 숲',fort='성문과 성벽',ruinfort='산등성이 성벽',oldhouse='옛집과 마당',seowon='서원',office='관아',cliffhouse='물가 벼랑 위 누각',lakehouse='연못가 정자',stones='돌탑과 돌 유적',tombs='둥근 무덤',village='마을 길',mountain='산봉우리',falls='폭포',valley='골짜기와 다리',cave='동굴',shore='바닷가',harbor='항구',seacliff='물가 바위',bridge='다리',cablecar='케이블카',lake='호수',damsite='둑',garden_='꽃밭',forest='숲길',farm='밭',wetland='습지',salt='소금밭',museum='전시관',market='시장',street='거리',plant='공장',port='항구와 공항',park='놀이공원',arena='경기장과 공연장',tower='전망대',station_='기차역',church='성당과 교회',oreum='화산 봉우리',snowhill='눈 언덕',windhill='바람 언덕',campus='넓은 건물과 뜰',memorial='기념 마당',kiln='가마',spring_='온천',shipyard='배 짓는 곳',track='철길',plaza_='광장',mod='손으로 하나씩 빚은 장면')
p1,p2='docs/전국-칸별-최종안.csv','docs/전국-36칸-최종안.csv'
L=rd(p1).split('\n'); at=collections.defaultdict(list)
for k,l in enumerate(L):
    if k and l.strip(): at[fields(l)[2]].append(k)
M=rd(p2).split('\n')
for c in ids:
    d=json.load(open(R+f'src/packs/{c}/city.json')); m=json.load(open(R+f'src/packs/{c}/market.json')); o=orig[c]; inf=d.get('inflation',1)
    byname={f[5]:f for f in o.values() if f[4]=='땅'}
    cn=importlib.import_module(c) if c in('cheongju','chungju','jecheon') else None
    rows=[]
    for i,t in enumerate(d['tiles']):
        if t['kind']=='land':
            f=list(byname[t['name']]); r=m[t['name']]; f[3]=str(i); f[6]=d['groups'][t['group']][0]; f[7]=str(r['price']); f[14]=f"{r['median']:g}"; f[15]=str(r['sales']); f[16]='대지 거래 환산' if 'landFactor' in r else '아파트 매매'
        else:
            f=list(o[i])
            if t['kind']=='spot':
                f[5]=t['name']; f[7]=str(round(25*inf)); 
                if cn:
                    q=cn.TILES[i]; f[17]=q[8]; f[13]='페이지 확인'; f[25]=''
                    for a,b in ((8,'where'),(9,'sort'),(11,'hist'),(12,'love')):
                        n=getattr(cn,'CSV',{}).get(i,{})
                        if b in n: f[a]=n[b]
            elif 'name' in t: f[5]=t['name']
        rows.append(f)
    for k,f in zip(at[c],rows): L[k]=join(f)
    k=next(k for k,l in enumerate(M) if f',{c},' in l); f=fields(M[k]); reg=d['region']
    f[4]=d['tiles'][35]['name']; f[5]=' / '.join(g for g,_ in d['groups'])
    for i,t in enumerate(d['tiles']): f[6+i]=rows[i][5]+(f" ({rows[i][7]})" if t['kind']=='land' else '')
    f[42]=f'{reg} 제작안'; M[k]=join(f)
    # 조사표
    sp=[(i,t) for i,t in enumerate(d['tiles']) if t['kind']=='spot']; tb=''
    for i,t in sp:
        fn=re.match(r'(\w+)\(',T[c]['spots'][i][0]).group(1); look=LOOKS.get(f'{c}{i}',{}); u=' '.join(f'[{n+1}]({v})' for n,v in enumerate(dict.fromkeys([*rows[i][17].split(),*look.get('ref',[])])) if v.startswith('http'))
        tb+=f"| {i} {t['name']} | {rows[i][8] or '-'} | {look.get('scene') or SC[fn]} | {' → '.join(t['stages'])} | {u or '-'} |\n"
    made=[(t['name'],LOOKS[f'{c}{i}']['note']) for i,t in sp if LOOKS.get(f'{c}{i}',{}).get('note')]
    src=sorted({re.match(r"mod\('(\w+)'",T[c]['spots'][i][0])[1] for i,_ in sp})
    how='명소 열두 곳은 '+', '.join(f'`scripts/diorama/cities/{q}.py`' for q in src)+'에 하나씩 손으로 빚었다. 칸마다 그곳 이야기의 주인공을 크게 세웠다. 비율과 재질은 실제와 가깝게 하되 주인공은 잘 보이도록 실제보다 크게 두었다. 사람의 얼굴과 차림은 상상해서 빚었고, 작가의 조형물은 본뜨지 않았다.'
    if made: how+=' 칸마다 무엇을 살리고 무엇을 각색했는지는 다음과 같다.\n'+'\n'.join(f'  - **{n}** {x}' for n,x in made)
    A=[f"{n} {v['sales']}" for n,v in m.items() if 'landFactor' not in v]; B=[f"{n} {v['sales']}" for n,v in m.items() if 'landFactor' in v]; few=[n for n,v in m.items() if v['sales']<3]
    name=reg if c!='gwangjugg' else '광주(경기)'
    wr(f'docs/소개글-출처-{name}.md',f"""# {reg}편 · {d['pitch']['hook']}

[전국 제작 기준](national-plan.md) · [칸별 전체 표](전국-칸별-최종안.csv) · [지도 출처](../public/img/{c}/source.txt)

{d['pitch']['body']}

## 명소와 출처

소개글은 아래 페이지에서 확인한 내용을 어린이가 읽기 쉽게 풀어 쓴 것이다. 확인한 때는 2026년 12월이다.

| 칸·명소 | 있는 곳 | 그림 장면 | 구매 → 1 → 2 → 3 | 확인한 페이지 |
| --- | --- | --- | --- | --- |
{tb}
- 모서리는 {', '.join(d['ui']['corners'])}이다.

## 그림과 지도의 각색

- {how}
- 단계가 오르며 더해지는 나무, 등불, 사람, 동물은 게임용 연출이다.
- 땅 소개글의 방향, 산과 들, 물가, 이웃 동네는 행정동 경계와 표고에서 셈한 값으로 적었다.
- 가운데 지도는 표고와 물길을 따라 그렸다. 칸이 몰린 곳을 넓혔고, 명소의 자리는 읍면동이나 마을을 기준으로 놓아 실제 위치와 차이가 있다.

## 실거래 자료

[공통 산식](regional-market.md)에 따라 2026년 7~12월 매매 자료의 ㎡당 값에 땅값을 정비례로 맞췄다. 12월은 16일까지 수집된 일부다.

| 근거 | 칸 (건수) |
| --- | --- |
| 아파트 매매 | {', '.join(A) or '없음'} |
| 대지 매매 환산(계수 6.054) | {', '.join(B) or '없음'} |

{('거래가 3건이 안 되는 칸은 '+', '.join(few)+'이다. 거래 하나에 값이 크게 흔들린다.') if few else '모든 칸이 3건 이상이다.'}

## 확인하지 못한 것

- 교과서 원문, 현장의 현재 운영 여부, 27인치 RK3576D 실기기 화면은 확인하지 않았다.
- 도착 안내는 Qwen3-TTS로 녹음한 안내원 목소리와 자막을 쓴다.
""")
wr(p1,'\n'.join(L)); wr(p2,'\n'.join(M)); print(len(ids),'곳 표와 조사표')
