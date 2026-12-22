# builds EmojiLibrary.qml and the image archives; run in the work folder after render.py
import re,io,sys,tarfile,pickle,runpy,contextlib,hashlib
R=sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()): A=runpy.run_path('work/an.py')
out,old,new=pickle.load(open('work/img.pkl','rb')); K=A['K']
E={e[0]:e for e in A['miss']}
sets=[[],[],[],[],[],[]]; late=[]
for s in new:
    _,v,name,g,sg=E[s]
    gendered=re.match(r'(man|woman|men|women)\b',name) or 'family' in name or 'couple with' in name or name.startswith('kiss')
    if g=='People & Body' and gendered: late.append(s); continue
    k={'Smileys & Emotion':1,'People & Body':1,'Animals & Nature':2,'Objects':3,'Food & Drink':3,'Activities':3,'Travel & Places':4,'Symbols':5,'Flags':5}[g]
    if sg=='sky & weather': k=2
    sets[k].append(s)
sets[1]+=late
src=open(K+'EmojiLibrary.qml',encoding='utf-8',newline='').read()
body=src[src.index('property variant emojiChar'):src.index('property variant spaceChar')]
clean=re.sub(r'/\*.*?\*/','',body,flags=re.S)
pages=[re.findall(r'"([^"]*)"',p) for p in re.findall(r'\[((?:\s*"[^"]*"\s*,?)+)\]',clean)]
assert all(len(p)==30 for p in pages),[len(p) for p in pages]
counts=[7,4,8,4,7]; assert sum(counts)==len(pages),len(pages)
lib=[];i=0
for k,c in enumerate(counts,1):
    flat=[x for p in pages[i:i+c] for x in p]; i+=c
    while flat[-1]=='': flat.pop()
    assert '' not in flat
    flat+=sets[k]; flat+=['']*(-len(flat)%30); lib.append([flat[j:j+30] for j in range(0,len(flat),30)])
def page(p): return '            ['+',\n             '.join(','.join(f'"{x}"' for x in p[j:j+10]) for j in range(0,30,10))+']'
txt='property variant emojiChar:\n    [\n    [ emptySet ],\n'+',\n'.join('        [\n'+',\n'.join(page(p) for p in s)+'\n        ]' for s in lib)+'\n    ];\n    '
open(R+'/EmojiLibrary.qml','w',encoding='utf-8',newline='\n').write((src[:src.index('property variant emojiChar')]+txt+src[src.index('property variant spaceChar'):]).replace('\r\n','\n').replace(' * Contact: Janne Edelman <janne.edelman@gmail.com>\n',' * Contact: Janne Edelman <janne.edelman@gmail.com>\n * Modified 2026 by TrulloF (sfos-emoji-plus): emoji up to Unicode 17 added.\n',1))
print('pages per set',[len(s) for s in lib],'entries',sum(x!='' for s in lib for p in s for x in p))
for s,a in zip(lib,(pages[:7],pages[7:11],pages[11:19],pages[19:23],pages[23:])):
    for pn,o in zip(s,a): assert all(y==x or x=='' for x,y in zip(o,pn))
def tar(name,items):
    with tarfile.open(f'{R}/{name}','w:gz',format=tarfile.PAX_FORMAT) as t:
        for s,d in items:
            ti=tarfile.TarInfo(s+'.png'); ti.size=len(d); ti.mode=0o644; t.addfile(ti,io.BytesIO(d))
tar('new.tar.gz',[(s,out[s]) for s in new]); tar('newlook.tar.gz',[(s,out[s]) for s in old])
# the old look is made on the phone from the keyboard's own images (install.sh)
open(R+'/original.sha256','w',newline='\n').write(''.join(hashlib.sha256(open(K+f,'rb').read()).hexdigest()+'  '+f+'\n' for f in ('EmojiLibrary.qml','EmojiSymbolKey.qml','EmojiCfgSymbolKey.qml','EmojiConfiguration.qml')))
