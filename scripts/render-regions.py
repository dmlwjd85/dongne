# Classic models only. Use scripts/render-miniatures.mjs for the illustrated board.
"""Offline only. python scripts/render-regions.py path/to/three.min.js chungnam [spot key ...]"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, subprocess, json, sys

three, pack, *selected = sys.argv[1:]
if "--icons" in selected: selected.remove("--icons")
keys = json.loads(Path('src/packs', pack, 'models.json').read_text()).values()
out = Path('public/img/city', pack)
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox','--enable-unsafe-swiftshader'])
    page = browser.new_page()
    for script in [three, 'scripts/dangjin/models.js', 'scripts/regions.js','scripts/seosan.js']:
        page.add_script_tag(path=script)
    if pack == "seosan":
        art = {p.stem: "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
               for p in Path("scripts/seosan-art").glob("*.webp")}
        page.evaluate("sources=>loadSeosan(sources)", art)
    for key in selected or keys:
        assert key in keys
        if pack in ("pyeongtaek","suncheon","seosan"):
            data = page.evaluate("key=>mapIcon(key)",key)
            icons=Path("public/img", "ss" if pack=="seosan" else "sc" if pack=="suncheon" else "pt", "r"); icons.mkdir(parents=True,exist_ok=True)
            subprocess.run(["convert","webp:-","-trim","+repage","-resize","252x208","-quality","91",str(icons/(key+".webp"))], input=base64.b64decode(data.split(",")[1]),check=True)
            if "--icons" in sys.argv: continue
        for level in [-1,0,1,2,3]:
            data = page.evaluate('([key,level])=>regionBake(key,level)',[key,level])
            subprocess.run(['convert','-','-resize','468x576','-quality','94',str(out/f'{key}-{level}.webp')],
                           input=base64.b64decode(data.split(',')[1]), check=True)
        print(key,flush=True)
    browser.close()
