"""Recorre las 10 familias de señales verticales completas, en celular y PC.

Para cada familia: ficha, ejercicio "elegir" (con fallos a propósito) y preguntas.
Uso: python pruebas/probar_senales.py URL   (mejor la versión compilada: npm run build && npm run preview)
"""
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

from PIL import Image
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
FICHAS = json.load(open(RAIZ / 'datos/fichas/senales-verticales.json', encoding='utf-8'))['familias']
Q = {p['n']: p for p in json.load(open(RAIZ / 'datos/preguntas.json', encoding='utf-8'))}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
CAPTURAS = tempfile.mkdtemp()
IMAGEN_LISTA = 'i => i.complete && i.naturalWidth > 0'
LISTO = '[data-alt]:enabled, h2:has-text("Acertaste")'


def es_ancha(n):
    w, h = Image.open(RAIZ / f'app/public/img/{n:03d}.png').size
    return w / h > 1.4


TAMANOS = [(390, 844, 'light', 'celular'), (1280, 800, 'dark', 'pc')]
posiciones = Counter()  # posición en que salió la opción correcta del ejercicio

with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, modo, nombre in TAMANOS:
        pag = nav.new_page(viewport={'width': ancho, 'height': alto}, color_scheme=modo)
        errores, faltan, desborde = [], [], []
        pag.on('pageerror', lambda e: errores.append(str(e)))
        pag.on('console', lambda m: m.type == 'error' and errores.append(m.text))
        pag.on('response', lambda r: r.status >= 400 and faltan.append(r.url))
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        pag.reload()

        def revisar(n):
            try:
                pag.wait_for_function(f'[...document.images].every({IMAGEN_LISTA})', timeout=10000)
            except PlaywrightTimeoutError:
                malas = pag.evaluate(f'[...document.images].filter(i => !({IMAGEN_LISTA})(i)).map(i => i.src)')
                raise AssertionError(f'Imágenes sin cargar en {n}: {malas}') from None
            desborde.append((n, pag.evaluate('document.documentElement.scrollWidth - innerWidth')))
            pag.screenshot(path=f'{CAPTURAS}/{nombre}-{n}.png', full_page=True)

        # Inicio: dos temas y 12 familias
        pag.wait_for_selector('[data-familia]')
        temas = pag.locator('[data-tema]').evaluate_all('e => e.map(s => s.dataset.tema)')
        assert temas == ['Señales verticales', 'Velocidad y luces'], temas
        assert pag.locator('[data-familia]').count() == 12
        tema = pag.locator('[data-tema="Señales verticales"] [data-estado-tema]').inner_text()
        assert tema == '11 familias · 66 preguntas, sin empezar', tema
        revisar('0-inicio')

        for f in FICHAS:
            fid = f['id']
            pag.click(f'[data-familia="{fid}"]')
            pag.wait_for_selector(f'h2:text-is("{f["nombre"]}")')

            # ---------- Ficha ----------
            grupos = f['ficha']['grupos']
            assert pag.locator('section[data-id]').count() == len(grupos), fid
            revisar(f'{fid}-1-ficha')
            for g in grupos:
                for s in g['senales']:
                    tarjeta = pag.locator(f'section[data-id="{g["id"]}"] [data-id="{s["id"]}"]')
                    texto = tarjeta.inner_text()
                    assert s['dibujo'] in texto and s['significa'] in texto, (fid, s['id'])
                    assert ('ojo' not in s) or s['ojo'] in texto, (fid, s['id'])
                    ancha = tarjeta.get_attribute('data-ancha') is not None
                    assert ancha == ('img' in s and es_ancha(s['img'])), (fid, s['id'], 'proporción')
                    if ancha:
                        # A lo ancho y encima del texto
                        caja = tarjeta.bounding_box()
                        img = tarjeta.locator('img').bounding_box()
                        txt = tarjeta.locator('p').first.bounding_box()
                        assert img['width'] > caja['width'] * 0.8 and img['y'] + img['height'] <= txt['y'] + 1, (fid, s['id'])
                        tarjeta.screenshot(path=f'{CAPTURAS}/{nombre}-ancha-{s["img"]}.png')

            # ---------- Ejercicio "elegir" ----------
            pag.click('text=Ya la vi, a comparar')
            pag.wait_for_selector('[data-elemento]')
            el_json = f['ejercicio']['elementos']
            turnos, fallos, vueltas = 0, 0, Counter()
            primera = True
            while pag.locator('[data-elemento]').count():
                i = int(pag.get_attribute('[data-elemento]', 'data-elemento'))
                vez = int(pag.get_attribute('[data-elemento]', 'data-vez'))
                el = el_json[i]
                turnos += 1
                vueltas[i] += 1
                assert vez == vueltas[i], (fid, i, vez, vueltas[i])
                botones = pag.locator('[data-opcion]')
                textos = botones.all_inner_texts()
                assert sorted(textos) == sorted(el['opciones']), (fid, textos)
                posiciones[textos.index(el['correcta'])] += 1
                # Falla el primer elemento; en la primera familia, también cuando vuelve
                fallar = primera or (fid == FICHAS[0]['id'] and vez == 2)
                primera = False
                if fallar:
                    mala = next(t for t in textos if t != el['correcta'])
                    pag.click(f'[data-opcion]:text-is("{mala}")')
                    assert pag.locator(f'[data-opcion]:text-is("{mala}")').is_disabled()
                    assert el['pista'] in pag.inner_text('main'), (fid, 'pista')
                    assert int(pag.get_attribute('[data-elemento]', 'data-elemento')) == i, 'se puede intentar otra vez'
                    if vez == 1:
                        revisar(f'{fid}-2-pista')
                    fallos += 1
                pag.click(f'[data-opcion]:text-is("{el["correcta"]}"):enabled')
                if fallar:
                    assert 'vuelve al final' in pag.inner_text('main')
                pag.wait_for_function(
                    f'(() => {{ const e = document.querySelector("[data-elemento]");'
                    f' return !e || e.dataset.elemento !== "{i}" || e.dataset.vez !== "{vez}" }})()'
                )
                assert turnos < 100
            # Termina cuando cada elemento se acertó a la primera en alguna aparición
            assert turnos == len(el_json) + fallos, (fid, turnos, len(el_json), fallos)
            assert all(v >= 1 for v in vueltas.values()) and len(vueltas) == len(el_json)
            assert pag.inner_text('h2') == f['ejercicio']['fin'], pag.inner_text('h2')
            assert f'Tuviste {fallos}' in pag.inner_text('main')
            revisar(f'{fid}-3-fin')

            # ---------- Preguntas ----------
            pag.click('[data-go=preguntas]')
            pag.wait_for_selector(LISTO)
            total = len([n for n in Q.values() if n['familia'] == f['nombre']])
            fallada = None
            while pag.locator('[data-alt]').count():
                n = int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))
                k = CLAVE[n]
                if fallada is None:
                    fallada = n
                    pag.click(f'[data-alt="{0 if k else 1}"]')
                    pag.wait_for_selector('#siguiente')
                    caja = pag.locator('[aria-live] > div').inner_text()
                    assert 'No es esa' in caja and f['explicaciones'][str(n)] in caja, (fid, n)
                    marcadas = pag.locator('.bg-resaltado[data-id]').evaluate_all('e => e.map(x => x.dataset.id)')
                    assert sorted(marcadas) == sorted(f['resaltar'][str(n)]), (fid, n, marcadas)
                    revisar(f'{fid}-4-fallo-{n}')
                else:
                    pag.click(f'[data-alt="{k}"]')
                    pag.wait_for_selector('#siguiente')
                    caja = pag.locator('[aria-live] > div').inner_text()
                    assert 'Correcto' in caja and f['explicaciones'][str(n)] in caja, (fid, n)
                pag.click('#siguiente')
                pag.wait_for_selector(LISTO)
            assert pag.inner_text('h2') == f'Acertaste {total - 1} de {total} a la primera', pag.inner_text('h2')
            print(nombre, fid, f'ejercicio: {turnos} turnos, {fallos} fallos | preguntas: {total}')
            pag.click('#familias')
            pag.wait_for_selector('[data-familia]')

        # Inicio con avance: el tema suma sus familias
        tema = pag.locator('[data-tema="Señales verticales"] [data-estado-tema]').inner_text()
        assert tema == '11 familias · 66 preguntas · 47 en camino · 10 por repasar', tema
        revisar('5-inicio-con-avance')

        assert max(d for _, d in desborde) <= 0, ('desborde horizontal', [x for x in desborde if x[1] > 0])
        assert not errores, errores
        assert not faltan, ('archivos que no cargan', faltan)
        print(nombre, f'{ancho}x{alto}', modo, 'OK: 10 familias, sin errores, sin desborde, sin archivos faltantes')
    nav.close()

# La opción correcta viene primera en el JSON: en la app debe salir en distintas posiciones.
assert len(posiciones) >= 3 and posiciones[0] < sum(posiciones.values()) * 0.6, posiciones
print('Posición de la respuesta correcta en el ejercicio:', dict(sorted(posiciones.items())))
print('Capturas en', CAPTURAS)
