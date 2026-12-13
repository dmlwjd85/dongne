"""python scripts/pt-geometry.py HangJeongDong_ver20250101.geojson (Shapely 2).
Source: SGIS via https://github.com/vuski/admdongkor, CC BY 4.0.
Generalize the 25 administrative boundaries to 15 playing areas. The east
is expanded and crowded attractions are offset as on an illustrated map.
"""
import sys,json,math
from pathlib import Path
import shapely as s
from shapely.ops import transform

features=json.load(open(sys.argv[1]))['features']
def project(lon,lat):
    u=1030+2900*(lon-126.97)
    v=1000+3760*(37.025-lat)
    return (u if u<1000 else 1000+(u-1000)*1.06),v
def board(x,y):
    return round(x-.2*(y-1000)),round(y+.2*(x-1024))
districts={a['properties']['adm_nm'].split()[-1]:transform(project,s.geometry.shape(a['geometry'])).buffer(0)
    for a in features if a['properties']['sgg']=='41220'}
groups={1:'현덕면',3:'포승읍',4:'안중읍',6:'청북읍',8:'오성면',11:'팽성읍',16:'서탄면',
        17:'진위면',20:'고덕면',21:'송북동 지산동 송탄동',24:'서정동 중앙동',26:'신장1동 신장2동',
        29:'세교동 원평동 통복동 동삭동',31:'비전1동 비전2동 용이동 신평동',34:'고덕동'}
assert set(' '.join(groups.values()).split())==set(districts)
def paths(geom):
    out=''
    for poly in s.get_parts(geom):
        if poly.area<10:continue
        for ring in [poly.exterior,*poly.interiors]:
            points=[board(x,y) for x,y in ring.coords[:-1]]
            out+='M'+'L'.join('%d,%d'%p for p in points)+'Z'
    return out
# Locations are on the unrotated board. Landmark markers get their own
# outline and their area is removed from the municipality underneath.
spots={5:(649,1154),7:(824,1344),10:(922,1410),12:(804,1455),13:(1030,1129),14:(1121,947),
       19:(1118,697),22:(1309,595),25:(1459,659),28:(1199,802),32:(1384,1137),35:(1523,1052)}
corners={0:(1508,1208),9:(705,1392),18:(1225,1371),27:(1297,1055)}
anchor={1:(935,1300),3:(751,1092),4:(913,1121),6:(909,878),8:(1109,1073),11:(1223,1244),
        16:(1195,671),17:(1383,681),20:(1172,988),21:(1430,836),24:(1314,869),26:(1274,761),
        29:(1400,1032),31:(1491,1125),34:(1257,913)}
regs={}
areas=s.coverage_simplify([s.union_all([districts[n] for n in names.split()]) for names in groups.values()],3.4)
city=s.union_all(areas).buffer(1).buffer(-1).simplify(3)
markers=[]
for i,(x,y) in {**spots,**corners}.items():
    r=46 if i in spots else 34
    shape=s.affinity.scale(s.Point(x,y).buffer(r,quad_segs=5),1,.84)
    markers.append(shape)
    regs[i]=dict(c=board(x,y),zone=paths(shape),r=r)
    if i in spots:
        regs[i]['box']=[regs[i]['c'][0]-44,regs[i]['c'][1]-44,88,79]
for i,area in zip(groups,areas):
    p=area.difference(s.union_all(markers))
    regs[i]=dict(c=board(*anchor[i]),r=42,zone=paths(p))
    print(i,round(p.distance(s.Point(*anchor[i]))))
regs[5]['amb']=dict(t='boat',a=board(535,1252),b=board(706,1324),always=True)
dest=Path('src/living/pt');dest.mkdir(exist_ok=True)
(dest/'map.json').write_text(json.dumps(dict(regions=regs,outline=paths(city)),separators=(',',':'))+'\n')
