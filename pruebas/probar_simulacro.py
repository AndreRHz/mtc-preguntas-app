"""Prueba el simulacro: 40 preguntas, 40 minutos, 35 para aprobar, sin ayudas.

Revisa: 40 sin repetir; 35 aprueba y 34 no; sin responder cuenta como error;
ninguna ayuda visible; recarga; tiempo agotado con la app abierta (en otra
pantalla) y cerrada, moviendo el reloj; abandonar; teclado; la regla de la primera
respuesta del día; una sola anotación (con y sin navigator.locks); el resultado
al volver de una ficha.

Uso: python pruebas/probar_simulacro.py URL   (mejor la versión compilada)
"""
import json
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(p, encoding='utf-8'))
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}


def alternativa(n, i):
    """Texto de la alternativa como lo muestra la app (datos/preguntas.ts): sin la letra y con las mismas limpiezas."""
    t = re.sub(r'^[a-d]\)\s*', '', Q[n]['alts'][i])
    return re.sub(r'(\d)km', r'\1 km', re.sub(r'\s+,', ',', t))

TEMAS = {f['tema'] for f in leer(RAIZ / 'datos/familias.json')}
EXPLICA = {int(n): t for a in (RAIZ / 'datos/fichas').glob('*.json') for f in leer(a)['familias']
           for n, t in f['explicaciones'].items()}
SIM, AV = 'balotario-a1-simulacro', 'balotario-a1-avance'
LIMA = timezone(timedelta(hours=-5))
CAPTURAS = tempfile.mkdtemp()
MIN = 60 * 1000


def guardado(pag, clave):
    return pag.evaluate('k => JSON.parse(localStorage.getItem(k))', clave)


def intento(pag):
    return (guardado(pag, SIM) or {}).get('intento')


def empezar(pag):
    pag.goto(URL + '#/simulacro')
    pag.wait_for_selector('[data-empezar]')
    pag.click('[data-empezar]')
    pag.wait_for_selector('[data-pregunta]')


def actual(pag):
    return int(pag.get_attribute('[data-pregunta]', 'data-pregunta'))


def responder(pag, bien):
    n = actual(pag)
    k = CLAVE[n]
    pag.click(f'[data-alt="{k if bien else (0 if k else 1)}"]')
    pag.wait_for_function(f'JSON.parse(localStorage.getItem("{SIM}")).intento.respuestas["{n}"] !== undefined')
    return n


def ir_a(pag, k):
    """Va a la pregunta k (1 a 40) con la cuadrícula."""
    pag.click(f'[data-celda="{k}"]')
    pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k} de 40")')


def jugar(pag, bien, mal, sin=0):
    """Responde `bien` correctas, `mal` incorrectas y deja `sin` sin responder."""
    hechas = []
    for k in range(1, 41):
        ir_a(pag, k)
        if k <= bien:
            hechas.append(responder(pag, True))
        elif k <= bien + mal:
            hechas.append(responder(pag, False))
    assert bien + mal + sin == 40
    return hechas


def entregar(pag, faltan):
    pag.click('[data-entregar]')
    texto = pag.inner_text('[data-confirmar="entregar"]')
    esperado = ('Respondiste las 40' if not faltan else
                'Te falta 1 sin responder' if faltan == 1 else f'Te faltan {faltan} sin responder')
    assert esperado in texto, texto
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

        # ---------- 1. Reglas, 40 sin repetir, sin ayudas, recarga ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.goto(URL)
        pag.evaluate('localStorage.clear()')
        pag.reload()
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert pag.locator('[data-simulacro-inicio]').bounding_box()['y'] < pag.locator('section[data-tema]').first.bounding_box()['y']
        pag.click('[data-ir-simulacro]')
        reglas = pag.inner_text('[data-reglas]')
        assert '40 preguntas' in reglas and '40 minutos' in reglas and '35' in reglas, reglas
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-0-reglas.png', full_page=True)
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-pregunta]')
        i = intento(pag)
        assert len(i['preguntas']) == 40 == len(set(i['preguntas'])), i['preguntas']
        assert set(i['preguntas']) <= set(Q)
        assert i['fin'] - i['inicio'] == 40 * MIN
        sin_ayudas(pag)
        responder(pag, False)  # elegir una mala tampoco muestra nada
        sin_ayudas(pag)
        pag.screenshot(path=f'{CAPTURAS}/{nombre}-1-pregunta.png', full_page=True)

        # Recarga: misma pregunta, mismas respuestas y mismo orden
        ir_a(pag, 7)
        responder(pag, True)
        orden = pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)')
        antes = intento(pag)
        pag.reload()
        pag.wait_for_selector('[data-pregunta]')
        assert pag.inner_text('[data-numero]') == 'Pregunta 7 de 40'
        assert pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)') == orden
        assert intento(pag) == antes
        assert pag.locator('[data-alt][aria-pressed=true]').count() == 1
        assert pag.locator('[data-celda][data-respondida]').count() == 2
        # Salir y volver desde el inicio
        pag.click('#familias')
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'En curso' in pag.inner_text('[data-estado-simulacro]')
        assert '2 de 40 respondidas' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 7 de 40")')
        assert total_anotado(pag) == 0, 'durante el intento no se anota nada'
        print(nombre, 'OK 40 sin repetir, sin ayudas, recarga y salir sin perder nada')

        # ---------- 2. Teclado ----------
        ir_a(pag, 3)
        pag.locator('main').focus()
        n = actual(pag)
        pag.keyboard.press('b')
        assert intento(pag)['respuestas'][str(n)] == intento(pag)['orden'][str(n)][1]
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 4 de 40")')
        # Con el foco en una alternativa no elegida, Enter solo la elige
        n = actual(pag)
        alts = pag.locator('[data-alt]')
        alts.nth(1).focus()
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-alt][aria-pressed=true]')
        pag.wait_for_timeout(200)
        assert pag.inner_text('[data-numero]') == 'Pregunta 4 de 40', 'Enter en una alternativa no elegida no avanza'
        assert intento(pag)['respuestas'][str(n)] == int(alts.nth(1).get_attribute('data-alt'))
        # En la ya elegida, Enter pasa a la siguiente, sin cambiar la respuesta
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 5 de 40")')
        assert pag.evaluate('!document.activeElement.matches("[data-alt]")'), 'el foco sale de las alternativas'
        assert str(actual(pag)) not in intento(pag)['respuestas'], 'otro Enter no elige en la pregunta nueva'
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 6 de 40")')
        assert str(actual(pag)) not in intento(pag)['respuestas']
        # Lo mismo después de elegir con el mouse
        pag.locator('[data-alt]').first.click()
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 7 de 40")')
        # En los demás botones, Enter solo activa ese botón
        pag.locator('[data-anterior]').focus()
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 6 de 40")')
        pag.wait_for_timeout(200)
        assert pag.inner_text('[data-numero]') == 'Pregunta 6 de 40', 'Enter en Anterior no avanza además'
        pag.locator('[data-celda="9"]').focus()
        pag.keyboard.press('Enter')
        pag.wait_for_selector('[data-numero]:text-is("Pregunta 9 de 40")')
        pag.wait_for_timeout(200)
        assert pag.inner_text('[data-numero]') == 'Pregunta 9 de 40', 'Enter en la cuadrícula salta solo a esa'
        # En la 40, Enter no entrega
        ir_a(pag, 40)
        pag.locator('main').focus()
        pag.keyboard.press('Enter')
        pag.wait_for_timeout(300)
        assert intento(pag) and pag.inner_text('[data-numero]') == 'Pregunta 40 de 40'
        assert not pag.locator('[data-confirmar]').count()
        # En la 40, con el foco en la elegida, tampoco
        pag.locator('[data-alt]').first.click()
        pag.keyboard.press('Enter')
        pag.wait_for_timeout(300)
        assert intento(pag) and pag.inner_text('[data-numero]') == 'Pregunta 40 de 40'
        assert not pag.locator('[data-confirmar]').count()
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
        pag.click('[data-confirmar="entregar"] [data-no]')
        print(nombre, 'OK teclado: A-D, Enter, Enter en la elegida y en otros botones, en la 40 y con la confirmación abierta')

        # ---------- 3. Abandonar ----------
        pag.click('[data-abandonar]')
        pag.click('[data-confirmar="abandonar"] [data-no]')
        assert intento(pag)
        pag.click('[data-abandonar]')
        pag.click('[data-confirmar="abandonar"] [data-si]')
        pag.wait_for_selector('[data-empezar]')
        assert intento(pag) is None and guardado(pag, SIM)['historial'] == []
        assert total_anotado(pag) == 0
        print(nombre, 'OK abandonar, con confirmación, no cuenta')

        # ---------- 4. 35 aprueba; resultado; una sola anotación ----------
        empezar(pag)
        jugar(pag, 35, 5)
        entregar(pag, 0)
        assert pag.inner_text('[data-veredicto]') == 'Aprobado'
        assert pag.inner_text('[data-nota]').startswith('35 de 40'), pag.inner_text('[data-nota]')
        assert re.search(r'Tiempo: \d+:\d\d de 40:00', pag.inner_text('[data-nota]'))
        assert pag.locator('[data-repaso]').count() == 5
        temas = [tuple(map(int, re.search(r'(\d+) de (\d+)', t).groups()))
                 for t in pag.locator('[data-tema-resultado]').all_inner_texts()]
        assert sum(t for _, t in temas) == 40 and sum(b for b, _ in temas) == 35, temas
        assert [b / t for b, t in temas] == sorted(b / t for b, t in temas), ('los más flojos primero', temas)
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
        print(nombre, 'OK 35 aprueba, resultado por tema, una sola anotación, ficha y vuelta')

        # ---------- 5. 34 no aprueba; sin responder cuenta como error y no se anota ----------
        empezar(pag)
        i = intento(pag)
        sin_responder = i['preguntas'][39]
        antes_sin = (guardado(pag, AV)['preguntas'] or {}).get(str(sin_responder))
        jugar(pag, 34, 5, 1)
        entregar(pag, 1)
        assert pag.inner_text('[data-veredicto]') == 'No aprobado'
        assert pag.inner_text('[data-nota]').startswith('34 de 40')
        assert 'Sin responder' in pag.inner_text(f'[data-repaso="{sin_responder}"]')
        assert pag.locator('[data-repaso]').count() == 6
        assert guardado(pag, AV)['preguntas'].get(str(sin_responder)) == antes_sin, 'sin responder no cambia el avance'
        assert total_anotado(pag) == 40 + 39
        assert pag.locator('[data-intento]').count() == 2
        pag.goto(URL)
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'Último: no aprobado, 34 de 40' in pag.inner_text('[data-estado-simulacro]')
        print(nombre, 'OK 34 no aprueba; sin responder es error y no cambia el avance; historial')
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
        ir_a(pag, 2)
        b = responder(pag, False)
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
        assert set(g) == {str(a), str(b)}, g.keys()
        assert g[str(a)]['ultima'] == datetime.fromtimestamp(fin / 1000, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        pag.wait_for_selector('[data-estado-simulacro]:has-text("Último")')
        print(nombre, 'OK aviso a los 5 minutos y entrega en 0 estando en otra pantalla')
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
        responder(pag, False)        # q1: hoy ya la había acertado: no vuelve a cero
        ir_a(pag, 2); responder(pag, True)   # q2: primera de hoy, acertada: suma un día
        ir_a(pag, 3); responder(pag, False)  # q3: tiene una respuesta posterior al fin
        ir_a(pag, 4); responder(pag, False)  # q4: nueva, primera de hoy, fallada
        pag.clock.fast_forward('10:00')
        entregar(pag, 36)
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
            for k in range(1, 4):
                ir_a(a1, k)
                responder(a1, True)
            # La segunda pestaña no escucha el evento storage: queda con la pantalla vieja,
            # el peor caso. Así solo la protege volver a leer lo guardado antes de anotar.
            a2 = pagina(ctx)
            a2.add_init_script("""{ const original = window.addEventListener
                window.addEventListener = function (t, ...r) { if (t !== 'storage') return original.call(this, t, ...r) } }""")
            a2.clock.install(time=inicio)
            a2.goto(URL + '#/simulacro')
            a2.wait_for_selector('[data-numero]:text-is("Pregunta 3 de 40")')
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
            assert total_anotado(a1) == 3, ('una sola anotación', candado, total_anotado(a1))
            assert len(guardado(a1, SIM)['historial']) == 1, candado
            print(nombre, 'OK una sola anotación con dos pestañas,', 'con' if candado else 'sin', 'navigator.locks')
            ctx.close()

        # ---------- 10. localStorage que no guarda: el intento sigue en memoria ----------
        # Se siembra un avance y un historial, y después setItem falla siempre.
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
        empezar(pag)
        pag.wait_for_selector('[data-sin-guardar]')
        assert 'Este navegador no está guardando. Si cierras la app, pierdes el intento.' in pag.inner_text('[data-sin-guardar]')
        hechas = []
        for k in range(1, 4):
            pag.click(f'[data-celda="{k}"]')
            pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k} de 40")')
            n = actual(pag)
            pag.click(f'[data-alt="{CLAVE[n]}"]')
            pag.wait_for_selector(f'[data-celda="{k}"][data-respondida]')
            hechas.append(n)
        assert pag.locator('[data-celda][data-respondida]').count() == 3, 'las respuestas siguen en memoria'
        assert pag.locator('[data-alt][aria-pressed=true]').count() == 1
        pag.click('#familias')  # salir y volver dentro de la app
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert '3 de 40 respondidas' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-sin-guardar]')
        pag.click('[data-entregar]')
        pag.click('[data-confirmar="entregar"] [data-si]')
        pag.wait_for_selector('[data-no-guardado]')
        assert pag.inner_text('[data-nota]').startswith('3 de 40')
        assert 'no queda en tu historial ni contó para tu avance' in pag.inner_text('[data-no-guardado]')
        assert pag.locator('[data-intento]').count() == 1, 'en "Tus intentos" solo está el guardado'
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
        hechas = [responder(pag, True)]
        for k in (2, 3):
            ir_a(pag, k)
            hechas.append(responder(pag, k == 2))
        assert not pag.locator('[data-sin-guardar]').count()
        en_curso = intento(pag)
        pag.evaluate('fallar(true)')
        pag.click('[data-entregar]')
        pag.click('[data-confirmar="entregar"] [data-si]')
        pag.wait_for_selector('[data-no-guardado]')
        assert pag.inner_text('[data-veredicto]') == 'No aprobado' and pag.inner_text('[data-nota]').startswith('2 de 40')
        assert guardado(pag, AV) == avance_previo, 'sin confirmar el historial, no se anota'
        assert guardado(pag, SIM)['intento'] == en_curso and guardado(pag, SIM)['historial'] == historial_previo
        # Vuelve a guardar y recarga: el intento reaparece y cuenta una sola vez
        pag.evaluate('fallar(false)')
        pag.reload()  # estaba en #/simulacro/resultado: vuelve a mostrar el intento
        pag.wait_for_selector('[data-numero]')
        assert pag.locator('[data-celda][data-respondida]').count() == 3
        pag.goto(URL)
        pag.wait_for_selector('[data-simulacro-inicio]')
        assert 'En curso' in pag.inner_text('[data-estado-simulacro]')
        pag.click('[data-ir-simulacro]')
        pag.wait_for_selector('[data-numero]')
        assert not pag.locator('[data-sin-guardar]').count()
        entregar(pag, 37)
        assert not pag.locator('[data-no-guardado]').count()
        g = guardado(pag, AV)
        assert total_anotado(pag) == 4 + 3, ('lo previo más las 3 respondidas', g)
        if 1 not in hechas:
            assert g['preguntas']['1'] == avance_previo['preguntas']['1']
        assert g['ejercicios'] == avance_previo['ejercicios']
        h = guardado(pag, SIM)['historial']
        assert [x['id'] for x in h] == [en_curso['id'], 'viejo'] and h[1] == historial_previo[0], 'historial completo'
        pag.reload()
        pag.wait_for_selector('[data-veredicto]')
        assert total_anotado(pag) == 4 + 3, 'una sola vez'
        print(nombre, 'OK si falla al entregar no anota; al recargar se entrega y cuenta una sola vez')
        ctx.close()

        assert not errores, errores
    nav.close()
print('Todo bien. Capturas en', CAPTURAS)
