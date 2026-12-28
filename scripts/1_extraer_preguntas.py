import pdfplumber,sys,json,re,collections
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'datos'
F=D/'fuente/balotario-a1.pdf'; Q=[]
TI=7
clean=lambda s:re.sub(r'\s+',' ',(s or '')).strip()
with pdfplumber.open(F) as p:
    for pn,pg in enumerate(p.pages,1):
        for t in pg.find_tables():
            for row,cells in zip(t.extract(),t.rows):
                if row and row[0] and row[0].strip().isdigit():
                    full=[c for c in row if c is not None]
                    x0,top,x1,bot=cells.bbox
                    im=[i for i in pg.images if top-2<=(i['top']+i['bottom'])/2<=bot+2]
                    Q.append(dict(n=int(row[0]),pag=pn,cols=len(row),tema=clean(row[TI]),q=clean(row[TI+1]),alts=[clean(c) for c in row[TI+2:TI+6]],r=clean(row[-1]),img=len(im),imw=[(round(i['width']),round(i['height'])) for i in im]))
json.dump(Q,open(D/'extraido.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(Q),'filas; faltan',sorted(set(range(1,201))-{q['n'] for q in Q}))
print('temas',collections.Counter(q['tema'] for q in Q)); print('claves',collections.Counter(q['r'] for q in Q))
print('cols',collections.Counter(q['cols'] for q in Q)); print('con imagen',sum(q['img']>0 for q in Q),[q['n'] for q in Q if q['img']])
print('multi img',[(q['n'],q['imw']) for q in Q if q['img']>1])
print('alt mal',[(q['n'],q['alts']) for q in Q if len(q['alts'])!=4 or any(not a.startswith(l+')') for a,l in zip(q['alts'],'abcd'))])
print('mencionan señal/grafico sin img',[(q['n'],q['q'][:70]) for q in Q if not q['img'] and re.search(r'\([RPI]-|[RPI]-\d|gráfico|figura|muestra|siguientes marcas',q['q'])])

