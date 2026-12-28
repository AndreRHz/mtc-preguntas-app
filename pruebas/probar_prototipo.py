from playwright.sync_api import sync_playwright
import json,re,tempfile
from pathlib import Path
I=Path(__file__).resolve().parents[1]/'prototipo/index.html'; T=tempfile.mkdtemp()
Q=json.loads(re.search(r'const Q=(\{.*?\});\n',open(I,encoding='utf-8').read()).group(1))
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h,sch in((390,844,'light'),(760,900,'dark')):
        g=b.new_page(viewport={'width':w,'height':h},color_scheme=sch);E=[];g.on('pageerror',lambda e:E.append(str(e)))
        g.goto(I.as_uri());sh=lambda n:g.screenshot(path=f'{T}/{w}-{n}.png',full_page=True)
        ov=lambda:g.evaluate('document.documentElement.scrollWidth-innerWidth')
        sh('0');O=[ov()]
        for f in('vel','sen'):
            g.click(f'[data-f={f}]');sh(f+'1');O.append(ov());g.click('.go[data-go=ejer]')
            c=0
            while not g.locator('.go[data-go=preg]').count():
                bins=g.locator('button[data-bin]');
                k=c%bins.count();bins.nth(k).click();c+=1
                if c==9: sh(f+'2');O.append(ov())
                assert c<200
            g.click('.go[data-go=preg]');bad=0;N=0
            while g.locator('[data-alt]').count():
                n=re.search(r'Pregunta (\d+)',g.inner_text('main')).group(1);k=Q[n]['k'];N+=1
                if bad<2 and n in('54','55','121','125') : 
                    bad+=1;g.click(f'[data-alt="{0 if k else 1}"]');sh(f+'3-%d'%bad);O.append(ov())
                else: g.click(f'[data-alt="{k}"]')
                g.click('#sig');assert N<40
            print(w,f,N,g.inner_text('h2'));sh(f+'4');g.click('#home')
        assert not E and max(O)<=0,(O,E)
        print(O,E,[x for x in g.locator('.fam span').all_inner_texts() if 'Dominas' in x])

print('Capturas en',T)
