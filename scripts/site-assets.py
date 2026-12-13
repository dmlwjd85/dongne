"""Offline workshop plate and a short, filtered brush sound. Three r160 as argv[1]."""
import base64,subprocess,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader'])
    p=b.new_page()
    for f in [sys.argv[1],'scripts/dangjin/models.js']:
        p.add_script_tag(path=f)
    result=p.evaluate("""()=>bake(1,1,0,()=>{
      slab(.008,8.99,.077,7.6,.71,0xb39765);
      for(let j=-4;j<=4;j++){
        box(j*.84,.08,0,.048,.035,7.16,cream);
        box(0,.08,j*.84,7.16,.035,.048,cream)
      }
    },true,false)""")
    subprocess.run(['convert','webp:-','-resize','364x448','-quality','92','public/img/city/foundation.webp'],
        input=base64.b64decode(result.split(',')[1]),check=True)
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anoisesrc=color=pink:duration=0.34:seed=94',
  '-af','highpass=f=190,lowpass=f=2850,afade=in:d=0.1,afade=out:st=0.13:d=0.21,volume=2.4',
  '-ar','44100','-b:a','96k','public/sfx/sweep.mp3'],check=True)
