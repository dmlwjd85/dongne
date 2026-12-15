# Classic models only. Use scripts/render-miniatures.mjs for the illustrated board.
"""Run from repo root with Playwright, chromium, ImageMagick and Three r160 browser script."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,subprocess,sys
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader'])
 p=b.new_page()
 p.add_script_tag(path=sys.argv[1])
 p.add_script_tag(path='scripts/dangjin/models.js')
 for i in list(map(int,sys.argv[2:])) or range(13):
  name='steel' if i==12 else 'spot-'+str(i+1)
  for level in [-1,0,1,2,3]:
   data=p.evaluate(f'bake({i},{level})')
   subprocess.run(['convert','webp:-','-resize','468x576','-quality','94',f'public/img/city/dangjin/{name}-{level}.webp'],input=base64.b64decode(data.split(',')[1]),check=True)
  print(name,flush=True)
