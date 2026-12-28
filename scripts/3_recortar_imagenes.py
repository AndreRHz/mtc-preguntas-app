import sys,json,io,pdfplumber,pypdfium2 as P
from PIL import Image,ImageDraw,ImageChops
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'datos'
F=D/'fuente/balotario-a1.pdf'; R={r['n']:r for r in json.load(open(D/'preguntas.json',encoding='utf-8'))}
pdf=P.PdfDocument(F); S=4; out={}; ex=[]
with pdfplumber.open(F) as d:
    for pn,pg in enumerate(d.pages):
        if not pg.images: continue
        big=pdf[pn].render(scale=S).to_pil().convert('RGB')
        rows=[(int(r[0]),c.bbox) for t in pg.find_tables() for r,c in zip(t.extract(),t.rows) if r and r[0] and r[0].strip().isdigit()]
        for i in pg.images:
            m=(i['top']+i['bottom'])/2; q=[n for n,b in rows if b[1]-2<=m<=b[3]+2]
            if not q: ex.append((pn+1,round(i['width']),round(i['height']))); continue
            im=big.crop([int(v*S) for v in (i['x0'],i['top'],i['x1'],i['bottom'])])
            bb=ImageChops.difference(im,Image.new('RGB',im.size,'white')).convert('L').point(lambda v:255*(v>12)).getbbox()
            if bb: im=im.crop(bb)
            assert q[0] not in out,q; im.save(D/f'imagenes/{q[0]:03d}.png'); out[q[0]]=im.size
print(len(out),'recortes; sin pregunta',ex,'; diferencia',set(out)^{n for n,r in R.items() if r['img']})
