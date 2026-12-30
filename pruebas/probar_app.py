"""Recorre la app con un navegador automático, en tamaño celular y PC.

Uso: python pruebas/probar_app.py URL
  Desarrollo:  cd app && npm run dev       ->  python pruebas/probar_app.py http://localhost:5173/
  Compilada:   cd app && npm run build && npm run preview  ->  ... http://localhost:4173/
"""
import json
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from comun import abrir_temas

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:5173/'
RAIZ = Path(__file__).resolve().parents[1]
Q = {p['n']: p for p in json.load(open(RAIZ / 'datos/preguntas.json', encoding='utf-8'))}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
FALLAR = {54, 55, 121, 125}  # se responden mal a propósito la primera vez
CAPTURAS = tempfile.mkdtemp()
IMAGEN_LISTA = 'i => i.complete && i.naturalWidth > 0'

TAMANOS = [(390, 844, 'light', 'celular'), (1280, 800, 'dark', 'pc')]

with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, modo, nombre in TAMANOS:
        pag = nav.new_page(viewport={'width': ancho, 'height': alto}, color_scheme=modo)
        errores, faltan = [], []
        pag.on('pageerror', lambda e: errores.append(str(e)))
        pag.on('console', lambda m: m.type == 'error' and errores.append(m.text))
        pag.on('response', lambda r: r.status >= 400 and faltan.append(r.url))
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        pag.reload()
        foto = lambda n: pag.screenshot(path=f'{CAPTURAS}/{nombre}-{n}.png', full_page=True)
        desborde = []

        def revisar(n):
            pag.wait_for_load_state('networkidle')
            desborde.append((n, pag.evaluate('document.documentElement.scrollWidth - innerWidth')))
            texto = pag.inner_text('body').lower()
            assert 'manejar' not in texto and 'norma' not in texto, ('la app es solo para el examen', n)
            # Una imagen recién puesta puede tener complete = true y naturalWidth = 0:
            # se espera a que todas cumplan las dos cosas.
            try:
                pag.wait_for_function(f'[...document.images].every({IMAGEN_LISTA})', timeout=10000)
            except PlaywrightTimeoutError:
                faltan = pag.evaluate(f'[...document.images].filter(i => !({IMAGEN_LISTA})(i))'
                                      '.map(i => `${i.src} (complete=${i.complete}, naturalWidth=${i.naturalWidth})`)')
                raise AssertionError(f'Imágenes sin cargar en {n} tras 10 s: {faltan}') from None
            foto(n)

        revisar('0-inicio')
        assert 'sin empezar' in pag.inner_text('main')
        for fam in ('velocidad', 'ciclistas'):
            abrir_temas(pag)
            pag.click(f'[data-familia={fam}]')
            assert pag.url.endswith(f'#/{fam}/ficha')
            revisar(f'{fam}-1-ficha')
            if fam == 'velocidad':
                # Un solo valor por vía, el disco a la izquierda y sin encabezado
                filas = pag.locator('li[data-id]')
                assert filas.count() == 7 and 'Examen' not in pag.inner_text('main')
                discos = [filas.nth(i).locator('.disco').all_inner_texts() for i in range(5)]
                assert discos == [['30'], ['40'], ['60'], ['80'], ['100']], discos
                primero = pag.evaluate("[...document.querySelector('li[data-id=cal]').children].map(e => e.className.includes('disco'))")
                assert primero == [True, False], primero
            pag.click('text=Ya la vi, a comparar')
            if fam == 'velocidad':
                pag.wait_for_selector('h2:text-is("¿Qué límite le toca?")')

            # Comparar: prueba casillas en orden hasta ubicar todo (incluye errores).
            boton = '[data-valor]' if fam == 'velocidad' else '[data-casilla]'
            intentos = 0
            while not pag.locator('[data-go=preguntas]').count():
                if pag.locator('[data-siguiente]').count():  # acertó: "Correcto" y "Siguiente"
                    assert 'Correcto' in pag.inner_text('[data-mensaje]')
                    pag.click('[data-siguiente]')
                    continue
                b = pag.locator(f'{boton}:enabled')
                if not b.count():  # el final todavía se está dibujando
                    pag.wait_for_timeout(50)
                    continue
                b.nth(intentos % b.count()).click()
                intentos += 1
                if intentos == 3:
                    revisar(f'{fam}-2-comparar')
                assert intentos < 300
            assert 'error' in pag.inner_text('main')
            revisar(f'{fam}-3-comparar-fin')
            pag.click('[data-go=preguntas]')
            listo = '[data-alt]:enabled, h2:has-text("Acertaste")'
            pag.wait_for_selector(listo)

            vistas, fallos_hechos = 0, set()
            while pag.locator('[data-alt]').count():
                n = int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))
                vistas += 1
                textos = [re.sub(r'^[A-D]\s*', '', t) for t in pag.locator('[data-alt]').all_inner_texts()]
                # "Todas…" y "Ninguna…" al final
                fin = [i for i, t in enumerate(textos) if re.match(r'(Todas|Ninguna)', t)]
                assert fin == list(range(len(textos) - len(fin), len(textos))), (n, textos)
                k = CLAVE[n]
                if n in FALLAR and n not in fallos_hechos:
                    fallos_hechos.add(n)
                    mala = 0 if k else 1
                    pag.click(f'[data-alt="{mala}"]')
                    texto = pag.inner_text('main')
                    assert 'No es esa' in texto and 'La familia completa' in texto and 'La volverás a ver' in texto
                    assert pag.locator('.bg-resaltado').count() >= 1, n
                    revisar(f'{fam}-4-fallo-{n}')
                else:
                    # Responde con el teclado: la letra que se muestra junto a la clave
                    orden = pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)')
                    pag.keyboard.press('abcd'[orden.index(k)])
                    assert 'Correcto' in pag.inner_text('main'), n
                assert pag.evaluate('document.activeElement.id') == 'siguiente'
                pag.click('#siguiente')
                pag.wait_for_selector(listo)
                assert vistas < 40
            titulo = pag.inner_text('h2')
            total = len([1 for x in Q.values() if x['familia'] == ('Límites de velocidad' if fam == 'velocidad' else 'Ciclistas, peatones y escolares')])
            esperadas = len(fallos_hechos)
            assert titulo == f'Acertaste {total - esperadas} de {total} a la primera', titulo
            assert vistas == total + esperadas, (vistas, total, esperadas)
            revisar(f'{fam}-5-resultado')
            print(nombre, fam, 'preguntas vistas:', vistas, '|', titulo)
            pag.click('#familias')
            pag.wait_for_selector('[data-familia]')

        # Lo guardado
        guardado = pag.evaluate("JSON.parse(localStorage.getItem('balotario-a1-avance'))")
        assert guardado['version'] == 2
        assert guardado['rondas'] == {}, 'las rondas terminadas se borran'
        assert set(guardado['ejercicios']) == {'velocidad', 'ciclistas'}
        assert len(guardado['preguntas']) == 18
        p54 = guardado['preguntas']['54']
        assert p54['aciertos'] == 1 and p54['fallos'] == 1 and p54['diasBien'] == 0 and p54['ultima'][:2] == '20', p54
        assert guardado['preguntas']['56'] == {**guardado['preguntas']['56'], 'aciertos': 1, 'fallos': 0, 'diasBien': 1}
        # Un solo día: nada está dominado todavía (más casos en probar_dias.py)
        abrir_temas(pag)
        estados = [pag.locator(f'[data-familia={f}] [data-estado]').inner_text() for f in ('velocidad', 'ciclistas')]
        assert estados == ['9 preguntas\n7 aprendidas: repásalas mañana · 2 por repasar'] * 2, estados
        revisar('6-inicio-con-avance')

        # El botón "atrás" del navegador
        abrir_temas(pag)
        pag.click('[data-familia=ciclistas]')
        pag.click('text=Ya la vi, a comparar')
        pag.go_back()
        pag.wait_for_selector('text=Ya la vi, a comparar')
        assert pag.url.endswith('#/ciclistas/ficha')
        pag.go_back()
        pag.wait_for_selector('[data-familia]')
        assert 'Aprende la regla completa' in pag.inner_text('main')

        assert max(d for _, d in desborde) <= 0, ('desborde horizontal', desborde)
        assert not errores, errores
        assert not faltan, ('archivos que no cargan', faltan)
        print(nombre, f'{ancho}x{alto}', modo, 'OK: sin errores, sin desborde, sin archivos faltantes')
    nav.close()

print('Capturas en', CAPTURAS)
