"""Prueba los temas del inicio: cuál se abre, cómo se ven cerrados y el teclado.

- Al abrir o recargar la app se abre el primer tema con preguntas por repasar;
  si no hay, el primero con aprendidas; si tampoco, el primero sin terminar.
- Al volver de una familia se abre el tema de esa familia, a su altura.

Uso: python pruebas/probar_inicio.py URL   (mejor la versión compilada)
"""
import json
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from comun import abrir_temas

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
CLAVE = 'balotario-a1-avance'
Q = json.load(open(RAIZ / 'datos/preguntas.json', encoding='utf-8'))
CAPTURAS = tempfile.mkdtemp()


def poner(pag, dias_por_pregunta):
    """Guarda un avance con `diasBien` por pregunta y recarga la app."""
    avance = {'version': 2, 'ejercicios': {}, 'rondas': {}, 'preguntas': {
        str(n): {'aciertos': 1, 'fallos': 0, 'ultima': '2026-12-01T15:00:00.000Z', 'diasBien': d}
        for n, d in dias_por_pregunta.items()}}
    pag.evaluate('([k, v]) => localStorage.setItem(k, JSON.stringify(v))', [CLAVE, avance])
    pag.goto(URL)
    pag.reload()
    pag.wait_for_selector('section[data-tema]')


def abiertos(pag):
    return pag.locator('section[data-tema][data-abierto]').evaluate_all('e => e.map(s => s.dataset.tema)')


def revisar_cerrados(pag):
    """Cerrado, un tema muestra su nombre, su avance y su barra, pero no sus familias."""
    for s in pag.locator('section[data-tema]:not([data-abierto])').all():
        tema = s.get_attribute('data-tema')
        assert s.locator('h2 button').inner_text().strip() == tema, tema
        assert s.locator('h2 button').get_attribute('aria-expanded') == 'false', tema
        assert s.locator('[data-estado-tema]').is_visible(), tema
        assert s.locator('[role=progressbar]').is_visible(), tema
        assert not s.locator('[data-familia]').count(), tema


with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, nombre in ((390, 844, 'celular'), (1280, 800, 'pc')):
        pag = nav.new_page(viewport={'width': ancho, 'height': alto})
        errores = []
        pag.on('pageerror', lambda e: errores.append(str(e)))
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        pag.reload()

        # Temas y sus preguntas, leídos de la app
        abrir_temas(pag)
        TEMAS = pag.locator('section[data-tema]').evaluate_all('e => e.map(s => s.dataset.tema)')
        assert len(TEMAS) >= 5, TEMAS
        # Toda la app: las 39 familias y las 200 preguntas, cada una en una sola familia
        LISTA = json.load(open(RAIZ / 'datos/familias.json', encoding='utf-8'))
        assert pag.locator('[data-familia]').count() == len(LISTA)
        totales = [int(t.split(' · ')[1].split()[0]) for t in pag.locator('[data-estado-tema]').all_inner_texts()]
        assert sum(totales) == len(Q) == 200, totales
        pie = pag.inner_text('footer')
        assert 'Las 200 preguntas del balotario A-I' in pie and 'no es una página del MTC' in pie, pie
        nombre_de = dict(zip(
            pag.locator('[data-familia]').evaluate_all('e => e.map(b => b.dataset.familia)'),
            pag.locator('[data-familia] > span:nth-child(2) > span:first-child').all_inner_texts()))
        familias_de = {t: pag.locator(f'section[data-tema="{t}"] [data-familia]').evaluate_all(
            'e => e.map(b => b.dataset.familia)') for t in TEMAS}
        preguntas_de = {t: [q['n'] for q in Q if q['familia'] in {nombre_de[f] for f in fs}]
                        for t, fs in familias_de.items()}
        todas = lambda d: {n: d for t in TEMAS for n in preguntas_de[t]}

        casos = [
            ('sin avance: el primero sin terminar', {}, TEMAS[0]),
            ('aprendida en el 4.º tema', {preguntas_de[TEMAS[3]][0]: 1}, TEMAS[3]),
            ('por repasar en el 5.º gana a aprendida en el 4.º',
             {preguntas_de[TEMAS[3]][0]: 1, preguntas_de[TEMAS[4]][0]: 0}, TEMAS[4]),
            ('el 1.º, todo dominado: el siguiente sin terminar',
             {n: 2 for n in preguntas_de[TEMAS[0]]}, TEMAS[1]),
            ('todo dominado: el primero', todas(2), TEMAS[0]),
        ]
        for que, dias, esperado in casos:
            poner(pag, dias)
            assert abiertos(pag) == [esperado], (que, abiertos(pag), esperado)
            revisar_cerrados(pag)
            print(nombre, 'OK', que, '->', esperado)
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-1-todo-dominado.png', full_page=True)

        # Al volver de una familia: su tema abierto, a su altura y con el foco en ella
        poner(pag, {preguntas_de[TEMAS[3]][0]: 1, preguntas_de[TEMAS[4]][0]: 0})
        tema, fid = TEMAS[2], familias_de[TEMAS[2]][-1]
        pag.click(f'section[data-tema="{tema}"] h2 button')
        pag.click(f'[data-familia="{fid}"]')
        pag.wait_for_selector('#familias')
        for volver in ('botón Familias', 'atrás del navegador'):
            pag.click('#familias') if volver == 'botón Familias' else pag.go_back()
            pag.wait_for_selector(f'[data-familia="{fid}"]')
            assert abiertos(pag) == [tema], (volver, abiertos(pag))
            caja = pag.locator(f'[data-familia="{fid}"]').bounding_box()
            assert 0 <= caja['y'] and caja['y'] + caja['height'] <= alto, (volver, caja)
            if pag.evaluate('document.documentElement.scrollHeight') > alto + 200:
                assert pag.evaluate('scrollY') > 0, (volver, 'no bajó')
            assert pag.evaluate('document.activeElement.dataset.familia') == fid, volver
            pag.screenshot(path=f'{CAPTURAS}/{nombre}-2-al-volver.png')
            print(nombre, 'OK al volver con', volver, '->', tema, 'abierto y a la altura de', fid)
            if volver == 'botón Familias':
                pag.click(f'[data-familia="{fid}"]')
                pag.wait_for_selector('#familias')

        # Al recargar, vuelve a mandar la regla
        pag.reload()
        pag.wait_for_selector('section[data-tema]')
        assert abiertos(pag) == [TEMAS[4]], abiertos(pag)
        assert pag.evaluate('scrollY') == 0
        print(nombre, 'OK al recargar vuelve la regla ->', TEMAS[4])

        # Teclado: Tab llega al botón del tema; Enter y Espacio lo abren y cierran
        boton = pag.locator(f'section[data-tema="{TEMAS[0]}"] h2 button')
        pag.locator('body').focus()
        for _ in range(30):
            pag.keyboard.press('Tab')
            if pag.evaluate('document.activeElement.closest("section")?.dataset.tema') == TEMAS[0]:
                break
        assert boton.evaluate('b => b === document.activeElement'), 'Tab no llega al tema'
        pag.keyboard.press('Enter')
        assert boton.get_attribute('aria-expanded') == 'true' and TEMAS[0] in abiertos(pag)
        pag.keyboard.press('Tab')
        primera = familias_de[TEMAS[0]][0]
        assert pag.evaluate('document.activeElement.dataset.familia') == primera, 'Tab no entra a sus familias'
        pag.keyboard.press('Shift+Tab')
        pag.keyboard.press(' ')
        assert boton.get_attribute('aria-expanded') == 'false' and TEMAS[0] not in abiertos(pag)
        pag.keyboard.press(' ')
        pag.keyboard.press('Tab')
        pag.keyboard.press('Enter')
        pag.wait_for_url(f'**#/{primera}/ficha')
        print(nombre, 'OK teclado: Tab, Enter y Espacio abren y cierran; Enter abre la familia')

        assert not errores, errores
        pag.close()
    nav.close()
print('Todo bien. Capturas en', CAPTURAS)
