"""python scripts/pt-geometry.py HangJeongDong_ver20250101.geojson [pyeongtaek|suncheon|seosan|daejeon|seoul|cheonan|gyeongju] (Shapely 2).
Source: SGIS via https://github.com/vuski/admdongkor, CC BY 4.0.
Generalize the administrative boundaries to 15 playing areas. The east
is expanded and crowded attractions are offset as on an illustrated map.
"""
import sys,json,math
from pathlib import Path

regions = {'pyeongtaek': 'pt', 'suncheon': 'sc', 'seosan': 'ss', 'daejeon': 'dj', 'seoul': 'sl', 'cheonan': 'ca', 'gyeongju': 'gj'}
pack = sys.argv[2] if len(sys.argv) == 3 else 'pyeongtaek'
if len(sys.argv) not in (2, 3) or pack not in regions:
    sys.exit('경계 자료와 지원하는 도시 ID를 지정하세요. ' + ', '.join(regions))

import shapely as s
from shapely.ops import transform

gj=pack=='gyeongju'
ca=pack=='cheonan'
sl=pack=='seoul'
dj=pack=='daejeon'
sc=pack=='suncheon'
ss=pack=='seosan'
features=json.load(open(sys.argv[1]))['features']
def project(lon,lat):
    if gj:
        # Expand the dense old capital between the western hills and Bomun.
        import numpy as np
        return (np.interp(lon,[128.97,129.13,129.19,129.22,129.25,129.34,129.54],[503,711,812,988,1120,1280,1568]),
                np.interp(lat,[35.63,35.75,35.81,35.84,35.87,35.94,36.05],[1480,1318,1170,979,784,622,451]))
    if ca:
        # Make room around the railway in the narrow western basin.
        import numpy as np
        return (np.interp(lon,[127.0,127.078,127.1,127.13,127.16,127.2,127.29,127.43],[510,565,622,782,975,1115,1360,1570]),
                np.interp(lat,[36.61,36.68,36.75,36.8,36.84,36.91,36.98],[1460,1330,1180,970,770,585,461]))
    if sl:
        # The old city between the mountains and the Han is dense with sites.
        import numpy as np
        return (np.interp(lon,[126.76,126.86,126.92,126.98,127.04,127.12,127.19],[518,694,827,1044,1264,1435,1577]),
                np.interp(lat,[37.42,37.49,37.53,37.56,37.59,37.65,37.71],[1467,1301,1100,913,760,601,460]))
    if dj:
        # Enlarge the Jung-gu basin so the bakery, old town and rail stop fit.
        import numpy as np
        return (np.interp(lon,[127.235,127.32,127.37,127.43,127.50,127.59],[524,720,955,1285,1440,1560]),
                np.interp(lat,[36.18,36.27,36.32,36.36,36.42,36.50],[1440,1278,1038,834,642,483]))
    if ss:
        # Stretch the five small urban neighbourhoods. Keep both bays open.
        import numpy as np
        return (np.interp(lon,[126.31,126.4,126.44,126.472,126.524,126.655],[519,761,900,1070,1240,1570]),
                np.interp(lat,[36.59,36.693,36.745,36.79,36.826,36.913,37.03],[1450,1280,1120,955,821,705,495]))
    if sc:
        # Expand the small neighbourhoods around Dongcheon for readability.
        import numpy as np
        return (np.interp(lon,[127.175,127.31,127.43,127.47,127.53,127.595],[568,793,1010,1120,1430,1560]),
                np.interp(lat,[34.831,34.905,34.944,34.967,35.02,35.19],[1422,1255,1090,915,768,505]))
    u=1030+2900*(lon-126.97)
    v=1000+3760*(37.025-lat)
    return (u if u<1000 else 1000+(u-1000)*1.06),v
def board(x,y):
    if pack=="pyeongtaek":x-=53
    return round(x-.2*(y-1000)),round(y+.2*(x-1024))
codes={'gj':{'47130'},'ca':{'44131','44133'},'ss':{'44210'},'sc':{'46150'},'pt':{'41220'}}
def in_city(code):
    if sl:return False  # Seoul is grouped by gu below.
    if dj:return code.startswith('30')
    return code in codes[regions[pack]]
districts={a['properties']['adm_nm'].split()[-1]:transform(project,s.geometry.shape(a['geometry'])).buffer(0)
           for a in features if in_city(a['properties']['sgg'])}
groups={1:'현덕면',3:'포승읍',4:'안중읍',6:'청북읍',8:'오성면',11:'팽성읍',16:'서탄면',
        17:'진위면',20:'고덕면',21:'송북동 지산동 송탄동',24:'서정동 중앙동',26:'신장1동 신장2동',
        29:'세교동 원평동 통복동 동삭동',31:'비전1동 비전2동 용이동 신평동',34:'고덕동'}
if sc:
    groups={1:'주암면',3:'송광면',4:'외서면',6:'낙안면',8:'상사면',11:'별량면',16:'승주읍',17:'월등면',
            20:'황전면',21:'서면',24:'향동 매곡동 삼산동',26:'왕조1동 왕조2동 덕연동',29:'도사동',
            31:'해룡면',34:'장천동 저전동 남제동 중앙동 조곡동 풍덕동'}
if ss:
    groups={1:'팔봉면',3:'지곡면',4:'대산읍',6:'부석면',8:'인지면',11:'고북면',16:'운산면',17:'해미면',
            20:'음암면',21:'성연면',24:'동문1동',26:'수석동',29:'석남동',31:'부춘동',34:'동문2동'}
if dj:
    groups={
        1:'대청동', 3:'용운동 효동 판암1동 판암2동 자양동 가양1동 가양2동 용전동 홍도동 중앙동 신인동 대동 성남동 삼성동', 4:'산내동',
        6:'신탄진동 석봉동 덕암동 목상동', 8:'회덕동 오정동 대화동', 11:'송촌동 비래동 중리동 법1동 법2동',
        16:'구즉동 관평동 신성동 전민동', 17:'노은1동 노은2동 노은3동', 20:'온천1동 온천2동 진잠동 학하동 원신흥동 상대동',
        21:'관저1동 관저2동 가수원동 기성동 도안동', 24:'도마1동 도마2동 복수동 정림동 변동 용문동 탄방동 괴정동 가장동 내동',
        26:'둔산1동 둔산2동 둔산3동 갈마1동 갈마2동 월평1동 월평2동 월평3동 만년동',
        29:'산성동', 31:'문화1동 문화2동 유천1동 유천2동 태평1동 태평2동 오류동 용두동',
        34:'은행선화동 목동 중촌동 대흥동 문창동 석교동 대사동 부사동'}
if gj:
    groups={1:'양남면',3:'문무대왕면',4:'감포읍',6:'안강읍',8:'강동면',11:'천북면',
            16:'외동읍 내남면',17:'불국동',20:'월성동 보덕동',21:'선도동',24:'현곡면',
            26:'건천읍 서면 산내면',29:'황오동 황남동 성건동 중부동',31:'황성동 동천동',34:'용강동'}
if ca:
    groups={1:'광덕면',3:'풍세면',4:'신방동 청룡동',6:'목천읍 성남면 수신면',
            8:'병천면 동면',11:'북면',16:'직산읍',17:'성거읍 입장면',20:'성환읍',
            21:'백석동',24:'불당1동 불당2동',26:'쌍용1동 쌍용2동 쌍용3동',
            29:'성정1동 성정2동 부성1동 부성2동',31:'신안동 원성1동 원성2동',
            34:'봉명동 일봉동 중앙동 문성동'}
if sl:
    wards={}
    for a in features:
        if a['properties']['sgg'].startswith('11'):
            ward=a['properties']['adm_nm'].split()[1]
            wards.setdefault(ward,[]).append(s.geometry.shape(a['geometry']))
    assert len(wards)==25
    districts={name:transform(project,s.union_all(parts)).buffer(0) for name,parts in wards.items()}
    groups={1:'서초구',3:'강남구',4:'송파구 강동구',6:'성동구 광진구',
            8:'성북구 동대문구 중랑구',11:'노원구 도봉구 강북구',
            16:'은평구',17:'서대문구',20:'마포구',21:'강서구 양천구',
            24:'구로구 금천구',26:'영등포구 동작구 관악구',
            29:'용산구',31:'중구',34:'종로구'}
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
spots={5:(649,1154),7:(743,1245),10:(924,1366),12:(747,1355),13:(1028,1191),14:(1032,944),
       19:(1046,680),22:(1306,558),25:(1474,639),28:(1105,800),32:(1351,1163),35:(1486,918)}
corners={0:(1514,1237),9:(618,1332),18:(1225,1371),27:(1265,1060)}
anchor={1:(930,1275),3:(751,1092),4:(913,1121),6:(909,878),8:(1109,1073),11:(1223,1244),
        16:(1195,671),17:(1383,681),20:(1169,977),21:(1430,836),24:(1338,867),26:(1274,761),
        29:(1379,1044),31:(1491,1125),34:(1257,913)}
if ss:
    anchor={1:(681,864),3:(831,754),4:(815,631),6:(707,1221),8:(837,1102),11:(1240,1340),
            16:(1410,1030),17:(1289,1192),20:(1208,939),21:(978,811),24:(1074,927),26:(1148,1055),
            29:(1032,1164),31:(874,932),34:(994,1007)}
    spots={5:(601,535),7:(942,531),10:(678,964),12:(773,1422),13:(1320,1164),14:(847,1312),
           19:(1510,975),22:(1464,1168),25:(1536,1065),28:(1396,940),32:(1361,844),35:(1008,1036)}
    corners={0:(928,974),9:(603,730),18:(1171,1365),27:(722,516)}
elif sc:
    anchor={1:(734,667),3:(660,934),4:(717,1216),6:(878,1114),8:(976,1147),11:(987,1329),16:(887,774),
        17:(939,620),20:(1113,621),21:(1257,738),24:(1114,860),26:(1419,899),29:(1157,1190),31:(1428,1193),34:(1192,1098)}
    spots={5:(765,865),7:(659,814),10:(868,1237),12:(620,699),13:(854,951),14:(1313,1280),
           19:(1129,952),22:(1480,1011),25:(1285,953),28:(1454,1360),32:(1522,1224),35:(1308,1149)}
    corners={0:(1189,1026),9:(1312,1393),18:(1192,1302),27:(1320,1053)}
else:
    spots.update({7:(791,1240),10:(944,1344),12:(842,1309),19:(1095,725),22:(1329,665),
                  25:(1440,679),28:(1235,826),35:(1480,1004)})
    corners.update({18:(1082,1295),0:(1440,1193)})
if dj:
    anchor={1:(1495,840),3:(1385,1070),4:(1310,1330),6:(1140,555),8:(1142,742),11:(1302,821),
            16:(910,584),17:(690,681),20:(690,993),21:(730,1200),24:(920,1090),26:(930,900),
            29:(1054,1305),31:(1080,1125),34:(1214,1068)}
    spots={5:(1305,521),7:(1400,689),10:(1300,914),12:(617,790),13:(1050,733),14:(730,871),
           19:(821,708),22:(932,689),25:(902,807),28:(1044,1230),32:(1125,990),35:(1228,976)}
    corners={0:(1033,903),9:(1470,648),18:(1258,1175),27:(1362,958)}
if sl:
    anchor={1:(1090,1345),3:(1290,1277),4:(1483,1076),6:(1357,980),8:(1340,812),11:(1293,606),
            16:(811,719),17:(893,838),20:(821,945),21:(663,1056),24:(766,1245),26:(901,1325),
            29:(957,1067),31:(1110,926),34:(1098,765)}
    spots={5:(1425,1143),7:(1262,1040),10:(1164,900),12:(1068,703),13:(982,799),14:(998,640),
           19:(731,877),22:(590,941),25:(776,1114),28:(1075,1182),32:(997,1140),35:(1075,1011)}
    corners={0:(991,893),9:(848,1016),18:(865,1168),27:(946,981)}
if ca:
    anchor={1:(650,1370),3:(864,1268),4:(815,1119),6:(1200,1192),8:(1450,1090),11:(1340,842),
            16:(850,649),17:(1135,641),20:(776,521),21:(714,829),24:(628,915),26:(720,1004),
            29:(856,800),31:(1025,889),34:(825,1007)}
    spots={5:(597,1337),7:(722,1243),10:(1210,1060),12:(1367,1105),13:(1461,1197),14:(1350,1213),
           19:(1120,808),22:(746,714),25:(633,823),28:(904,1181),32:(1027,1075),35:(949,995)}
    corners={0:(619,892),9:(995,745),18:(535,798),27:(918,917)}
if gj:
    anchor={1:(1370,1363),3:(1360,1200),4:(1465,1007),6:(805,533),8:(1120,534),11:(1155,714),
            16:(1075,1340),17:(1174,1215),20:(1137,1062),21:(708,1008),24:(756,763),26:(614,1158),
            29:(843,942),31:(915,816),34:(1017,739)}
    spots={5:(1448,1329),7:(1494,1217),10:(1513,1097),12:(998,571),13:(1267,1009),14:(1305,1123),
           19:(989,1054),22:(1036,1190),25:(1060,973),28:(815,1106),32:(919,988),35:(1225,1257)}
    corners={0:(1063,878),9:(1232,888),18:(906,1191),27:(679,1166)}
regs={}
areas=s.coverage_simplify([s.union_all([districts[n] for n in names.split()]) for names in groups.values()],3.4)
city=s.union_all(areas).buffer(1).buffer(-1).simplify(3)
# Constrain the footprint to the shore. Only the island is in open water.
from shapely.ops import nearest_points
limits={i:area.buffer(-10) for i,area in zip(groups,areas)}
inland=city.buffer(-38)
limits.update({i:inland for i in (*spots,*corners) if i!=9})
loc={**spots,**corners,**anchor}
for step in range(240):
    for i,(x,y) in list(loc.items()):
        for j,(a,b) in list(loc.items()):
            if i<=j:continue
            dx,dy=x-a,y-b
            dist=math.hypot(dx,dy) or 1
            gap=99 if i in groups and j in groups else 114
            if dist>=gap:continue
            offset=.51*(gap/dist-1)
            x+=dx*offset;y+=dy*offset
            loc[j]=(a-dx*offset,b-dy*offset)
        loc[i]=(x,y)
    for i,bounds in limits.items():
        pt=s.Point(*loc[i])
        if not bounds.covers(pt):loc[i]=nearest_points(bounds,pt)[0].coords[0]
for d in [anchor,spots,corners]:
    d.update({i:loc[i] for i in d})
for i,p in loc.items():
    if i!=9:assert city.contains(s.Point(*p)),i
markers=[]
for i,(x,y) in {**spots,**corners}.items():
    r=50 if i in spots else 44
    shape=s.affinity.scale(s.Point(x,y-3).buffer(r,quad_segs=8),1,.93)
    markers.append(shape)
    regs[i]=dict(c=board(x,y),zone=paths(shape),r=r)
    if i in spots:
        regs[i]['box']=[regs[i]['c'][0]-44,regs[i]['c'][1]-44,88,79]
for i,area in zip(groups,areas):
    p=area.difference(s.union_all(markers))
    regs[i]=dict(c=board(*anchor[i]),r=42,zone=paths(p))
    assert p.covers(s.Point(*anchor[i])),i
if pack=="pyeongtaek":regs[5]['amb']=dict(t='boat',a=board(535,1252),b=board(706,1324),always=True)
if sl:
    # Keep the geometry solver's iteration order and coordinates stable. Only the
    # perimeter indices change when the districts are ranked by market price.
    market=json.loads(Path('src/packs/seoul/market.json').read_text())
    land={names.split()[0]:regs.pop(i) for i,names in groups.items()}
    assert land.keys()==market.keys()
    for name,area in land.items():
        regs[market[name]['tile']]=dict(area,district=name)
dest = Path('src/living') / regions[pack]
dest.mkdir(exist_ok=True)
(dest/'map.json').write_text(json.dumps(dict(regions=regs,outline=paths(city)),ensure_ascii=False,separators=(',',':'))+'\n')
