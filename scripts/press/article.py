import json, zipfile
from pathlib import Path
from PIL import Image
from hwpx import HwpxDocument
from lxml import etree as ET
rows=json.loads(Path("scripts/press/article.json").read_text())
out=Path('article')
doc=HwpxDocument.new()
for kind,value in rows:
    if kind=='image':
        pic=out/(value+'.jpg')
        im=Image.open(pic)
        assert im.size==(2000,1125)
        doc.add_picture(pic.read_bytes(),'jpg',width=40800,height=22950)
    else:
        doc.add_paragraph(value)
doc.save('base.hwpx')
with zipfile.ZipFile('base.hwpx') as z:
    files={k:z.read(k) for k in z.namelist()}
header=ET.fromstring(files['Contents/header.xml'])
section=ET.fromstring(files['Contents/section0.xml'])
from copy import deepcopy
def elem(node,tag):
    return node.find('.//{*}'+tag)
def style(tag,name):
    parent=elem(header,tag)
    template=next(t for t in parent if t.get('id')=='0')
    v=deepcopy(template)
    v.set('id',str(1+max(int(t.get('id')) for t in parent if t.get('id'))))
    parent.append(v)
    parent.set('itemCnt',str(len(parent)))
    return v
spec={'k':(950,'#097369',True,650),'title':(1680,'#142F49',True,560),'sub':(1190,'#097369',True,800),
      'head':(1360,'#097369',True,400),'body':(1070,'#1A3042',False,500),
      'cap':(900,'#526774',False,760),'quote':(1120,'#14665F',True,200),'image':(900,'#142F49',False,130)}
ids={}
for key,(size,color,bold,after) in spec.items():
    c=style('charProperties',key)
    c.set('height',str(size));c.set('textColor',color)
    if bold and elem(c,'bold') is None:
        e=ET.Element('{'+ET.QName(c).namespace+'}bold')
        ul=elem(c,'underline')
        if ul is not None: ul.addprevious(e)
        else: c.append(e)
    p=style('paraProperties',key)
    elem(p,'align').set('horizontal','CENTER' if key in ['image','cap'] else 'LEFT')
    for spacing in p.findall('.//{*}lineSpacing'):
        spacing.set('value','145' if key=='body' else '125')
    for a in p.findall('.//{*}margin/{*}next'):
        a.set('value',str(after))
    ids[key]=(c.get('id'),p.get('id'))
page=elem(section,'pagePr')
page.set('width','59528');page.set('height','84188')
m=elem(page,'margin')
for key,value in {'left':7500,'right':7500,'top':6000,'bottom':5500,'header':1200,'footer':1200}.items():
    m.set(key,str(value))
paras=section.findall('./{*}p')
if len(paras)==len(rows)+1: paras=paras[1:]
assert len(rows)==len(paras),(len(rows),len(paras))
for i,(p,(kind,value)) in enumerate(zip(paras,rows)):
    cid,pid=ids[kind]
    p.set('paraPrIDRef',pid)
    if kind=='k' and i:p.set('pageBreak','1')
    for r in p.findall('./{*}run'):r.set('charPrIDRef',cid)
    for lines in p.findall('./{*}linesegarray'):p.remove(lines)
    if kind=='image':assert elem(p,'pic') is not None
for path,root in [('Contents/header.xml',header),('Contents/section0.xml',section)]:
    files[path]=ET.tostring(root,encoding='utf-8',xml_declaration=True,standalone=True)
target=out/'동네방네_당진_사회수업.hwpx'
with zipfile.ZipFile(target,'w') as z:
    for k,v in files.items():z.writestr(k,v,compress_type=0 if k=='mimetype' else 8)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert len([x for x in z.namelist() if x.startswith('BinData/')])==2
    z.extractall('package')
check=HwpxDocument.open(target)
assert '기지시줄다리기' in check.text.plain()
print('Reopened',target,target.stat().st_size,check.validate())
