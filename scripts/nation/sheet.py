"""sheet.py <출력> <도시...>  도시마다 한 줄, 명소 12곳 최고 단계"""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys, os
from PIL import Image, ImageDraw, ImageFont
B=WORK_+'bake/'; W,H=170,209
cs=sys.argv[2:]; o=Image.new('RGB',(W*12+70,H*len(cs)),(236,224,200)); d=ImageDraw.Draw(o)
for r,c in enumerate(cs):
    d.text((4,r*H+90),c[:10],fill=(60,40,30))
    for k,i in enumerate((5,7,10,12,13,14,19,22,25,28,32,35)):
        p=f'{B}{c}/{c}{i}-3.dot.png'
        if os.path.exists(p):
            a=Image.open(p).convert('RGBA'); a=a.resize((W,H),Image.LANCZOS); o.paste(a,(70+k*W,r*H),a)
        d.text((74+k*W,r*H+2),str(i),fill=(120,60,40))
o.save(sys.argv[1])
