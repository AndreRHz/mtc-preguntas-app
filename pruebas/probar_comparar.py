"""Prueba Comparar, el orden de las alternativas y el inicio, en celular y PC.

1. Mensaje de Comparar en los 3 ejercicios: al acertar no avanza solo; la opción queda
   en verde, "Correcto" (y "Esta vuelve al final" si falló antes) y "Siguiente", que
   también funciona con Enter. Enter mantenido no elige y salta de golpe. En la pregunta
   nueva no queda el mensaje anterior. El último acierto ya guarda el ejercicio como hecho.
2. Orden: varias visitas a cada una de las 200 preguntas y a cada elemento de "elegir".
   En la app, solo 19, 27 y 83 (citan letras) mantienen siempre el mismo orden, y todas las
   opciones de "elegir" se mezclan. Sin 3 veces seguidas la correcta en la misma posición
   (salvo las que no se pueden mover), con las posiciones repartidas y sin patrón fijo.
   La pregunta propia de cada elemento.
3. Símbolo de cada familia en el inicio, con sus prioridades, en claro y oscuro, y la leyenda.
4. Textos nuevos: "aprendida", "repásalas mañana" y "toca repasar".

Uso: python pruebas/probar_comparar.py URL   (mejor la versión compilada)
"""
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

from comun import abrir_temas

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(p, encoding='utf-8'))
AV = 'balotario-a1-avance'
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
FICHAS = [f for p in sorted((RAIZ / 'datos/fichas').glob('*.json')) for f in leer(p)['familias']]
DE_FICHA = {f['id']: f for f in FICHAS}
VA_AL_FINAL = re.compile(r'^(Todas|Ninguna)', re.I)
CAPTURAS = tempfile.mkdtemp()
REGLA = 'Aprendida: la aciertas a la primera. Dominada: la aciertas a la primera también otro día.'


def revisar_rachas(serie, que):
    """serie: [(posición, fija)]. Falla si una movible repite por 3.ª vez la posición de las 2 anteriores."""
    malas = [i for i in range(2, len(serie))
             if serie[i][0] == serie[i - 1][0] == serie[i - 2][0] and not serie[i][1]]
    assert not malas, (que, 'racha de 3', [(i, serie[i - 2:i + 1]) for i in malas[:5]])
    return sum(1 for i in range(2, len(serie)) if serie[i][0] == serie[i - 1][0] == serie[i - 2][0])


def revisar_reparto(posiciones, n, que):
    """Las n posiciones salen repartidas y la secuencia no sigue un patrón fijo."""
    c = Counter(posiciones)
    assert all(c[k] >= len(posiciones) * 0.4 / n for k in range(n)), (que, 'reparto', c)
    pares = Counter(zip(posiciones, posiciones[1:]))
    assert len(pares) >= n * n - 3, (que, 'pocos pares distintos', len(pares))
    for periodo in range(1, 9):
        iguales = sum(posiciones[i] == posiciones[i - periodo] for i in range(periodo, len(posiciones)))
        assert iguales / (len(posiciones) - periodo) < 0.5, (que, 'patrón con período', periodo)
    return dict(sorted(c.items()))


def mantener_enter(pag, veces=5):
    """Mantiene Enter: la primera pulsación y luego repeticiones (e.repeat = true)."""
    pag.keyboard.down('Enter')
    for _ in range(veces):
        pag.wait_for_timeout(40)
        pag.keyboard.down('Enter')
    pag.keyboard.up('Enter')
    pag.wait_for_timeout(60)


def hecho(pag, fid):
    return pag.evaluate(f"!!JSON.parse(localStorage.getItem('{AV}') || '{{}}').ejercicios?.['{fid}']")


def mensaje(pag):
    return pag.inner_text('[data-mensaje]').strip()


def foco_siguiente(pag):
    return pag.evaluate("document.activeElement?.hasAttribute('data-siguiente')")


def es_verde(pag, sel):
    return 'bg-ok' in pag.get_attribute(sel, 'class')


# ---------- 1. Comparar ----------

def turno(pag):
    if not pag.locator('[data-elemento]').count():
        return None
    return pag.get_attribute('[data-elemento]', 'data-elemento'), pag.get_attribute('[data-elemento]', 'data-vez')


def probar_elegir(pag, nombre):
    f = FICHAS[0]
    fid = f['id']
    pag.goto(f'{URL}#/{fid}/comparar')
    pag.wait_for_selector('[data-elemento]')
    pag.evaluate("addEventListener('keydown', e => e.key === 'Enter' && (window.__rep = (window.__rep || []).concat(e.repeat)), true)")

    # Falla, ve la pista y acierta con Enter
    i, vez = turno(pag)
    el = f['ejercicio']['elementos'][int(i)]
    mala = next(t for t in el['opciones'] if t != el['correcta'])
    pag.click(f'[data-opcion]:text-is("{mala}")')
    assert mensaje(pag) == el['pista'], ('pista', mensaje(pag))
    pag.locator(f'[data-opcion]:text-is("{el["correcta"]}")').focus()
    pag.keyboard.press('Enter')
    pag.wait_for_selector('[data-siguiente]')
    assert turno(pag) == (i, vez), 'no avanza solo'
    assert mensaje(pag) == 'Correcto. Esta vuelve al final.', mensaje(pag)
    assert pag.inner_text('[data-correcta]') == el['correcta'] and es_verde(pag, '[data-correcta]')
    assert foco_siguiente(pag), 'el foco va a Siguiente'
    assert pag.locator('[data-opcion]:enabled').count() == 0, 'las opciones quedan desactivadas'
    # Enter mantenido sobre "Siguiente": pasa una sola vez y no elige nada en la nueva
    mantener_enter(pag)
    assert turno(pag) != (i, vez), 'Enter pasa a la siguiente'
    assert mensaje(pag) == '' and not pag.locator('[data-siguiente], [data-correcta], [data-opcion]:disabled').count(), \
        'en la nueva no queda el mensaje anterior ni se eligió nada'
    print(nombre, 'OK elegir: pista, verde, "Correcto. Esta vuelve al final.", foco y Enter')

    # Enter mantenido desde la opción correcta: elige, pero no salta "Siguiente"
    i, vez = turno(pag)
    el = f['ejercicio']['elementos'][int(i)]
    pag.locator(f'[data-opcion]:text-is("{el["correcta"]}")').focus()
    mantener_enter(pag)
    assert turno(pag) == (i, vez), 'Enter mantenido no salta Siguiente'
    assert mensaje(pag) == 'Correcto' and pag.locator('[data-siguiente]').count(), mensaje(pag)
    assert True in pag.evaluate('window.__rep'), 'la prueba sí mandó repeticiones'
    pag.click('[data-siguiente]')
    assert mensaje(pag) == ''
    print(nombre, 'OK elegir: Enter mantenido elige, pero no salta Siguiente')

    # Hasta el final: el último acierto ya deja el ejercicio hecho, antes de "Siguiente"
    while turno(pag):
        i, vez = turno(pag)
        el = f['ejercicio']['elementos'][int(i)]
        pag.click(f'[data-opcion]:text-is("{el["correcta"]}")')
        assert pag.locator('[data-siguiente]').count()
        if hecho(pag, fid):
            break
        pag.click('[data-siguiente]')
    assert turno(pag) and hecho(pag, fid), 'hecho al acertar el último, viendo "Correcto"'
    pag.reload()
    pag.wait_for_selector('[data-elemento]')
    assert hecho(pag, fid), 'sigue hecho al cerrar viendo "Correcto"'
    print(nombre, 'OK elegir: el último acierto guarda el ejercicio, aunque se cierre antes de Siguiente')


def probar_por_tanteo(pag, nombre, fid, boton):
    """Llevar a su valor y la cuadrícula: prueba opciones hasta acertar, contando los fallos."""
    pag.goto(f'{URL}#/{fid}/comparar')
    pag.wait_for_selector(boton)
    fallos, revisado_mantener, vistos = 0, False, 0
    while not pag.locator('[data-go=preguntas]').count():
        assert vistos < 400
        vistos += 1
        if pag.locator('[data-siguiente]').count():
            assert mensaje(pag) == 'Correcto', mensaje(pag)
            assert es_verde(pag, '[data-correcta]') and pag.locator('[data-correcta] svg').count()
            assert foco_siguiente(pag)
            assert pag.locator(f'{boton}:enabled').count() == 0
            era_ultimo = hecho(pag, fid)
            pag.keyboard.press('Enter')
            fin = pag.locator('[data-go=preguntas]').count() > 0
            assert era_ultimo == fin, ('hecho solo al acertar el último', era_ultimo, fin)
            assert fin or (mensaje(pag) == '' and not pag.locator('[data-correcta]').count()), mensaje(pag)
            continue
        b = pag.locator(f'{boton}:enabled')
        objetivo = b.nth(fallos % b.count())
        if not revisado_mantener and fallos >= 1:
            # Enter mantenido: una sola elección (si falla, un solo error) y nunca salta Siguiente
            objetivo.focus()
            antes = mensaje(pag)
            mantener_enter(pag)
            revisado_mantener = True
            if pag.locator('[data-siguiente]').count():
                assert mensaje(pag) == 'Correcto'
            else:
                fallos += 1
                assert mensaje(pag) and mensaje(pag) != 'Correcto', (antes, mensaje(pag))
            continue
        objetivo.click()
        if not pag.locator('[data-siguiente]').count():
            fallos += 1
            assert mensaje(pag) and 'Correcto' not in mensaje(pag)
    texto = pag.inner_text('main')
    esperado = f'Tuviste {fallos} {"errores" if fallos > 1 else "error"}' if fallos else 'Sin errores'
    assert esperado in texto, ('Enter repetido no cuenta errores de más', esperado, texto[:200])
    assert hecho(pag, fid)
    print(nombre, f'OK {fid}: verde, "Correcto", Siguiente con Enter, sin mensaje viejo; {fallos} fallos contados bien')


# ---------- 2. Orden ----------

def recorrer_preguntas(pag, ids):
    """Responde bien cada pregunta de las familias. Por cada una: clave, familia, orden mostrado y posición de la correcta."""
    serie = []
    for fid in ids:
        pag.goto(f'{URL}#/')  # la misma dirección dos veces seguidas no vuelve a empezar
        pag.goto(f'{URL}#/{fid}/preguntas')
        pag.wait_for_selector('[data-alt]:enabled, h2:has-text("Acertaste")')
        while pag.locator('[data-alt]').count():
            n = int(re.search(r'Pregunta (\d+)', pag.inner_text('main')).group(1))
            orden = tuple(pag.locator('[data-alt]').evaluate_all('e => e.map(b => +b.dataset.alt)'))
            textos = [re.sub(r'^[A-D]\s*', '', t) for t in pag.locator('[data-alt]').all_inner_texts()]
            k = CLAVE[n]
            serie.append({'clave': n, 'familia': fid, 'orden': orden, 'pos': orden.index(k),
                          'textos': textos, 'correcta': textos[orden.index(k)]})
            pag.click(f'[data-alt="{k}"]')
            pag.click('#siguiente')
            pag.wait_for_selector('[data-alt]:enabled, h2:has-text("Acertaste")')
    return serie


def recorrer_elegir(pag, ids):
    """Acierta cada elemento de los ejercicios "elegir", con su pregunta propia."""
    serie = []
    for fid in ids:
        f = DE_FICHA[fid]
        pag.goto(f'{URL}#/')  # la misma dirección dos veces seguidas no vuelve a empezar
        pag.goto(f'{URL}#/{fid}/comparar')
        pag.wait_for_selector('[data-elemento]')
        while turno(pag):
            i = int(turno(pag)[0])
            el = f['ejercicio']['elementos'][i]
            titulo = pag.inner_text('h2')
            assert titulo == el.get('pregunta', f['ejercicio']['pregunta']), (fid, titulo)
            textos = pag.locator('[data-opcion]').all_inner_texts()
            serie.append({'clave': (fid, i), 'familia': fid, 'orden': tuple(textos), 'pos': textos.index(el['correcta']),
                          'textos': textos, 'correcta': el['correcta']})
            pag.click(f'[data-opcion]:text-is("{el["correcta"]}")')
            pag.click('[data-siguiente]')
    return serie


MIN_VISITAS, MAX_VUELTAS = 4, 20


def visitar(pag, ids, recorrer):
    """
    Recorre las familias varias veces seguidas. Una familia se deja cuando cada una de sus
    preguntas tuvo al menos 4 visitas y salió en 2 órdenes distintos, o tras 20 vueltas.
    Devuelve la serie completa (en el orden en que se mostró) y los órdenes vistos de cada una.
    """
    serie, vistos, de_familia = [], defaultdict(list), defaultdict(set)
    pendientes = list(ids)
    for _ in range(MAX_VUELTAS):
        if not pendientes:
            break
        for x in recorrer(pag, pendientes):
            serie.append(x)
            vistos[x['clave']].append(x['orden'])
            de_familia[x['familia']].add(x['clave'])
        asentada = lambda k: len(vistos[k]) >= MIN_VISITAS and len(set(vistos[k])) >= 2
        pendientes = [f for f in pendientes if not all(map(asentada, de_familia[f]))]
    return serie, vistos


def sin_mover(serie, vistos):
    """
    Para las rachas, se exime lo que la app no puede mover: lo que nunca cambió de orden
    en la app, o cuya correcta es "Todas…"/"Ninguna…" (siempre al final).
    """
    fijas = {k for k, v in vistos.items() if len(set(v)) == 1}
    return [(x['pos'], x['clave'] in fijas or bool(VA_AL_FINAL.match(x['correcta']))) for x in serie], fijas


def probar_orden(pag, nombre):
    pag.goto(URL)
    pag.evaluate('localStorage.clear(); sessionStorage.clear()')
    pag.reload()
    abrir_temas(pag)
    ids = pag.locator('[data-familia]').evaluate_all('e => e.map(b => b.dataset.familia)')
    assert len(ids) == 39

    # Preguntas: la primera vuelta pasa por las 200 seguidas, de las 39 familias
    s, vistos = visitar(pag, ids, recorrer_preguntas)
    assert len({x['clave'] for x in s[:200]}) == 200 and len(vistos) == 200, len(vistos)
    rachas, fijas = sin_mover(s, vistos)
    # Solo 19, 27 y 83 (citan letras) mantienen siempre el mismo orden, visto en la app
    assert fijas == {19, 27, 83}, ('preguntas sin mezclar', sorted(fijas))
    assert all(len(vistos[n]) >= MIN_VISITAS for n in fijas), {n: len(vistos[n]) for n in fijas}
    assert min(len(v) for v in vistos.values()) >= MIN_VISITAS
    exentas = revisar_rachas(rachas, 'preguntas')
    cuatro = [x['pos'] for x in s
              if x['clave'] not in fijas and sum(not VA_AL_FINAL.match(t) for t in x['textos']) == 4]
    reparto = revisar_reparto(cuatro, 4, 'preguntas de 4')
    print(nombre, f'OK {len(s)} preguntas seguidas ({min(map(len, vistos.values()))} visitas o más a cada una de las 200): '
          f'solo 19, 27 y 83 mantienen su orden; sin 3 seguidas en la misma posición ({exentas} rachas, solo de '
          f'las que no se pueden mover); reparto de las de 4: {reparto}')

    # Elegir: ninguna queda sin mezclar
    s, vistos = visitar(pag, [i for i in ids if i in DE_FICHA], recorrer_elegir)
    total = sum(len(f['ejercicio']['elementos']) for f in FICHAS)
    assert len(vistos) == total, (len(vistos), total)
    rachas, fijas = sin_mover(s, vistos)
    assert not fijas, ('opciones de "elegir" sin mezclar', sorted(fijas))
    exentas = revisar_rachas(rachas, 'elegir')
    movibles = lambda x: sum(not VA_AL_FINAL.match(t) for t in x['textos'])
    n, _ = Counter(movibles(x) for x in s).most_common(1)[0]
    reparto = revisar_reparto([x['pos'] for x in s if movibles(x) == n and len(x['textos']) == n], n, f'elegir de {n}')
    propias = sum(1 for f in FICHAS for el in f['ejercicio']['elementos'] if 'pregunta' in el)
    print(nombre, f'OK {len(s)} elementos de "elegir" seguidos ({min(map(len, vistos.values()))} visitas o más a '
          f'cada uno de los {total}): todos se mezclan; sin 3 seguidas ({exentas} rachas solo de fijas); '
          f'reparto de los de {n} opciones: {reparto}; {propias} con pregunta propia')

    # El simulacro no usa la memoria de posiciones
    guardadas = pag.evaluate("sessionStorage.getItem('balotario-a1-posiciones')")
    pag.goto(f'{URL}#/simulacro')
    pag.click('[data-empezar]') if pag.locator('[data-empezar]').count() else None
    pag.wait_for_timeout(200)
    assert pag.evaluate("sessionStorage.getItem('balotario-a1-posiciones')") == guardadas
    print(nombre, 'OK el simulacro no toca la memoria de posiciones (azar puro)')


# ---------- 3 y 4. Símbolos y textos ----------

def preguntas_de(nombre_familia):
    return [n for n, p in Q.items() if p['familia'] == nombre_familia]


def probar_inicio(nav, ancho, alto, nombre):
    hoy = datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    antes = '2026-11-01T15:00:00.000Z'
    nom = {'velocidad': 'Límites de velocidad', 'ciclistas': 'Ciclistas, peatones y escolares',
           **{f['id']: f['nombre'] for f in FICHAS}}
    # Familias de 3 preguntas o más, para que los casos no se crucen
    f = [x['id'] for x in FICHAS if len(preguntas_de(x['nombre'])) >= 3]
    reg = lambda d, cuando=hoy: {'aciertos': 1, 'fallos': 0 if d else 1, 'ultima': cuando, 'diasBien': d}
    preguntas = {}

    def poner(fid, dias, cuando=hoy):
        for n, d in zip(preguntas_de(nom[fid]), dias):
            if d is not None:
                preguntas[str(n)] = reg(d, cuando)

    total = lambda fid: len(preguntas_de(nom[fid]))
    # (familia, días por pregunta, símbolo esperado, texto para lector, estado esperado o None)
    casos = [
        ('velocidad', [], 'pendiente', 'Sin empezar.', '9 preguntas del balotario, sin empezar'),
        ('ciclistas', [0], 'repasar', 'Tiene preguntas por repasar.', '9 preguntas\n1 por repasar'),
        (f[0], [1] * total(f[0]), 'respondida', 'Todas respondidas, ninguna por repasar.', None),
        (f[1], [2] * total(f[1]), 'dominada', 'Todas dominadas.', None),
        (f[2], [2] * (total(f[2]) - 1) + [0], 'repasar', 'Tiene preguntas por repasar.', None),
        (f[3], [2, 1], 'pendiente', 'Tiene preguntas sin responder.', None),
        (f[4], [2] + [1] * (total(f[4]) - 1), 'respondida', 'Todas respondidas, ninguna por repasar.', None),
        (f[5], [0] + [2] * (total(f[5]) - 1), 'repasar', 'Tiene preguntas por repasar.', None),
    ]
    for fid, dias, *_ in casos:
        poner(fid, dias, antes if fid == f[4] else hoy)
    avance = {'version': 2, 'preguntas': preguntas, 'ejercicios': {'velocidad': True}, 'rondas': {}}
    capturas = []
    for modo in ('light', 'dark'):
        pag = nav.new_page(viewport={'width': ancho, 'height': alto}, color_scheme=modo)
        errores = []
        pag.on('pageerror', lambda e: errores.append(str(e)))
        pag.goto(URL)
        pag.evaluate('([k, v]) => localStorage.setItem(k, JSON.stringify(v))', [AV, avance])
        pag.reload()
        abrir_temas(pag)
        assert pag.inner_text('[data-regla]') == REGLA, pag.inner_text('[data-regla]')
        leyenda = pag.locator('[data-leyenda] li').all_inner_texts()
        assert leyenda == ['Hay por repasar', 'Falta responder', 'Todas respondidas', 'Todas dominadas'], leyenda
        assert pag.locator('[data-leyenda] svg').count() == 4
        formas = set()
        for fid, dias, simbolo, lector, estado in casos:
            fila = pag.locator(f'[data-familia="{fid}"]')
            s = fila.locator('[data-simbolo]')
            assert s.get_attribute('data-simbolo') == simbolo, (fid, s.get_attribute('data-simbolo'), simbolo)
            assert s.locator('.sr-only').inner_text() == lector, (fid, lector)
            assert lector in fila.evaluate('b => b.textContent'), 'el lector lo lee dentro del botón'
            if estado:
                assert fila.locator('[data-estado]').inner_text() == estado, (fid, fila.locator('[data-estado]').inner_text())
            formas.add((simbolo, s.locator('svg').get_attribute('class').split()[1]))
            # Pequeño, a la derecha, centrado en vertical y dentro de los márgenes
            b, i = fila.bounding_box(), s.locator('svg').bounding_box()
            assert 18 <= i['width'] <= 28, (fid, i)
            assert b['x'] + b['width'] - 30 <= i['x'] + i['width'] <= b['x'] + b['width'] - 8, (fid, b, i)
            assert abs((i['y'] + i['height'] / 2) - (b['y'] + b['height'] / 2)) <= 2, (fid, b, i)
            # Contraste del símbolo con el fondo de la fila, en claro y oscuro
            contraste = s.locator('svg').evaluate("""svg => {
                const rgb = c => c.match(/[\\d.]+/g).slice(0, 3).map(Number)
                const lum = c => { const v = rgb(c).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4 });
                    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] }
                const a = lum(getComputedStyle(svg).color), b = lum(getComputedStyle(svg.closest('button')).backgroundColor)
                return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) }""")
            assert contraste >= 4.5, (fid, modo, contraste)
        assert {x for _, x in formas} == {'lucide-x', 'lucide-clock', 'lucide-check', 'lucide-check-check'}, formas
        # Textos: aprendidas de hoy -> "repásalas mañana"; de otro día -> "toca repasar"
        t0 = pag.locator(f'[data-familia="{f[0]}"] [data-estado]').inner_text()
        assert t0 == f'{total(f[0])} preguntas\n{total(f[0])} aprendidas: repásalas mañana', t0
        t4 = pag.locator(f'[data-familia="{f[4]}"] [data-estado]').inner_text()
        assert t4 == f'Dominas 1 de {total(f[4])}\n{total(f[4]) - 1} aprendidas: toca repasar', t4
        assert 'en camino' not in pag.inner_text('main')
        temas = ' '.join(pag.locator('[data-estado-tema]').all_inner_texts())
        assert 'aprendidas' in temas and 'mañana' not in temas, temas
        # No pierde el avance
        g = pag.evaluate(f"JSON.parse(localStorage.getItem('{AV}'))")
        assert g == avance, 'el avance guardado no cambia'
        captura = f'{nombre}-inicio-{modo}.png'
        pag.screenshot(path=f'{CAPTURAS}/{captura}', full_page=True)
        capturas.append(captura)
        assert not errores, errores
        pag.close()
    print(nombre, 'capturas en', CAPTURAS)
    print(nombre, 'OK los 4 símbolos y sus prioridades, lector, posición y contraste en claro y oscuro; leyenda')
    print(nombre, 'OK textos: regla de dos niveles, "repásalas mañana", "toca repasar", sin "en camino"')


with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, nombre in ((390, 844, 'celular'), (1280, 800, 'pc')):
        pag = nav.new_page(viewport={'width': ancho, 'height': alto})
        errores = []
        pag.on('pageerror', lambda e: errores.append(str(e)))
        pag.goto(URL)
        pag.evaluate('localStorage.clear(); sessionStorage.clear()')
        # Un avance previo que no debe perderse
        previo = {'version': 2, 'preguntas': {'1': {'aciertos': 3, 'fallos': 1, 'ultima': '2026-12-01T15:00:00.000Z', 'diasBien': 2}},
                  'ejercicios': {}, 'rondas': {}}
        pag.evaluate('([k, v]) => localStorage.setItem(k, JSON.stringify(v))', [AV, previo])
        pag.reload()
        probar_elegir(pag, nombre)
        probar_por_tanteo(pag, nombre, 'velocidad', '[data-valor]')
        probar_por_tanteo(pag, nombre, 'ciclistas', '[data-casilla]')
        g = pag.evaluate(f"JSON.parse(localStorage.getItem('{AV}'))")
        assert g['preguntas']['1'] == previo['preguntas']['1'] and len(g['preguntas']) == 1, 'no pierde el avance'
        assert set(g['ejercicios']) == {FICHAS[0]['id'], 'velocidad', 'ciclistas'}, g['ejercicios']
        print(nombre, 'OK el avance anterior sigue igual; los 3 ejercicios quedaron hechos')
        probar_orden(pag, nombre)
        assert not errores, errores
        pag.close()
        probar_inicio(nav, ancho, alto, nombre)
    nav.close()
print('Todo bien')
