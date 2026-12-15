import {chromium} from 'playwright';
import {mkdirSync,readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({channel:'chrome',headless:true});
mkdirSync('article',{recursive:true});
const page=await browser.newPage({viewport:{width:1600,height:900},deviceScaleFactor:1.25,serviceWorkers:'block'});
page.on('pageerror',e=>console.log(e.message));
const base='http://localhost:4288/dongne/?pack=dangjin&render=tablet&quality=full';
async function visit(extra){
  await page.goto(base+extra,{waitUntil:'domcontentloaded'});
  await page.waitForSelector('#world.ready',{state:'attached'});
  await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.evaluate(()=>DN.pack.id),'dangjin');
}
async function shot(name){
  await page.waitForTimeout(400);
  const path='article/'+name+'.jpg';
  await page.screenshot({path,quality:93,type:'jpeg'});
  assert.ok(readFileSync(path).length>80000);
}
try{
  await visit('');
  await page.waitForSelector('#home',{state:'visible'});
  await shot('01-choose');
  await visit('&mode=direct&seed=7');
  await page.waitForSelector('.aim-roll');
  await shot('02-board');
  await visit('&scene=ami&seed=7');
  await page.waitForFunction(()=>__dn.sceneDone==='ami');
  assert.equal(await page.evaluate(()=>__dn.state().owners[8].level),3);
  console.log(await page.evaluate(()=>DN.pack.tiles[8].name));
  await shot('03-ami');
  const rows=JSON.parse(readFileSync('scripts/press/article.json','utf8'));
  const html=rows.map(([type,value])=>{
    if(type==='image')return '<img src="data:image/jpeg;base64,'+readFileSync('article/'+value+'.jpg').toString('base64')+'">';
    const safe=value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    return '<p class="'+type+'">'+safe+'</p>';
  });
  const print=await browser.newPage();
  await print.setContent('<!doctype html><html lang="ko"><meta charset="utf-8"><style>'+ `
    @page{size:A4;margin:0} *{box-sizing:border-box}body,p{margin:0}
    body{font:11pt/1.65 "Noto Sans CJK KR",sans-serif;color:#173448;word-break:keep-all}
    section{width:210mm;height:296mm;padding:16mm 19mm 13mm;break-after:page}
    section:last-child{break-after:auto}
    .k{font-size:10pt;font-weight:700;white-space:pre;color:#0a7264;border-bottom:2px solid;padding-bottom:7px;margin-bottom:17px}
    .title,.head{font-weight:900;letter-spacing:-.055em}
    .title{font-size:21pt;line-height:1.32;letter-spacing:-.065em}
    .sub,.head,.quote{font-weight:700;color:#086e60}
    .sub{font-size:12pt;margin-top:6px}.head{font-size:15pt;margin:13px 0 4px}
    .body,.quote{margin:10px 0 0;letter-spacing:-.018em}
    img{display:block;width:150mm;height:auto;margin:14px auto 4px}
    .cap{text-align:center;font-size:9pt;color:#5e707a}
    .quote{padding:7px 12px;border-left:3px solid #0a7264;background:#edf6f2}
    section.compact{font-size:10.5pt;line-height:1.56}section.compact img{width:136mm}
  `+'</style><section>'+html.slice(0,10).join('')+'</section><section>'+html.slice(10).join('')+'</section></html>');
  await print.evaluate(async()=>{
    await Promise.all(Array.from(document.images,i=>i.decode()));
    await document.fonts.ready;
    for(const s of document.querySelectorAll('section')){
      if(s.lastElementChild.getBoundingClientRect().bottom>s.getBoundingClientRect().bottom-43)s.classList.add('compact');
      if(s.lastElementChild.getBoundingClientRect().bottom>s.getBoundingClientRect().bottom-30)throw Error('layout exceeds A4');
    }
  });
  const pdf=await print.pdf({path:'article/dangjin.pdf',printBackground:true,preferCSSPageSize:true});
  console.log('PDF bytes',pdf.length);
}finally{await browser.close()}
