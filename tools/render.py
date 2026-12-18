import runpy,io,json,html,os,contextlib
from PIL import Image
from playwright.sync_api import sync_playwright
with contextlib.redirect_stdout(io.StringIO()): A=runpy.run_path('work/an.py')
new=[e[0] for e in A['miss'] if e[1]!='18.0']; old=A['have']
allc=old+new; C=172; COL=40
cells=''.join(f'<div class=c><span>{html.escape(s if s in new or chr(0xfe0f) in s else s+chr(0xfe0f))}</span></div>' for s in allc)
fu='file:///'+os.path.abspath('emoji/fonts/notocoloremoji/Noto-COLRv1.ttf').replace('\\','/')
open('work/r.html','w',encoding='utf-8').write(f'''<meta charset=utf-8><style>@font-face{{font-family:N;src:url("{fu}")}}
body{{margin:0;width:{C*COL}px;font:128px N;line-height:{C}px}}.c{{float:left;width:{C}px;height:{C}px;overflow:hidden;display:flex;justify-content:center;white-space:nowrap}}</style>{cells}''')
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':C*COL,'height':C*(len(allc)//COL+1)})
    pg.goto('file:///'+os.path.abspath('work/r.html').replace('\\','/')); ok=pg.evaluate("document.fonts.load('72px N','😀').then(f=>document.fonts.ready).then(()=>document.fonts.check('72px N'))")
    w=pg.evaluate("[...document.querySelectorAll('span')].map(s=>s.getBoundingClientRect().width)")
    raw=pg.screenshot(omit_background=True); b.close()
im=Image.open(io.BytesIO(raw)).convert('RGBA'); print('font',ok,im.size)
from collections import Counter
print('widths',Counter(round(x) for x in w).most_common(6))
os.makedirs('work/img',exist_ok=True); bad=[];clip=[];tot=0;hashes={}
out={}
for i,s in enumerate(allc):
    c=im.crop((i%COL*C,i//COL*C,(i%COL+1)*C,(i//COL+1)*C)); bb=c.getbbox()
    if not bb or w[i]>170: bad.append(s); continue
    if bb[0]==0 or bb[1]==0 or bb[2]==C or bb[3]==C: clip.append(s)
    hashes.setdefault(c.tobytes(),[]).append(s)
    buf=io.BytesIO(); c.resize((128,128),Image.LANCZOS).quantize(256,method=Image.Quantize.FASTOCTREE).save(buf,'PNG',optimize=True)
    out[s]=buf.getvalue(); tot+=len(buf.getvalue())
import pickle; pickle.dump((out,old,new),open('work/img.pkl','wb'))
print('rendered',len(out),'KB',tot//1024,'bad',bad,'clip',len(clip),clip[:10]); print('identical',[v for v in hashes.values() if len(v)>1][:20])
K='emoji/maliit/plugins/com/jolla/custom_emoji/emoji/'
S=['😄','😍','👮','💃','❤','🐶','🌹','🍕','🏠','🚗','1⃣','👻','🎁','⌚','🔫','👪']
import random; random.seed(2); N=random.sample(new,48)
cv=Image.new('RGB',(16*84,5*84),(60,20,20))
def put(a,x,y): a=a.convert('RGBA').resize((72,72)); cv.paste(a,(x*84+6,y*84+6),a)
for i,s in enumerate(S): put(Image.open(K+s+'.gif'),i,0); put(Image.open(io.BytesIO(out[s])),i,1)
for i,s in enumerate(N): 
    if s in out: put(Image.open(io.BytesIO(out[s])),i%16,2+i//16)
cv.save('work/cmp.png')
