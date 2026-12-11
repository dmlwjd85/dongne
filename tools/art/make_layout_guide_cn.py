# 충남 위치 참고용 단순 지도(제미나이 첨부용 참고 그림. 게임에는 넣지 않는다)
import json, math
from PIL import Image, ImageDraw, ImageFont
d=json.load(open('skorea_municipalities_geo_simple.json'))
fs=[f for f in d['features'] if str(f['properties']['code'])[:2] in ('34','29')]  # 충남 + 세종(자리만)
others=[f for f in d['features'] if str(f['properties']['code'])[:2] in ('31','33','35','25','23')]
LON0,LON1,LAT0,LAT1=125.95,127.70,35.93,37.10
K=math.cos(math.radians(36.5)); S=2048
w=(LON1-LON0)*K; h=LAT1-LAT0; sc=S/max(w,h); ox=(S-w*sc)/2; oy=(S-h*sc)/2
def P(lon,lat): return ((lon-LON0)*K*sc+ox, (LAT1-lat)*sc+oy)
def rings(g):
    if g['type']=='Polygon': return [g['coordinates'][0]]
    return [p[0] for p in g['coordinates']]
img=Image.new('RGB',(S,S),(150,205,238)); dr=ImageDraw.Draw(img)
for f in others:
    for r in rings(f['geometry']): dr.polygon([P(*c[:2]) for c in r],fill=(226,226,214))
cent={}
for f in fs:
    nm=f['properties']['name']; cn=str(f['properties']['code']).startswith('34')
    big=max(rings(f['geometry']),key=len)
    for r in rings(f['geometry']): dr.polygon([P(*c[:2]) for c in r],fill=(247,240,222) if cn else (226,226,214),outline=(170,160,140))
    if cn:
        xs=[c[0] for c in big]; ys=[c[1] for c in big]; cent[nm]=(sum(xs)/len(xs),sum(ys)/len(ys))
# 천안 두 구 합치기
cent['천안시']=((cent['천안시서북구'][0]+cent['천안시동남구'][0])/2,(cent['천안시서북구'][1]+cent['천안시동남구'][1])/2); del cent['천안시서북구'],cent['천안시동남구']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
CITY=['계룡시','금산군','논산시','서천군','부여군','공주시','청양군','예산군','홍성군','태안군','보령시','서산시','당진시','아산시','천안시']
SPOT=[('관촉사',127.113,36.189),('국립생태원',126.722,36.030),('정림사지',126.913,36.279),('무령왕릉',127.095,36.461),('공산성',127.150,36.470),('수덕사',126.622,36.663),('꽃지',126.335,36.497),('대천해수욕장',126.514,36.305),('마애삼존상',126.602,36.770),('현충사',127.030,36.806),('독립기념관',127.223,36.783),('내포신도시',126.673,36.659),('천안아산역',127.104,36.794)]
pts={}
n=1
for c in CITY:
    x,y=P(*cent[c]); x-=(90 if c=='공주시' else 0); y+=(70 if c=='공주시' else 0); dr.ellipse([x-34,y-34,x+34,y+34],fill=(60,110,190)); dr.text((x,y),str(n),fill='white',font=font,anchor='mm'); pts[n]=(c,round(x),round(y)); n+=1
for nm,lo,la in SPOT:
    x,y=P(lo,la); dr.ellipse([x-30,y-30,x+30,y+30],fill=(214,72,72)); dr.text((x,y),str(n),fill='white',font=font,anchor='mm'); pts[n]=(nm,round(x),round(y)); n+=1
img.save('cn-layout-guide.png'); json.dump(pts,open('guide-pts.json','w'),ensure_ascii=False,indent=0)
print(pts)
