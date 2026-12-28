import re,json,numpy as np
from PIL import Image
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'datos'; W=D.parent/'prototipo'
for n in range(120,129):
    im=Image.open(D/f'imagenes/{n}.png').convert('RGB'); a=np.array(im).min(axis=2)<200
    r=a.sum(axis=1)>0; y=len(r)-1
    while not r[y]: y-=1
    while r[y]: y-=1        # sube por el código (P-46)
    while not r[y]: y-=1
    a=np.array(im).min(axis=2)[:y+1]<235; c=np.where(a.any(axis=0))[0]
    im=im.crop((c[0],0,c[-1]+1,y+1)).convert('RGBA'); p=np.array(im)
    # fondo blanco exterior transparente
    from collections import deque
    h,w=p.shape[:2]; w8=p[:,:,:3].min(axis=2)>215; s=np.zeros((h,w),bool); d=deque([(i,j) for i in range(h) for j in (0,w-1)]+[(i,j) for j in range(w) for i in (0,h-1)])
    while d:
        i,j=d.popleft()
        if 0<=i<h and 0<=j<w and w8[i,j] and not s[i,j]: s[i,j]=1; d.extend([(i+1,j),(i-1,j),(i,j+1),(i,j-1)])
    p[s,3]=0; Image.fromarray(p).save(W/f'img/{n}.png')
ids=[21,54,55,56,57,58,59,74,160,*range(120,129)]
Q={r['n']:dict(q=r['q'].replace(' ,',','),a=[re.sub(r'(\d)km','\\1 km',x[3:]) for x in r['alts']],k='abcd'.index(r['clave'])) for r in json.load(open(D/'preguntas.json',encoding='utf-8')) if r['n'] in ids}
Q[160]['q']=Q[160]['q'].lstrip('¿')
t=open(W/'plantilla.html',encoding='utf-8').read().replace('/*DATOS*/',json.dumps(Q,ensure_ascii=False)); open(W/'index.html','w',encoding='utf-8').write(t); print(len(t))
