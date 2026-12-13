"""Bake the four special buttons using the same orthographic projection as properties."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,sys
folders={'seosan':'ss','suncheon':'sc','pyeongtaek':'pt','chungnam':'cn','dangjin':''}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader'])
    p=b.new_page()
    for f in [sys.argv[1],'scripts/dangjin/models.js','scripts/regions.js','scripts/seosan.js','scripts/corners.js','src/living/geo.js','src/living/art.js','src/living/cn/art.js']:
        p.add_script_tag(path=f)
    for pack in sys.argv[2:] or folders:
        for j,i in enumerate([0,9,17,26]):
            data=p.evaluate("""async ([pack,j,i])=>{
             const art=pack==='dangjin'?window.ART:window.PACKART.chungnam.ART;
             const [x,y,w,h]=art.corners[i], {c,q}=window.GEO.tiles[i];
             const img=new Image();img.src=cornerBake(pack,j);await img.decode();
             const tile=document.createElement('canvas');tile.width=w*3;tile.height=h*3;
             const ctx=tile.getContext('2d');
             const [a,b,,d]=q, u=b.map((x,k)=>x-a[k]),v=d.map((x,k)=>x-a[k]);
             ctx.scale(3,3);ctx.translate(c[0]-x,c[1]-y);
             // Project the four top-face vertices, allowing room for the bevel below.
             const scale=pack==='dangjin'?.925:1;
             ctx.scale(scale,scale);
             ctx.transform(...u,...v,0,0);
             const m=new DOMMatrix([9.25,1.94,-1.74,7.55,0,0]).inverse();
             ctx.transform(m.a,m.b,m.c,m.d,0,0);
             ctx.drawImage(img,-6.5,-9.528,13,16);
             return tile.toDataURL('image/webp',.95);
            }""",[pack,j,i])
            Path('public/img',folders[pack],'t',f'corner-{i}.webp').write_bytes(base64.b64decode(data.split(',')[1]))
            print(pack,i,flush=True)
