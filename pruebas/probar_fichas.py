"""Recorre completas las familias de los JSON de datos/fichas/, en celular y PC.

Para cada familia: ficha, ejercicio "elegir" (con fallos a propósito) y preguntas.
Uso: python pruebas/probar_fichas.py URL [archivo.json] [--claro-y-oscuro]
  - Sin archivo, prueba todos los de datos/fichas/.
  - Sin --claro-y-oscuro: celular en claro y PC en oscuro. Con él: los dos tamaños en los dos modos.
Mejor en la versión compilada: npm run build && npm run preview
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

from comun import abrir_temas

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
URL = ARGS[0] if ARGS else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(p, encoding='utf-8'))
TODOS = {p.name: leer(p) for p in sorted((RAIZ / 'datos/fichas').glob('*.json'))}
PROBAR = [ARGS[1]] if len(ARGS) > 1 else list(TODOS)
FICHAS = [f for a in PROBAR for f in TODOS[a]['familias']]
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
LISTA = leer(RAIZ / 'datos/familias.json')
TEMA = {f['familia']: f['tema'] for f in LISTA}
# Familias de la app: las de todos los JSON y las escritas en .ts
EN_APP = {f['nombre'] for a in TODOS.values() for f in a['familias']} | {'Límites de velocidad', 'Ciclistas, peatones y escolares'}
TEMAS = list(dict.fromkeys(f['tema'] for f in LISTA if f['familia'] in EN_APP))
PREG = lambda nombre: len([n for n in Q.values() if n['familia'] == nombre])
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
CAPTURAS = tempfile.mkdtemp()
IMAGEN_LISTA = 'i => i.complete && i.naturalWidth > 0'
LISTO = '[data-alt]:enabled, h2:has-text("Acertaste")'


def es_ancha(n):
    w, h = Image.open(RAIZ / f'app/public/img/{n:03d}.png').size
    return w / h > 1.4


TAMANOS = ([(390, 844, 'light', 'celular-claro'), (390, 844, 'dark', 'celular-oscuro'),
            (1280, 800, 'light', 'pc-claro'), (1280, 800, 'dark', 'pc-oscuro')]
           if '--claro-y-oscuro' in sys.argv else [(390, 844, 'light', 'celular'), (1280, 800, 'dark', 'pc')])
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

        # Inicio: los temas en el orden de familias.json, con todas las familias
        abrir_temas(pag)
        temas = pag.locator('[data-tema]').evaluate_all('e => e.map(s => s.dataset.tema)')
        assert temas == TEMAS, temas
        assert pag.locator('[data-familia]').count() == len(EN_APP)
        del_tema = lambda t: [n for n in EN_APP if TEMA[n] == t]
        cuantas = lambda t: f'{len(del_tema(t))} familia{"s" if len(del_tema(t)) > 1 else ""}'
        for t in {TEMA[f['nombre']] for f in FICHAS}:
            texto = pag.locator(f'[data-tema="{t}"] [data-estado-tema]').inner_text()
            assert texto == f'{cuantas(t)} · {sum(map(PREG, del_tema(t)))} preguntas, sin empezar', texto
        revisar('0-inicio')
        falladas_tema = Counter()

        for f in FICHAS:
            fid = f['id']
            abrir_temas(pag)
            pag.click(f'[data-familia="{fid}"]')
            pag.wait_for_selector(f'h2:text-is("{f["nombre"]}")')

            # ---------- Ficha ----------
            grupos = f['ficha']['grupos']
            assert pag.locator('section[data-id]').count() == len(grupos), fid
            revisar(f'{fid}-1-ficha')
            vacios = {g['id'] for g in grupos if not g.get('senales')}
            for g in grupos:
                seccion = pag.locator(f'section[data-id="{g["id"]}"]')
                assert g['titulo'] in seccion.inner_text() and g['idea'] in seccion.inner_text(), (fid, g['id'])
                # Sin señales: solo título e idea, sin una cuadrícula vacía
                assert seccion.locator(':scope > div').count() == (1 if g['id'] in vacios else 2), (fid, g['id'])
                for s in g.get('senales', []):
                    tarjeta = pag.locator(f'section[data-id="{g["id"]}"] [data-id="{s["id"]}"]')
                    texto = tarjeta.inner_text()
                    assert s['dibujo'] in texto and s['significa'] in texto, (fid, s['id'])
                    assert ('ojo' not in s) or s['ojo'] in texto, (fid, s['id'])
                    if 'ilus' in s:
                        img = tarjeta.locator('img')
                        assert s['ilus'] in img.get_attribute('src'), (fid, s['id'])
                        caja = img.bounding_box()
                        assert min(caja['width'], caja['height']) >= 120, (fid, s['id'], 'dibujo chico', caja)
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
                if 'ilus' in el:
                    assert el['ilus'] in pag.get_attribute('[data-elemento] img', 'src'), (fid, i)
                elif 'texto' in el:
                    assert pag.inner_text('[data-elemento]') == el['texto'], (fid, i)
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
                # No avanza solo: la correcta en verde, "Correcto" y "Siguiente"
                pag.wait_for_selector('[data-siguiente]')
                assert pag.inner_text('[data-opcion][data-correcta]') == el['correcta'], (fid, i)
                msj = pag.inner_text('[data-mensaje]')
                assert msj == ('Correcto. Esta vuelve al final.' if fallar else 'Correcto'), (fid, msj)
                titulo_esperado = el.get('pregunta', f['ejercicio']['pregunta'])
                assert pag.inner_text('h2') == titulo_esperado, (fid, i, pag.inner_text('h2'))
                assert int(pag.get_attribute('[data-elemento]', 'data-elemento')) == i
                pag.click('[data-siguiente]')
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
            total = PREG(f['nombre'])
            # Falla la primera y las que resaltan un grupo sin señales
            a_fallar = {int(n) for n, r in f['resaltar'].items() if vacios & set(r)}
            falladas, primera_pregunta = set(), True
            while pag.locator('[data-alt]').count():
                n = int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))
                k = CLAVE[n]
                fallar = n not in falladas and (primera_pregunta or n in a_fallar)
                primera_pregunta = False
                if fallar:
                    falladas.add(n)
                    pag.click(f'[data-alt="{0 if k else 1}"]')
                    pag.wait_for_selector('#siguiente')
                    caja = pag.locator('[aria-live] > div').inner_text()
                    assert 'No es esa' in caja and f['explicaciones'][str(n)] in caja, (fid, n)
                    marcadas = pag.locator('.bg-resaltado[data-id]').evaluate_all('e => e.map(x => x.dataset.id)')
                    assert sorted(marcadas) == sorted(f['resaltar'][str(n)]), (fid, n, marcadas)
                    for v in vacios & set(marcadas):
                        assert pag.locator(f'section.bg-resaltado[data-id="{v}"]').bounding_box()['height'] > 20
                    revisar(f'{fid}-4-fallo-{n}')
                else:
                    pag.click(f'[data-alt="{k}"]')
                    pag.wait_for_selector('#siguiente')
                    caja = pag.locator('[aria-live] > div').inner_text()
                    assert 'Correcto' in caja and f['explicaciones'][str(n)] in caja, (fid, n)
                pag.click('#siguiente')
                pag.wait_for_selector(LISTO)
            assert pag.inner_text('h2') == f'Acertaste {total - len(falladas)} de {total} a la primera', pag.inner_text('h2')
            falladas_tema[TEMA[f['nombre']]] += len(falladas)
            print(nombre, fid, f'ejercicio: {turnos} turnos, {fallos} fallos | preguntas: {total}, falladas: {sorted(falladas)}')
            pag.click('#familias')
            pag.wait_for_selector('[data-familia]')

        # Inicio con avance: el tema suma sus familias
        for t, malas in falladas_tema.items():
            jugadas = sum(PREG(f['nombre']) for f in FICHAS if TEMA[f['nombre']] == t)
            texto = pag.locator(f'[data-tema="{t}"] [data-estado-tema]').inner_text()
            esperado = f'{cuantas(t)} · {sum(map(PREG, del_tema(t)))} preguntas · {jugadas - malas} aprendidas · {malas} por repasar'
            assert texto == esperado, (texto, esperado)
        revisar('5-inicio-con-avance')

        assert max(d for _, d in desborde) <= 0, ('desborde horizontal', [x for x in desborde if x[1] > 0])
        assert not errores, errores
        assert not faltan, ('archivos que no cargan', faltan)
        print(nombre, f'{ancho}x{alto}', modo, f'OK: {len(FICHAS)} familias, sin errores, sin desborde, sin archivos faltantes')
    nav.close()

# La opción correcta viene primera en el JSON: en la app debe salir en distintas posiciones.
assert len(posiciones) >= 3 and posiciones[0] < sum(posiciones.values()) * 0.6, posiciones
print('Posición de la respuesta correcta en el ejercicio:', dict(sorted(posiciones.items())))
print('Capturas en', CAPTURAS)
