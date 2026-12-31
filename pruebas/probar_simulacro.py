"""Prueba el simulacro: 40 preguntas, 40 minutos, 35 para aprobar, sin ayudas.

Revisa: reglas y modos; 40 sin repetir; como el examen real, no se avanza sin
responder ni se vuelve atrás (tampoco con el teclado) y "Entregar" solo aparece
en la 40 ya respondida; 35 aprueba y 34 no; el orden del resultado; "Hacer otro
simulacro" lleva a las reglas con el último modo marcado; el modo equilibrado;
un intento antiguo con saltadas; ninguna ayuda visible; recarga; tiempo agotado
con la app abierta (en otra pantalla) y cerrada, con las que faltan como error;
abandonar; la regla de la primera respuesta del día; una sola anotación (con y
sin navigator.locks); sin guardar; y que rondas y simulacros nuevos se mezclan
de nuevo, con "Todas/Ninguna" siempre al final.

Uso: python pruebas/probar_simulacro.py URL   (mejor la versión compilada)
"""
import json
import math
import re
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(p, encoding='utf-8'))
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
VA_AL_FINAL = re.compile(r'^(Todas|Ninguna)', re.I)


def alternativa(n, i):
    """Texto de la alternativa como lo muestra la app (datos/preguntas.ts): sin la letra y con las mismas limpiezas."""
    t = re.sub(r'^[a-d]\)\s*', '', Q[n]['alts'][i])
    return re.sub(r'(\d)km', r'\1 km', re.sub(r'\s+,', ',', t))


LISTA = leer(RAIZ / 'datos/familias.json')
TEMAS = {f['tema'] for f in LISTA}
TEMA_DE = {f['familia']: f['tema'] for f in LISTA}
EXPLICA = {int(n): t for a in (RAIZ / 'datos/fichas').glob('*.json') for f in leer(a)['familias']
           for n, t in f['explicaciones'].items()}
SIM, AV = 'balotario-a1-simulacro', 'balotario-a1-avance'
LIMA = timezone(timedelta(hours=-5))
CAPTURAS = tempfile.mkdtemp()
MIN = 60 * 1000


def proporcion_ok(preguntas):
    """Cada tema y cada familia, con su tamaño ÷ 5 redondeado hacia abajo o hacia arriba."""
    for clave in (lambda n: TEMA_DE[Q[n]['familia']], lambda n: Q[n]['familia']):
        total = Counter(clave(n) for n in Q)
        salio = Counter(clave(n) for n in preguntas)
        for g, s in total.items():
            if salio[g] not in (math.floor(s / 5), math.ceil(s / 5)):
                return False, (g, s, salio[g])
    return True, None


def guardado(pag, clave):
    return pag.evaluate('k => JSON.parse(localStorage.getItem(k))', clave)


def intento(pag):
    return (guardado(pag, SIM) or {}).get('intento')


def empezar(pag, modo=None):
    pag.goto(URL + '#/simulacro')
    pag.wait_for_selector('[data-empezar]')
    if modo:
        pag.check(f'[data-modo="{modo}"] input')
    pag.click('[data-empezar]')
    pag.wait_for_selector('[data-pregunta]')


def actual(pag):
    return int(pag.get_attribute('[data-pregunta]', 'data-pregunta'))


def numero(pag):
    return int(re.search(r'Pregunta (\d+) de 40', pag.inner_text('[data-numero]')).group(1))


def responder(pag, bien):
    n = actual(pag)
    k = CLAVE[n]
    pag.click(f'[data-alt="{k if bien else (0 if k else 1)}"]')
    pag.wait_for_function(f'JSON.parse(localStorage.getItem("{SIM}")).intento.respuestas["{n}"] !== undefined')
    return n


def siguiente(pag):
    k = numero(pag)
    pag.click('[data-siguiente]')
    pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k + 1} de 40")')


def jugar(pag, bien, mal):
    """Desde la pregunta actual hasta la 40: las primeras `bien` correctas y el resto mal. Una a la vez."""
    hechas = []
    while True:
        k = numero(pag)
        assert not pag.locator('[data-entregar]').count() or k == 40, 'Entregar solo en la 40'
        hechas.append(responder(pag, len(hechas) < bien))
        if k == 40:
            break
        siguiente(pag)
    assert len(hechas) == bien + mal, (len(hechas), bien, mal)
    return hechas


CONFIRMAR_ENTREGA = '¿Seguro que quieres entregar? Después no podrás cambiar tus respuestas.'


def entregar(pag):
    pag.click('[data-entregar]')
    c = '[data-confirmar="entregar"]'
    assert pag.inner_text(f'{c} p') == CONFIRMAR_ENTREGA, pag.inner_text(f'{c} p')
    assert 'sin responder' not in pag.inner_text(c), 'en la 40 ya no puede faltar ninguna'
    assert pag.inner_text(f'{c} [data-si]') == 'Sí, entregar'
    assert pag.inner_text(f'{c} [data-no]') == 'No, volver a la pregunta 40'
    pag.click('[data-confirmar="entregar"] [data-si]')
    pag.wait_for_selector('[data-veredicto]')


def total_anotado(pag):
    a = guardado(pag, AV) or {'preguntas': {}}
    return sum(p['aciertos'] + p['fallos'] for p in a['preguntas'].values())


def sin_ayudas(pag):
    """Durante el intento no se ve si acertó, ni explicación, ficha, tema o familia."""
    main = pag.inner_text('main')
    assert not [t for t in TEMAS if t in main], [t for t in TEMAS if t in main]
    vistas = [n for n in intento(pag)['preguntas'] if n in EXPLICA and EXPLICA[n] in main]
    assert not vistas, ('explicación visible', vistas)
    for sel in ('[data-familia]', 'section[data-id]', '.bg-ok', '.text-ok-texto', 'nav >> text=Comparar'):
        assert not pag.locator(sel).count(), sel
    for palabra in ('Correcto', 'No es esa', 'Ver la ficha'):
        assert palabra not in main, palabra


def avance_visto(pag):
    """Lo que muestra el avance: barra, texto "N de 40 respondidas" y celdas marcadas."""
    # La barra: el indicador se corre translateX(-(100 - valor)%)
    estilo = pag.get_attribute('main [data-slot=progress-indicator]', 'style')
    barra = 100 - float(re.search(r'translateX\(-([\d.]+)%\)', estilo).group(1))
    texto = int(re.match(r'(\d+) de 40 respondidas', pag.inner_text('[data-respondidas]')).group(1))
    celdas = pag.locator('[data-celda][data-respondida]').evaluate_all('e => e.map(c => +c.dataset.celda)')
    assert celdas == list(range(1, texto + 1)), ('las marcadas son las ya pasadas', celdas, texto)
    assert round(barra * 40 / 100) == texto, (barra, texto)
    return texto


def quieto(pag, k, que):
    """Sigue en la pregunta k."""
    pag.wait_for_timeout(150)
    assert numero(pag) == k and intento(pag)['pos'] == k - 1, (que, numero(pag), intento(pag)['pos'])


def todas_al_final(orden, n):
    """"Todas…" y "Ninguna…" al final del orden mostrado."""
    textos = [alternativa(n, i) for i in orden]
    fin = [j for j, t in enumerate(textos) if VA_AL_FINAL.match(t)]
    return fin == list(range(len(textos) - len(fin), len(textos)))


# setItem falla mientras dure fallar(true). La marca vive en sessionStorage: sigue al recargar.
FALLAR = """{
  const original = Storage.prototype.setItem
  window.fallar = (si) => original.call(sessionStorage, 'fallar', si ? '1' : '')
  Storage.prototype.setItem = function (...a) {
    if (this === localStorage && sessionStorage.getItem('fallar')) throw new DOMException('Lleno', 'QuotaExceededError')
    return original.apply(this, a)
  }
}"""


def sembrar(pag, avance, simulacro):
    pag.evaluate('([a, ka, s, ks]) => { localStorage.setItem(ka, JSON.stringify(a)); localStorage.setItem(ks, JSON.stringify(s)) }',
                 [avance, AV, simulacro, SIM])
    pag.reload()


def lima(*fecha):
    return datetime(*fecha, tzinfo=LIMA)


with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, nombre in ((390, 844, 'celular'), (1280, 800, 'pc')):
        nuevo = lambda **kw: nav.new_context(viewport={'width': ancho, 'height': alto}, timezone_id='America/Lima', **kw)
        errores = []

        def pagina(ctx):
            pag = ctx.new_page()
            pag.on('pageerror', lambda e: errores.append(str(e)))
            return pag

        # ---------- 1. Reglas y modos, 40 sin repetir, sin ayudas, recarga ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        pag.reload()
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert pag.locator('[data-simulacro-inicio]').bounding_box()['y'] < pag.locator('section[data-tema]').first.bounding_box()['y']
        assert 'al azar' not in pag.inner_text('[data-simulacro-inicio]'), 'hay dos modos: el inicio no dice "al azar"'
        pag.click('[data-ir-simulacro]')
        reglas = pag.inner_text('[data-reglas]')
        for texto in ('40 preguntas', '40 minutos', '35', 'No puedes volver atrás ni pasar sin responder',
                      'cambiar tu respuesta hasta pulsar "Siguiente"', 'En la 40, "Entregar"',
                      'sigues en la misma pregunta', 'las que falten cuentan como error'):
            assert texto in reglas, (texto, reglas)
        modos = pag.locator('[data-modo]').all_inner_texts()
        assert len(modos) == 2 and modos[0].startswith('Al azar\n') and modos[1].startswith('Equilibrado\n'), modos
        assert all(len(m.split('\n')[1]) > 20 for m in modos), 'cada modo con su frase'
        assert pag.is_checked('[data-modo="azar"] input'), 'sin intentos, queda marcado "Al azar"'
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-0-reglas.png', full_page=True)
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-pregunta]')
        i = intento(pag)
        assert len(i['preguntas']) == 40 == len(set(i['preguntas'])), i['preguntas']
        assert set(i['preguntas']) <= set(Q) and i['modo'] == 'azar'
        assert i['fin'] - i['inicio'] == 40 * MIN
        sin_ayudas(pag)
        # Sin "Anterior", y la cuadrícula solo informa: no tiene botones
        assert not pag.locator('[data-anterior]').count() and 'Anterior' not in pag.inner_text('main')
        assert not pag.locator('[data-avance] button, [data-avance] a, [data-celda] button').count()
        assert pag.inner_text('[data-avance] h3') == 'Tu avance en el simulacro'
        assert avance_visto(pag) == 0, 'en la 1 empieza en 0'
        responder(pag, False)  # elegir una mala tampoco muestra nada
        sin_ayudas(pag)
        assert avance_visto(pag) == 0, 'elegir no avanza la barra; se guarda igual'
        assert len(intento(pag)['respuestas']) == 1
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-1-pregunta.png', full_page=True)

        # Recarga: misma pregunta, mismas respuestas y mismo orden
        for k in range(6):
            siguiente(pag)
            assert avance_visto(pag) == k + 1, 'avanza al pulsar "Siguiente"'
            responder(pag, True)
            assert avance_visto(pag) == k + 1
        orden = pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)')
        antes = intento(pag)
        pag.reload()
        pag.wait_for_selector('[data-pregunta]')
        assert pag.inner_text('[data-numero]') == 'Pregunta 7 de 40'
        assert pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)') == orden
        assert intento(pag) == antes
        assert pag.locator('[data-alt][aria-pressed=true]').count() == 1
        assert avance_visto(pag) == 6, 'la 7, elegida sin pulsar "Siguiente": sigue elegida, sin contar en el avance'
        assert str(actual(pag)) in intento(pag)['respuestas']
        # Salir y volver desde el inicio
        pag.click('#familias')
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'En curso' in pag.inner_text('[data-estado-simulacro]')
        assert '6 de 40 respondidas' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 7 de 40")')
        assert total_anotado(pag) == 0, 'durante el intento no se anota nada'
        print(nombre, 'OK reglas y modos, 40 sin repetir, sin ayudas, sin "Anterior", recarga y salir sin perder nada')

        # ---------- 2. Como el examen: ni sin responder, ni atrás; teclado ----------
        pag.locator('main').focus()
        n = actual(pag)
        pag.keyboard.press('b')  # se puede cambiar la respuesta hasta pulsar "Siguiente"
        assert intento(pag)['respuestas'][str(n)] == intento(pag)['orden'][str(n)][1]
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 8 de 40")')
        assert intento(pag)['respuestas'][str(n)] == intento(pag)['orden'][str(n)][1], 'la anterior queda como estaba'
        # Sin responder: "Siguiente" desactivado; ni Enter ni otras teclas avanzan o vuelven
        assert pag.is_disabled('[data-siguiente]')
        pag.click('[data-siguiente]', force=True)
        quieto(pag, 8, 'Siguiente sin responder')
        pag.locator('main').focus()
        for tecla in ('Enter', 'ArrowRight', 'ArrowLeft', 'Backspace', 'PageUp', 'PageDown', 'Escape', 'Tab'):
            pag.keyboard.press(tecla)
            quieto(pag, 8, tecla)
        pag.locator('main').focus()
        # La cuadrícula no lleva a otra pregunta
        pag.click('[data-celda="3"]')
        pag.click('[data-celda="12"]')
        quieto(pag, 8, 'clic en la cuadrícula')
        assert not pag.locator('[data-entregar]').count(), 'Entregar solo en la 40'
        # Con el foco en una alternativa no elegida, Enter solo la elige
        alts = pag.locator('[data-alt]')
        alts.nth(1).focus()
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-alt][aria-pressed=true]')
        quieto(pag, 8, 'Enter en una alternativa no elegida')
        assert pag.is_enabled('[data-siguiente]')
        # En la ya elegida, Enter pasa a la siguiente; mantenido, solo pasa una
        pag.keyboard.down('Enter')
        for _ in range(4):
            pag.wait_for_timeout(40)
            pag.keyboard.down('Enter')
        pag.keyboard.up('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 9 de 40")')
        quieto(pag, 9, 'Enter mantenido pasa una sola')
        assert pag.evaluate('!document.activeElement.matches("[data-alt]")'), 'el foco sale de las alternativas'
        assert str(actual(pag)) not in intento(pag)['respuestas'], 'otro Enter no elige en la pregunta nueva'
        # El botón "atrás" del navegador sale del simulacro, pero al volver sigue en la misma
        pag.keyboard.press('c')
        pag.go_back()
        pag.wait_for_timeout(300)
        pag.goto(URL + '#/simulacro')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 9 de 40")')
        assert intento(pag)['pos'] == 8
        # Hasta la 40, una a la vez
        siguiente(pag)
        jugar(pag, 0, 31)
        assert numero(pag) == 40 and not pag.locator('[data-siguiente]').count()
        # En la 40: sin responder no hay "Entregar"; ahora se responde y aparece
        pag.evaluate(f"""() => {{ const s = JSON.parse(localStorage.getItem('{SIM}'));
            delete s.intento.respuestas[s.intento.preguntas[39]]; localStorage.setItem('{SIM}', JSON.stringify(s)) }}""")
        pag.reload()
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 40 de 40")')
        assert not pag.locator('[data-entregar]').count() and pag.locator('[data-falta-responder]').count()
        pag.locator('main').focus()
        pag.keyboard.press('Enter')
        quieto(pag, 40, 'Enter en la 40 sin responder')
        assert not pag.locator('[data-confirmar]').count()
        # En la 40, con el foco en la elegida, Enter tampoco entrega
        assert avance_visto(pag) == 39
        pag.locator('[data-alt]').first.click()
        pag.wait_for_selector('[data-entregar]')
        assert avance_visto(pag) == 39, 'en la 40 muestra 39 hasta entregar'
        pag.keyboard.press('Enter')
        pag.wait_for_timeout(300)
        assert intento(pag) and not pag.locator('[data-confirmar]').count()
        # Con una confirmación abierta, A, B, C y D no cambian la respuesta, y Enter no confirma
        n = actual(pag)
        pag.keyboard.press('a')
        elegida = intento(pag)['respuestas'][str(n)]
        pag.click('[data-entregar]')
        for tecla in ('b', 'c', 'd', 'Enter'):
            pag.keyboard.press(tecla)
        pag.wait_for_timeout(300)
        assert intento(pag)['respuestas'][str(n)] == elegida
        assert intento(pag) and pag.locator('[data-confirmar="entregar"]').count()
        assert pag.inner_text('[data-confirmar="entregar"] p') == CONFIRMAR_ENTREGA
        pag.click('[data-confirmar="entregar"] [data-no]')  # "No, volver a la pregunta 40"
        assert numero(pag) == 40 and not pag.locator('[data-confirmar]').count() and intento(pag)
        print(nombre, 'OK como el examen: sin responder no avanza, no se vuelve atrás (botones, cuadrícula y teclado), '
              'Entregar solo en la 40 respondida; Enter, Enter mantenido y confirmación')

        # ---------- 3. Abandonar ----------
        pag.click('[data-abandonar]')
        assert pag.inner_text('[data-confirmar="abandonar"] [data-no]') == 'No, seguir con el simulacro'
        pag.click('[data-confirmar="abandonar"] [data-no]')
        assert intento(pag)
        pag.click('[data-abandonar]')
        pag.click('[data-confirmar="abandonar"] [data-si]')
        pag.wait_for_selector('[data-empezar]')
        assert intento(pag) is None and guardado(pag, SIM)['historial'] == []
        assert total_anotado(pag) == 0
        print(nombre, 'OK abandonar, con confirmación, no cuenta')

        # ---------- 4. 35 aprueba; orden del resultado; una sola anotación ----------
        empezar(pag)
        jugar(pag, 35, 5)
        entregar(pag)
        assert pag.inner_text('[data-veredicto]') == 'Aprobado'
        assert pag.inner_text('[data-nota]').startswith('35 de 40'), pag.inner_text('[data-nota]')
        assert re.search(r'Tiempo: \d+:\d\d de 40:00', pag.inner_text('[data-nota]'))
        assert pag.inner_text('[data-modo-resultado]') == 'Modo: Al azar'
        assert pag.locator('[data-repaso]').count() == 5
        temas = [tuple(map(int, re.search(r'(\d+) de (\d+)', t).groups()))
                 for t in pag.locator('[data-tema-resultado]').all_inner_texts()]
        assert sum(t for _, t in temas) == 40 and sum(b for b, _ in temas) == 35, temas
        assert [b / t for b, t in temas] == sorted(b / t for b, t in temas), ('los más flojos primero', temas)
        # Orden: nota, por tema, para repasar, "Tus intentos", "Hacer otro simulacro" y "Ver las familias"
        y = lambda sel: pag.locator(sel).first.bounding_box()['y']
        orden_resultado = ['[data-nota]', '[data-por-tema]', '[data-repaso]', '[data-historial]', '[data-otro]', '[data-ver-familias]']
        ys = [y(s) for s in orden_resultado]
        assert ys == sorted(ys) and len(set(ys)) == len(ys), dict(zip(orden_resultado, ys))
        assert pag.inner_text('[data-otro]') == 'Hacer otro simulacro' and pag.inner_text('[data-ver-familias]') == 'Ver las familias'
        for card in pag.locator('[data-repaso]').all():
            n = int(card.get_attribute('data-repaso'))
            txt = card.inner_text()
            assert 'Tu respuesta:' in txt and alternativa(n, CLAVE[n])[:20] in txt, (n, txt)
            assert n not in EXPLICA or EXPLICA[n] in txt, n
        assert total_anotado(pag) == 40
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-2-aprobado.png', full_page=True)
        pag.reload()
        pag.wait_for_selector('[data-veredicto]')
        otra = pagina(ctx)
        otra.goto(URL + '#/simulacro/resultado')
        otra.wait_for_selector('[data-veredicto]')
        assert total_anotado(pag) == 40 and len(guardado(pag, SIM)['historial']) == 1, 'una sola anotación'
        otra.close()

        # Ver la ficha y volver: el resultado sigue ahí
        primera = pag.locator('[data-repaso] [data-ficha]').first
        fid = primera.get_attribute('data-ficha')
        primera.click()
        pag.wait_for_url(f'**#/{fid}/ficha')
        pag.wait_for_selector('#volver-resultado')
        pag.go_back()
        pag.wait_for_selector('[data-veredicto]')
        pag.locator('[data-repaso] [data-ficha]').first.click()
        pag.click('#volver-resultado')
        pag.wait_for_selector('[data-veredicto]')
        assert pag.locator('[data-repaso]').count() == 5
        print(nombre, 'OK 35 aprueba, resultado en orden, por tema, una sola anotación, ficha y vuelta')

        # ---------- 5. "Hacer otro simulacro" lleva a las reglas; 34 no aprueba ----------
        pag.click('[data-otro]')
        pag.wait_for_selector('[data-empezar]')
        assert intento(pag) is None, 'no empieza de inmediato'
        assert pag.is_checked('[data-modo="azar"] input')
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-pregunta]')
        jugar(pag, 34, 6)
        entregar(pag)
        assert pag.inner_text('[data-veredicto]') == 'No aprobado'
        assert pag.inner_text('[data-nota]').startswith('34 de 40')
        assert pag.locator('[data-repaso]').count() == 6
        assert total_anotado(pag) == 80
        assert pag.locator('[data-intento]').count() == 2
        print(nombre, 'OK "Hacer otro simulacro" lleva a las reglas, sin empezar; 34 no aprueba; historial')

        # ---------- 5b. Equilibrado: proporción, modo en el resultado, el historial y las reglas ----------
        pag.click('[data-otro]')
        pag.wait_for_selector('[data-empezar]')
        pag.check('[data-modo="equilibrado"] input')
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-pregunta]')
        i = intento(pag)
        assert i['modo'] == 'equilibrado' and len(set(i['preguntas'])) == 40
        ok, falla = proporcion_ok(i['preguntas'])
        assert ok, ('proporción', falla)
        jugar(pag, 40, 0)
        entregar(pag)
        assert pag.inner_text('[data-modo-resultado]') == 'Modo: Equilibrado'
        filas = pag.locator('[data-intento]').all_inner_texts()
        assert 'Equilibrado' in filas[0] and all('Al azar' in f for f in filas[1:]), filas
        pag.click('[data-otro]')
        pag.wait_for_selector('[data-empezar]')
        assert pag.is_checked('[data-modo="equilibrado"] input'), 'queda marcado el modo del último intento'
        assert 'Equilibrado' in pag.locator('[data-intento]').first.inner_text()
        pag.goto(URL)
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'Último: aprobado, 40 de 40' in pag.inner_text('[data-estado-simulacro]')
        print(nombre, 'OK equilibrado: proporción por tema y familia, modo en resultado, historial y reglas')

        # ---------- 5c. Intento de la versión anterior: sin modo y con saltadas ----------
        empezar(pag)
        viejo = intento(pag)
        del viejo['modo']
        ns = viejo['preguntas']
        viejo['respuestas'] = {str(ns[k]): CLAVE[ns[k]] for k in (0, 1, 3, 4, 7)}
        viejo['pos'] = 9
        s = guardado(pag, SIM)
        s['intento'] = viejo
        for h in s['historial']:
            h.pop('modo', None)  # historial de antes del modo
        pag.evaluate('([k, v]) => localStorage.setItem(k, JSON.stringify(v))', [SIM, s])
        pag.reload()
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 3 de 40")')
        responder(pag, True)
        siguiente(pag)  # la 4 ya estaba respondida
        assert pag.locator('[data-alt][aria-pressed=true]').count() == 1
        pag.click('[data-abandonar]')
        pag.click('[data-confirmar="abandonar"] [data-si]')
        pag.wait_for_selector('[data-empezar]')
        assert pag.is_checked('[data-modo="azar"] input'), 'sin modo guardado cuenta como "Al azar"'
        assert all('Al azar' in f for f in pag.locator('[data-intento]').all_inner_texts())
        assert len(guardado(pag, SIM)['historial']) == 3 and total_anotado(pag) == 120, 'no pierde el historial ni el avance'
        print(nombre, 'OK intento antiguo con saltadas: sigue en la primera sin responder; sin modo cuenta como "Al azar"')
        ctx.close()

        # ---------- 6. Tiempo: aviso a 5 minutos y 0 en otra pantalla, con la app abierta ----------
        ctx = nuevo()
        pag = pagina(ctx)
        inicio = lima(2027, 3, 10, 10, 0)
        pag.clock.install(time=inicio)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        empezar(pag)
        a = responder(pag, True)
        siguiente(pag)
        b = responder(pag, False)  # elegida, sin pulsar "Siguiente"
        assert avance_visto(pag) == 1
        assert not pag.locator('[data-aviso]').count()
        pag.clock.fast_forward('35:01')
        pag.wait_for_selector('[data-aviso]')
        assert pag.inner_text('[data-tiempo]') in ('4:59', '4:58'), pag.inner_text('[data-tiempo]')
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-3-aviso.png', full_page=True)
        pag.click('#familias')  # a otra pantalla de la app
        pag.wait_for_selector('[data-simulacro-inicio]')
        pag.clock.fast_forward('05:00')
        pag.wait_for_function(f'!JSON.parse(localStorage.getItem("{SIM}")).intento')
        h = guardado(pag, SIM)['historial'][0]
        fin = h['inicio'] + 40 * MIN
        assert h['como'] == 'tiempo' and h['termino'] == fin and h['inicio'] - inicio.timestamp() * 1000 < 5000, h
        g = guardado(pag, AV)['preguntas']
        assert set(g) == {str(a), str(b)}, ('las que faltan no cambian el avance', g.keys())
        assert g[str(a)]['ultima'] == datetime.fromtimestamp(fin / 1000, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        pag.wait_for_selector('[data-estado-simulacro]:has-text("Último")')
        pag.goto(URL + '#/simulacro/resultado')
        pag.wait_for_selector('[data-veredicto]')
        assert pag.inner_text('[data-nota]').startswith('1 de 40')
        assert pag.locator('[data-repaso]').count() == 39
        assert pag.locator('[data-repaso] [data-tuya]:has-text("Sin responder")').count() == 38, 'las que faltan cuentan como error'
        assert 'Tu respuesta:' in pag.inner_text(f'[data-repaso="{b}"] [data-tuya]'), 'la elegida sin "Siguiente" cuenta'
        print(nombre, 'OK aviso a los 5 minutos y entrega en 0 estando en otra pantalla; la elegida sin "Siguiente" cuenta; las que faltan, error')
        ctx.close()

        # ---------- 7. Tiempo agotado con la app cerrada ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.clock.install(time=inicio)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        empezar(pag)
        a = responder(pag, True)
        pag.close()
        pag = pagina(ctx)
        pag.clock.install(time=inicio + timedelta(minutes=55))
        pag.goto(URL)
        pag.wait_for_selector('[data-estado-simulacro]:has-text("Último")')
        h = guardado(pag, SIM)['historial'][0]
        assert h['como'] == 'tiempo' and h['termino'] == h['inicio'] + 40 * MIN and guardado(pag, SIM)['intento'] is None, h
        assert guardado(pag, AV)['preguntas'][str(a)]['ultima'].startswith('2027-03-10T15:40'), 'fecha: el fin del intento'
        pag.goto(URL + '#/simulacro/resultado')
        assert 'Se entregó solo' in pag.inner_text('main') and pag.inner_text('[data-nota]').startswith('1 de 40')
        print(nombre, 'OK con la app cerrada, se entrega al abrirla, con la hora del fin')
        ctx.close()

        # ---------- 8. Regla de la primera respuesta del día ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.clock.install(time=inicio)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        empezar(pag)
        q1, q2, q3, q4 = intento(pag)['preguntas'][:4]
        iso = lambda d: d.astimezone(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        previo = {
            str(q1): {'aciertos': 1, 'fallos': 0, 'ultima': iso(lima(2027, 3, 10, 8, 0)), 'diasBien': 1},  # hoy, antes
            str(q2): {'aciertos': 1, 'fallos': 0, 'ultima': iso(lima(2027, 3, 9, 9, 0)), 'diasBien': 1},   # ayer
            str(q3): {'aciertos': 2, 'fallos': 0, 'ultima': iso(lima(2027, 3, 10, 11, 0)), 'diasBien': 1},  # después del fin
        }
        pag.evaluate('([k, v]) => localStorage.setItem(k, JSON.stringify(v))',
                     [AV, {'version': 2, 'preguntas': previo, 'ejercicios': {}, 'rondas': {}}])
        responder(pag, False); siguiente(pag)  # q1: hoy ya la había acertado: no vuelve a cero
        responder(pag, True); siguiente(pag)   # q2: primera de hoy, acertada: suma un día
        responder(pag, False); siguiente(pag)  # q3: tiene una respuesta posterior al fin
        responder(pag, False); siguiente(pag)  # q4: nueva, primera de hoy, fallada
        jugar(pag, 0, 36)
        pag.clock.fast_forward('10:00')
        entregar(pag)
        g = guardado(pag, AV)['preguntas']
        assert (g[str(q1)]['diasBien'], g[str(q1)]['fallos']) == (1, 1), g[str(q1)]
        assert (g[str(q2)]['diasBien'], g[str(q2)]['aciertos']) == (2, 2), g[str(q2)]
        assert g[str(q3)] == {**previo[str(q3)], 'fallos': 1}, ('posterior al fin: solo suma', g[str(q3)])
        assert (g[str(q4)]['diasBien'], g[str(q4)]['fallos']) == (0, 1), g[str(q4)]
        print(nombre, 'OK primera respuesta del día y respuesta posterior al fin')
        ctx.close()

        # ---------- 9. Una sola anotación con dos pestañas, con candado y sin él ----------
        for candado in (True, False):
            ctx = nuevo()
            if not candado:
                ctx.add_init_script('delete Navigator.prototype.locks')
            a1 = pagina(ctx)
            a1.clock.install(time=inicio)
            a1.goto(URL)
            a1.evaluate('localStorage.clear()')
            assert a1.evaluate('!!navigator.locks') == candado
            empezar(a1)
            if candado:
                for _ in range(3):
                    responder(a1, True)
                    siguiente(a1)
                esperadas, en_pantalla = 3, 'Pregunta 4 de 40'
            else:
                jugar(a1, 40, 0)
                esperadas, en_pantalla = 40, 'Pregunta 40 de 40'
            # La segunda pestaña no escucha el evento storage: queda con la pantalla vieja,
            # el peor caso. Así solo la protege volver a leer lo guardado antes de anotar.
            a2 = pagina(ctx)
            a2.add_init_script("""{ const original = window.addEventListener
                window.addEventListener = function (t, ...r) { if (t !== 'storage') return original.call(this, t, ...r) } }""")
            a2.clock.install(time=inicio)
            a2.goto(URL + '#/simulacro')
            a2.wait_for_selector(f'[data-numero]:text-is("{en_pantalla}")')
            if candado:
                # Las dos llegan a 0 a la vez
                a1.clock.fast_forward('40:01')
                a2.clock.fast_forward('40:01')
                a1.wait_for_function(f'!JSON.parse(localStorage.getItem("{SIM}")).intento')
                a2.wait_for_timeout(1500)
            else:
                # Una entrega a mano; la otra, que sigue mostrando el intento, entrega después
                a1.click('[data-entregar]')
                a1.click('[data-confirmar="entregar"] [data-si]')
                a1.wait_for_selector('[data-veredicto]')
                assert a2.locator('[data-entregar]').count(), 'la segunda pestaña sigue con la pantalla vieja'
                a2.click('[data-entregar]')
                a2.click('[data-confirmar="entregar"] [data-si]')
                a2.wait_for_selector('[data-veredicto]')  # ya no está en curso: muestra el resultado, sin anotar
                # Y si el tiempo de esa pestaña llega a 0, tampoco
                a2.clock.fast_forward('40:01')
                a2.wait_for_timeout(1000)
            assert total_anotado(a1) == esperadas, ('una sola anotación', candado, total_anotado(a1))
            assert len(guardado(a1, SIM)['historial']) == 1, candado
            print(nombre, 'OK una sola anotación con dos pestañas,', 'con' if candado else 'sin', 'navigator.locks')
            ctx.close()

        # ---------- 10. localStorage que no guarda: el intento sigue en memoria ----------
        # Se siembra un avance y un historial (de antes del modo), y después setItem falla siempre.
        ctx = nuevo()
        ctx.add_init_script(FALLAR)
        pag = pagina(ctx)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        avance_previo = {'version': 2, 'preguntas': {'1': {'aciertos': 3, 'fallos': 1, 'ultima': '2027-01-05T15:00:00.000Z', 'diasBien': 1}},
                         'ejercicios': {'velocidad': True}, 'rondas': {}}
        historial_previo = [{'id': 'viejo', 'inicio': 1, 'termino': 600001, 'preguntas': list(Q)[:40],
                             'respuestas': {str(n): CLAVE[n] for n in list(Q)[:36]}, 'como': 'entregado'}]
        sembrar(pag, avance_previo, {'version': 1, 'intento': None, 'historial': historial_previo})
        pag.evaluate('fallar(true)')
        pag.goto(URL + '#/simulacro')
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-sin-guardar]')
        assert 'Este navegador no está guardando. Si cierras la app, pierdes el intento.' in pag.inner_text('[data-sin-guardar]')
        for k in range(1, 4):
            n = actual(pag)
            pag.click(f'[data-alt="{CLAVE[n]}"]')
            pag.wait_for_selector('[data-alt][aria-pressed=true]')
            pag.click('[data-siguiente]')
            pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k + 1} de 40")')
            pag.wait_for_selector(f'[data-celda="{k}"][data-respondida]')
        assert pag.locator('[data-celda][data-respondida]').count() == 3, 'las respuestas siguen en memoria'
        pag.click('#familias')  # salir y volver dentro de la app
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert '3 de 40 respondidas' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 4 de 40")')
        pag.wait_for_selector('[data-sin-guardar]')
        for k in range(4, 41):
            pag.click(f'[data-alt="{1 if CLAVE[actual(pag)] == 0 else 0}"]')  # mal
            pag.wait_for_selector('[data-alt][aria-pressed=true]')
            if k < 40:
                pag.click('[data-siguiente]')
                pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k + 1} de 40")')
        pag.click('[data-entregar]')
        pag.click('[data-confirmar="entregar"] [data-si]')
        pag.wait_for_selector('[data-no-guardado]')
        assert pag.inner_text('[data-nota]').startswith('3 de 40')
        assert 'no queda en tu historial ni contó para tu avance' in pag.inner_text('[data-no-guardado]')
        assert pag.locator('[data-intento]').count() == 1, 'en "Tus intentos" solo está el guardado'
        assert 'Al azar' in pag.inner_text('[data-intento]'), 'el intento de antes del modo cuenta como "Al azar"'
        assert guardado(pag, AV) == avance_previo, 'el avance no cambia'
        assert guardado(pag, SIM)['historial'] == historial_previo and guardado(pag, SIM)['intento'] is None
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-4-no-guardado.png', full_page=True)
        print(nombre, 'OK sin guardar: el intento sigue en memoria, con aviso; al entregar no anota ni pierde nada')
        ctx.close()

        # ---------- 11. Guardar falla al entregar: no se anota; al recargar cuenta una vez ----------
        ctx = nuevo()
        ctx.add_init_script(FALLAR)
        pag = pagina(ctx)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        sembrar(pag, avance_previo, {'version': 1, 'intento': None, 'historial': historial_previo})
        empezar(pag)
        hechas = jugar(pag, 2, 38)
        assert not pag.locator('[data-sin-guardar]').count()
        en_curso = intento(pag)
        pag.evaluate('fallar(true)')
        pag.click('[data-entregar]')
        pag.click('[data-confirmar="entregar"] [data-si]')
        pag.wait_for_selector('[data-no-guardado]')
        assert pag.inner_text('[data-veredicto]') == 'No aprobado' and pag.inner_text('[data-nota]').startswith('2 de 40')
        assert guardado(pag, AV) == avance_previo, 'sin confirmar el historial, no se anota'
        assert guardado(pag, SIM)['intento'] == en_curso and guardado(pag, SIM)['historial'] == historial_previo
        # Vuelve a guardar y recarga: el intento reaparece, en la 40, y cuenta una sola vez
        pag.evaluate('fallar(false)')
        pag.reload()  # estaba en #/simulacro/resultado: vuelve a mostrar el intento
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 40 de 40")')
        assert avance_visto(pag) == 39
        pag.goto(URL)
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'En curso' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-numero]')
        assert not pag.locator('[data-sin-guardar]').count()
        entregar(pag)
        assert not pag.locator('[data-no-guardado]').count()
        g = guardado(pag, AV)
        assert total_anotado(pag) == 4 + 40, ('lo previo más las 40 respondidas', g)
        if 1 not in hechas:
            assert g['preguntas']['1'] == avance_previo['preguntas']['1']
        assert g['ejercicios'] == avance_previo['ejercicios']
        h = guardado(pag, SIM)['historial']
        assert [x['id'] for x in h] == [en_curso['id'], 'viejo'] and h[1] == historial_previo[0], 'historial completo'
        pag.reload()
        pag.wait_for_selector('[data-veredicto]')
        assert total_anotado(pag) == 4 + 40, 'una sola vez'
        print(nombre, 'OK si falla al entregar no anota; al recargar se entrega y cuenta una sola vez')
        ctx.close()

        # ---------- 12. Rondas y simulacros nuevos se mezclan de nuevo; "Todas/Ninguna" al final ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.goto(URL)
        pag.evaluate('localStorage.clear(); sessionStorage.clear()')

        def ronda(fid):
            """Una ronda nueva completa: orden mostrado de cada pregunta."""
            pag.goto(URL + '#/')
            pag.goto(f'{URL}#/{fid}/preguntas')
            listo = '[data-alt]:enabled, h2:has-text("Acertaste")'
            pag.wait_for_selector(listo)
            ordenes = {}
            while pag.locator('[data-alt]').count():
                n = int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))
                o = tuple(pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)'))
                assert todas_al_final(o, n), ('ronda: Todas/Ninguna al final', n, o)
                ordenes[n] = o
                pag.click(f'[data-alt="{CLAVE[n]}"]')
                pag.click('#siguiente')
                pag.wait_for_selector(listo)
            return ordenes

        def simulacro_nuevo():
            pag.goto(URL + '#/simulacro')
            pag.wait_for_selector('[data-empezar]')
            pag.click('[data-empezar]')
            pag.wait_for_selector('[data-pregunta]')
            i = intento(pag)
            for n in i['preguntas']:
                assert todas_al_final(i['orden'][str(n)], n), ('simulacro: Todas/Ninguna al final', n, i['orden'][str(n)])
            o = pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)')
            assert o == i['orden'][str(i['preguntas'][0])], 'se muestra el orden guardado'
            pag.click('[data-abandonar]')
            pag.click('[data-confirmar="abandonar"] [data-si]')
            pag.wait_for_selector('[data-empezar]')
            return {n: tuple(i['orden'][str(n)]) for n in i['preguntas']}

        def mezcla_de_nuevo(hacer, distinto, que):
            """Hasta 5 pares: dos al azar pueden coincidir por casualidad."""
            for vez in range(1, 6):
                a, b = hacer(), hacer()
                if distinto(a, b):
                    return vez
            raise AssertionError(f'{que}: 5 pares seguidos con el mismo orden')

        fijas = {19, 27, 83}  # citan letras: no se mezclan
        for fid in ('velocidad', 'semaforo'):
            vez = mezcla_de_nuevo(lambda: ronda(fid), lambda a, b: set(a) == set(b) and a != b, f'rondas de {fid}')
            print(nombre, f'OK dos rondas nuevas de {fid}: otro orden (par {vez}); "Todas/Ninguna" al final')
        vez = mezcla_de_nuevo(
            simulacro_nuevo,
            lambda a, b: any(a[n] != b[n] for n in set(a) & set(b) - fijas),
            'simulacros')
        print(nombre, f'OK dos simulacros nuevos: otro orden en las preguntas que comparten (par {vez}); "Todas/Ninguna" al final')
        ctx.close()

        assert not errores, errores
    nav.close()
print('Todo bien. Capturas en', CAPTURAS)
