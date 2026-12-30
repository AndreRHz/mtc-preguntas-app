"""Prueba "dominada" en días distintos, la ronda guardada y la conversión de la versión 1.

Fija el reloj del navegador en fechas de Lima (UTC-5). Algunas fechas caen el
mismo día en UTC pero en días distintos en Lima, y al revés: así se comprueba
que la app usa la fecha local.

Uso: python pruebas/probar_dias.py URL   (por ejemplo http://localhost:5173/)
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

from comun import abrir_temas

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:5173/'
RAIZ = Path(__file__).resolve().parents[1]
Q = {p['n']: p for p in json.load(open(RAIZ / 'datos/preguntas.json', encoding='utf-8'))}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
VEL = sorted(n for n, p in Q.items() if p['familia'] == 'Límites de velocidad')
LIMA = timezone(timedelta(hours=-5))
# El tema de velocidad, contado desde los datos
TEMA_VEL = next(f['tema'] for f in json.load(open(RAIZ / 'datos/familias.json', encoding='utf-8'))
                if f['familia'] == 'Límites de velocidad')
DEL_TEMA = [f for f in json.load(open(RAIZ / 'datos/familias.json', encoding='utf-8')) if f['tema'] == TEMA_VEL]
PREG_TEMA = sum(len(f['preguntas']) for f in DEL_TEMA)
FAMILIAS_TEMA = f'{len(DEL_TEMA)} familia{"s" if len(DEL_TEMA) > 1 else ""}'
LISTO = '[data-alt]:enabled, h2:has-text("Acertaste")'


def lima(dia, hora, minuto=0):
    return datetime(dia[0], dia[1], dia[2], hora, minuto, tzinfo=LIMA)


def guardado(pag):
    return pag.evaluate("JSON.parse(localStorage.getItem('balotario-a1-avance'))")


def esperar(pag, condicion):
    """Espera a que lo guardado cumpla la condición (la app guarda justo después de dibujar)."""
    pag.wait_for_function(f"(() => {{ const a = JSON.parse(localStorage.getItem('balotario-a1-avance')); return {condicion} }})()")


def actual(pag):
    return int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))


def responder(pag, bien):
    n = actual(pag)
    k = CLAVE[n]
    pag.click(f'[data-alt="{k if bien else (0 if k else 1)}"]')
    pag.wait_for_selector('#siguiente')
    return n


def siguiente(pag):
    pag.click('#siguiente')
    pag.wait_for_selector(LISTO)


def ronda(pag, fallar=(), repetir=False):
    """Juega una ronda completa de velocidad. Falla la primera vez las de `fallar`.
    Con `repetir`, empieza desde el botón "Repetir las 9" del resultado."""
    if repetir:
        pag.click('text=Repetir las 9')
    else:
        pag.goto(URL + '#/velocidad/preguntas')
    pag.wait_for_selector(LISTO)
    falladas = set()
    while pag.locator('[data-alt]').count():
        n = actual(pag)
        mal = n in fallar and n not in falladas
        falladas.add(n) if mal else None
        responder(pag, not mal)
        siguiente(pag)
    assert pag.locator('h2').inner_text() == f'Acertaste {9 - len(falladas)} de 9 a la primera'


def inicio(pag):
    pag.goto(URL)
    abrir_temas(pag)
    return pag.locator('[data-familia=velocidad] [data-estado]').inner_text().replace('\n', ' | ')


def dias(pag):
    return {int(n): p['diasBien'] for n, p in guardado(pag)['preguntas'].items()}


with sync_playwright() as p:
    nav = p.chromium.launch()
    nueva = lambda: nav.new_context(timezone_id='America/Lima', viewport={'width': 390, 'height': 844})

    # ---------- 1. Dominada en días distintos ----------
    ctx = nueva()
    pag = ctx.new_page()
    errores = []
    pag.on('pageerror', lambda e: errores.append(str(e)))
    pag.goto(URL)
    pag.evaluate('localStorage.clear()')
    assert inicio(pag) == '9 preguntas del balotario, sin empezar'

    def dia(cuando, fallar, esperado_inicio, esperado_dias, que):
        pag.clock.set_fixed_time(cuando)
        ronda(pag, fallar)
        d = dias(pag)
        for n, v in esperado_dias.items():
            assert d[n] == v, (que, n, d[n], v)
        texto = inicio(pag)
        assert texto == esperado_inicio, (que, texto)
        print('OK', que, '->', texto)

    resto = lambda v, *excepto: {n: v for n in VEL if n not in excepto}
    # 28 dic 22:00 en Lima = 29 dic 03:00 UTC
    dia(lima((2026, 12, 28), 22), {54}, '9 preguntas | 8 aprendidas: repásalas mañana · 1 por repasar', {54: 0, **resto(1, 54)},
        'día 1: falla la 54 primero; acertarla después no suma')
    # 29 dic 08:00 en Lima: mismo día UTC que el anterior, pero otro día en Lima
    dia(lima((2026, 12, 29), 8), {55}, 'Dominas 7 de 9 | 1 aprendida: repásala mañana · 1 por repasar', {54: 1, 55: 0, **resto(2, 54, 55)},
        'día 2 (mismo día en UTC): cuenta como otro día; fallar la 55 la vuelve a cero')
    # 29 dic 23:30 en Lima = 30 dic 04:30 UTC: otro día en UTC, el mismo en Lima
    dia(lima((2026, 12, 29), 23, 30), {56}, 'Dominas 7 de 9 | 1 aprendida: repásala mañana · 1 por repasar', {54: 1, 55: 0, 56: 2},
        'día 2, de noche (otro día en UTC): no suma ni resta, aunque falle la 56')
    dia(lima((2026, 12, 31), 9), set(), 'Dominas 8 de 9 | 1 aprendida: repásala mañana', {54: 2, 55: 1, 56: 3},
        'día 3: la 54 llega a 2 días')
    dia(lima((2027, 1, 1), 9), {57}, 'Dominas 8 de 9 | 1 por repasar', {55: 2, 57: 0},
        'día 4: la 57 estaba dominada y fallar primero la vuelve a cero')

    g = guardado(pag)['preguntas']
    assert (g['54']['aciertos'], g['54']['fallos']) == (5, 1), g['54']
    assert (g['56']['aciertos'], g['56']['fallos']) == (5, 1), g['56']
    assert (g['57']['aciertos'], g['57']['fallos']) == (5, 1), g['57']
    assert g['57']['ultima'] == '2027-01-01T14:00:00.000Z', g['57']['ultima']
    print('OK aciertos, fallos y fecha de la última respuesta')
    assert not errores, errores
    ctx.close()

    # ---------- 1b. Por repasar: acierta ayer, falla hoy y acierta al repetir ----------
    ctx = nueva()
    pag = ctx.new_page()
    pag.on('pageerror', lambda e: errores.append(str(e)))
    pag.goto(URL)
    pag.evaluate('localStorage.clear()')
    assert pag.locator('[data-regla]').inner_text() == \
        'Aprendida: la aciertas a la primera. Dominada: la aciertas a la primera también otro día.'
    tema = pag.locator(f'[data-tema="{TEMA_VEL}"] [data-estado-tema]').inner_text()
    assert tema == f'{FAMILIAS_TEMA} · {PREG_TEMA} preguntas, sin empezar', tema

    def resultado(pag):
        return {k: pag.locator(f'[data-{k}]').inner_text() for k in ('resumen', 'explica', 'falta')
                if pag.locator(f'[data-{k}]').count()}

    pag.clock.set_fixed_time(lima((2027, 1, 10), 9))
    ronda(pag)
    assert resultado(pag) == {'resumen': 'De las 9: 9 aprendidas', 'falta':
                              '9 aprendidas: repásalas mañana. Si las aciertas a la primera, quedan dominadas.'}, resultado(pag)
    assert inicio(pag) == '9 preguntas | 9 aprendidas: repásalas mañana', inicio(pag)

    pag.clock.set_fixed_time(lima((2027, 1, 11), 9))
    ronda(pag, {54})
    r = resultado(pag)
    assert r == {'resumen': 'De las 9: 8 dominadas · 1 por repasar', 'explica':
                 'Esta te costó. Hoy ya no cuenta, aunque la aciertes al repetir: mañana debes acertarla a la primera.'}, r
    assert 'Dominaste' not in pag.inner_text('main')
    assert 'Es práctica: no cambia tu avance de hoy.' in pag.inner_text('main')
    pag.click('text=Repetir solo las que fallé')
    pag.wait_for_selector(LISTO)
    assert responder(pag, True) == 54
    siguiente(pag)
    assert pag.locator('h2').inner_text() == 'Acertaste 1 de 1 a la primera'
    r = resultado(pag)
    assert r == {'resumen': 'De las 9: 8 dominadas · 1 por repasar', 'falta':
                 '1 por repasar: aciértala a la primera mañana y otro día más.'}, r
    assert dias(pag)[54] == 0 and guardado(pag)['preguntas']['54']['aciertos'] == 3
    assert inicio(pag) == 'Dominas 8 de 9 | 1 por repasar', inicio(pag)
    tema = pag.locator(f'[data-tema="{TEMA_VEL}"] [data-estado-tema]').inner_text()
    assert tema == f'{FAMILIAS_TEMA} · Dominas 8 de {PREG_TEMA} · 1 por repasar', tema
    print('OK acierta ayer, falla hoy y acierta al repetir -> por repasar')

    pag.clock.set_fixed_time(lima((2027, 1, 12), 9))
    ronda(pag)
    assert resultado(pag) == {'resumen': 'De las 9: 8 dominadas · 1 aprendida', 'falta':
                              '1 aprendida: repásala mañana. Si la aciertas a la primera, queda dominada.'}, resultado(pag)
    assert inicio(pag) == 'Dominas 8 de 9 | 1 aprendida: repásala mañana', inicio(pag)
    print('OK al día siguiente, si la acierta -> aprendida')

    pag.clock.set_fixed_time(lima((2027, 1, 13), 9))
    ronda(pag)
    assert resultado(pag) == {'resumen': 'De las 9: 9 dominadas', 'falta':
                              'Dominas toda la familia. Vuelve otro día para comprobar que no se te olvidó.'}, resultado(pag)
    assert inicio(pag) == 'Dominas 9 de 9', inicio(pag)
    print('OK un día después -> dominada')
    assert not errores, errores
    ctx.close()

    # ---------- 1c. Fallar al repetir, si hoy ya la acertó a la primera, es práctica ----------
    ctx = nueva()
    pag = ctx.new_page()
    pag.on('pageerror', lambda e: errores.append(str(e)))
    pag.goto(URL)
    pag.evaluate('localStorage.clear()')
    pag.clock.set_fixed_time(lima((2027, 2, 1), 9))
    ronda(pag)
    ronda(pag, {54}, repetir=True)
    r = resultado(pag)
    assert r == {'resumen': 'De las 9: 9 aprendidas', 'explica':
                 'Hoy ya la habías acertado a la primera: este fallo fue práctica y su avance se mantiene.'}, r
    assert not pag.locator('[data-practica]').count()
    assert dias(pag)[54] == 1 and guardado(pag)['preguntas']['54']['fallos'] == 1
    assert inicio(pag) == '9 preguntas | 9 aprendidas: repásalas mañana', inicio(pag)
    print('OK acierta hoy a la primera y falla al repetir -> práctica, el avance se mantiene')

    # Al día siguiente: falla la 55 primero (cuenta) y luego, al repetir, la 54 (práctica) y la 55
    pag.clock.set_fixed_time(lima((2027, 2, 2), 9))
    ronda(pag, {55})
    assert resultado(pag)['explica'].startswith('Esta te costó. Hoy ya no cuenta'), resultado(pag)
    ronda(pag, {54, 55}, repetir=True)
    r = resultado(pag)
    assert r['explica'] == ('Estas te costaron. Las que dicen "Fue práctica" ya las habías acertado hoy a la primera: '
                            'su avance se mantiene. Las demás hoy ya no cuentan: mañana debes acertarlas a la primera.'), r
    tarjetas = pag.locator('div:has(> p > [data-practica])')
    assert tarjetas.count() == 1, tarjetas.count()
    texto_tarjeta = tarjetas.inner_text()
    assert Q[54]['q'][-25:] in texto_tarjeta and Q[55]['q'][-25:] not in texto_tarjeta, texto_tarjeta
    assert dias(pag)[54] == 2 and dias(pag)[55] == 0, dias(pag)
    assert r['resumen'] == 'De las 9: 8 dominadas · 1 por repasar', r
    print('OK mezcla: cada fallo dice si fue práctica o si hoy ya no cuenta')
    assert not errores, errores
    ctx.close()

    # ---------- 2. Ronda guardada ----------
    ctx = nueva()
    pag = ctx.new_page()
    pag.goto(URL)
    pag.evaluate('localStorage.clear()')
    pag.goto(URL + '#/velocidad/preguntas')
    pag.wait_for_selector(LISTO)
    assert not pag.locator('#continuada').count()
    a = responder(pag, True)
    siguiente(pag)
    b = responder(pag, False)
    siguiente(pag)
    c = responder(pag, True)  # sin pulsar "Siguiente"
    esperar(pag, 'a?.rondas?.velocidad?.elegida != null')
    antes = guardado(pag)
    r = antes['rondas']['velocidad']
    assert r['cola'][0] == c and r['resueltas'] == [a] and r['malas'] == [b] and r['elegida'] is not None, r

    pag.reload()
    pag.wait_for_selector('#siguiente')
    texto = pag.inner_text('main')
    assert 'Sigues la ronda que dejaste' in texto and f'Pregunta {c} ' in texto and '1 de 9 resueltas' in texto, texto
    assert 'Correcto' in texto, 'muestra la respuesta que ya había dado'
    assert guardado(pag)['preguntas'] == antes['preguntas'], 'recargar no anota otra respuesta'
    orden = pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)')
    assert orden == r['orden'], 'mismo orden de alternativas'
    print('OK al recargar sigue en la misma pregunta, con la respuesta y el orden')

    # Cerrar la app y volver a abrirla desde el inicio
    pag.close()
    pag = ctx.new_page()
    pag.goto(URL)
    abrir_temas(pag)
    pag.click('[data-familia=velocidad]')
    pag.click('nav >> text=Preguntas')
    pag.wait_for_selector('#continuada')
    siguiente(pag)
    assert '2 de 9 resueltas' in pag.inner_text('main')
    assert not pag.locator('#continuada').count(), 'el aviso se va al avanzar'
    print('OK al cerrar y volver a abrir, sigue la ronda')

    # Cada familia tiene su ronda
    pag.goto(URL + '#/ciclistas/preguntas')
    pag.wait_for_selector(LISTO)
    responder(pag, True)
    esperar(pag, 'a?.rondas?.ciclistas?.elegida != null')
    assert set(guardado(pag)['rondas']) == {'velocidad', 'ciclistas'}
    print('OK una ronda por familia')

    # Al terminarla, se borra
    pag.goto(URL + '#/velocidad/preguntas')
    pag.wait_for_selector('#continuada')
    while pag.locator('[data-alt]').count():
        responder(pag, True)
        siguiente(pag)
    esperar(pag, '!a.rondas.velocidad')
    print('OK al terminar la ronda, se borra')

    # Empezar otra: "Repetir solo las que fallé" guarda una ronda nueva con esas
    pag.click('text=Repetir solo las que fallé')
    pag.wait_for_selector(LISTO)
    esperar(pag, 'a.rondas.velocidad?.total === 1')
    r = guardado(pag)['rondas']['velocidad']
    assert r['total'] == 1 and r['cola'] == [b] and r['resueltas'] == [], r
    # "Empezar de nuevo" reemplaza la ronda guardada
    pag.reload()
    pag.click('text=Empezar de nuevo')
    pag.wait_for_selector(LISTO)
    esperar(pag, 'a.rondas.velocidad?.total === 9')
    r = guardado(pag)['rondas']['velocidad']
    assert r['total'] == 9 and r['resueltas'] == [] and not pag.locator('#continuada').count(), r
    print('OK empezar otra ronda reemplaza la guardada')
    ctx.close()

    # ---------- 3. Dos pestañas a la vez ----------
    ctx = nueva()
    a = ctx.new_page()
    a.goto(URL)
    a.evaluate('localStorage.clear()')
    a.goto(URL + '#/velocidad/preguntas')
    a.wait_for_selector(LISTO)  # la pestaña A leyó el avance vacío
    b = ctx.new_page()
    b.goto(URL + '#/ciclistas/preguntas')
    b.wait_for_selector(LISTO)
    nb1 = responder(b, True)
    siguiente(b)
    nb2 = responder(b, True)
    esperar(b, f"a.preguntas['{nb2}']")
    na = responder(a, True)  # A no recargó desde que B guardó
    esperar(a, f"a.preguntas['{na}']")
    g = guardado(a)
    assert {str(nb1), str(nb2), str(na)} <= set(g['preguntas']), g['preguntas'].keys()
    assert set(g['rondas']) == {'velocidad', 'ciclistas'}, g['rondas'].keys()
    print('OK dos pestañas: se guardan las respuestas y rondas de ambas')

    # A se pone al día sin recargar
    a.click('#familias')
    a.wait_for_selector('[data-estado]')
    abrir_temas(a)
    ciclistas = a.locator('[data-familia=ciclistas] [data-estado]').inner_text().replace('\n', ' | ')
    assert ciclistas == '9 preguntas | 2 aprendidas: repásalas mañana', ciclistas
    print('OK la otra pestaña muestra el avance sin recargar')

    # Un cambio del que esta pestaña no recibió aviso tampoco se pierde
    otro = {'aciertos': 7, 'fallos': 0, 'ultima': '2026-01-01T00:00:00.000Z', 'diasBien': 3}
    a.evaluate("""o => { const g = JSON.parse(localStorage.getItem('balotario-a1-avance'));
        g.preguntas['1'] = o; localStorage.setItem('balotario-a1-avance', JSON.stringify(g)) }""", otro)
    abrir_temas(a)
    a.click('[data-familia=velocidad]')
    a.click('nav >> text=Preguntas')
    a.wait_for_selector('#siguiente')  # sigue la ronda en la pregunta ya respondida
    siguiente(a)
    nc = responder(a, True)
    esperar(a, f"a.preguntas['{nc}']?.aciertos >= 1")
    g = guardado(a)
    assert g['preguntas']['1'] == otro, g['preguntas'].get('1')
    assert str(na) in g['preguntas'] and str(nb2) in g['preguntas']
    print('OK guardar parte de lo último guardado, aunque no haya llegado el aviso')
    ctx.close()

    # ---------- 4. Conversión de la versión 1 ----------
    ctx = nueva()
    pag = ctx.new_page()
    pag.goto(URL)
    v1 = {
        'version': 1,
        'preguntas': {
            '54': {'aciertos': 3, 'fallos': 2, 'ultima': '2026-12-28T15:00:00.000Z', 'alPrimero': True},
            '55': {'aciertos': 1, 'fallos': 4, 'ultima': '2026-12-27T15:00:00.000Z', 'alPrimero': False},
        },
        'ejercicios': {'velocidad': True},
    }
    pag.evaluate('v => localStorage.setItem("balotario-a1-avance", JSON.stringify(v))', v1)
    texto = inicio(pag)
    g = guardado(pag)
    assert g['version'] == 2 and g['ejercicios'] == {'velocidad': True} and g['rondas'] == {}, g
    assert g['preguntas']['54'] == {'aciertos': 3, 'fallos': 2, 'ultima': '2026-12-28T15:00:00.000Z', 'diasBien': 1}
    assert g['preguntas']['55'] == {'aciertos': 1, 'fallos': 4, 'ultima': '2026-12-27T15:00:00.000Z', 'diasBien': 0}
    assert texto == '9 preguntas | 1 aprendida: toca repasar · 1 por repasar', texto
    print('OK la versión 1 pasa a la 2 sin perder aciertos, fallos ni fechas')

    # Respondida al día siguiente de la última fecha v1, la 54 queda dominada
    pag.clock.set_fixed_time(lima((2026, 12, 29), 10))
    pag.goto(URL + '#/velocidad/preguntas')
    pag.wait_for_selector(LISTO)
    while actual(pag) != 54:
        responder(pag, True)
        siguiente(pag)
    responder(pag, True)
    esperar(pag, "a.preguntas['54'].diasBien === 2")
    print('OK lo convertido sigue contando días')
    ctx.close()
    nav.close()

print('Todo bien')
