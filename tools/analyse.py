import re,os,glob,io,sys
from PIL import Image
from fontTools.ttLib import TTFont
from collections import Counter
K='emoji/maliit/plugins/com/jolla/custom_emoji/'
lib=open(K+'EmojiLibrary.qml',encoding='utf-8').read()
lib2=re.sub(r'/\*.*?\*/','',lib,flags=re.S)
have=[s for s in re.findall(r'"([^"]*)"',lib2) if s]
n=lambda s:s.replace('\ufe0f','')
H={n(s) for s in have}
print('in list',len(have),len(H))
sizes=Counter()
fs=os.listdir(K+'emoji'); 
for f in fs:
    im=Image.open(K+'emoji/'+f); sizes[(im.format,im.size,im.mode,getattr(im,'n_frames',1))]+=1
print(len(fs),sizes.most_common(8))
print('list entries without image',[s for s in have if s+'.gif' not in fs])
E=[]
g=sg=None
for l in open('emojidata/emoji-test.txt',encoding='utf-8'):
    if l.startswith('# group:'): g=l[8:].strip()
    elif l.startswith('# subgroup:'): sg=l[11:].strip()
    else:
        m=re.match(r'([0-9A-F ]+?)\s*; fully-qualified\s*# \S+ E([\d.]+) (.*)',l)
        if m: E.append((''.join(chr(int(x,16)) for x in m[1].split()),m[2],m[3],g,sg))
tone=lambda s:any(0x1F3FB<=ord(c)<=0x1F3FF for c in s)
base=[e for e in E if not tone(e[0])]
miss=[e for e in base if n(e[0]) not in H]
print('all',len(E),'without tones',len(base),'missing',len(miss))
print(Counter(e[3] for e in miss)); print(sorted(Counter(e[1] for e in miss).items(),key=lambda x:float(x[0])))
for p in ('emoji/fonts/notocoloremoji/Noto-COLRv1.ttf','emoji/fonts/custom/custom/SailfishEmoji.otf'):
    f=TTFont(p); c=f.getBestCmap(); print(p,list(f.keys()),'glyphs',len(f.getGlyphOrder()),f['head'].fontRevision)
    nc=[e for e in miss if any(ord(x) not in c for x in e[0] if x not in '\ufe0f\u200d')]
    print(' missing emoji with uncovered codepoints:',len(nc),Counter(e[1] for e in nc))
im=Image.new('RGB',(12*80,2*80),(60,20,20))
for i,s in enumerate(['😄','😍','👮','💃','❤','🐶','🦊','🌹','🍕','🏠','🚗','1⃣','👻','🎁','⌚','🔫','👪','💩','🎄','✅','♈','🕛','🍺','⚽']):
    p=K+'emoji/'+s+'.gif'
    if os.path.exists(p):
        a=Image.open(p).convert('RGBA').resize((72,72)); im.paste(a,(i%12*80+4,i//12*80+4),a)
im.save('work/old.png')
