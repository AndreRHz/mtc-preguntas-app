"""Prueba el sorteo del simulacro equilibrado, 2000 veces, con el código de la app.

Importa `app/src/lib/simulacro.ts` en el navegador desde un servidor de desarrollo
(`npm run dev`: sirve los módulos uno por uno) y llama a `sortearEquilibrado`.
En cada sorteo: 40 preguntas sin repetir, y cada tema y cada familia con su
tamaño ÷ 5, redondeado hacia abajo o hacia arriba. Además: las 40 salen
mezcladas (no agrupadas por tema), todas las preguntas salen alguna vez, el
inicio de la lista cambia, y el modo "azar" sigue siendo 40 cualquiera.

Uso: python pruebas/probar_sorteo.py URL_DEV   (por ejemplo http://localhost:5173/)
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:5173/'
RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(p, encoding='utf-8'))
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
TEMA_DE = {f['familia']: f['tema'] for f in leer(RAIZ / 'datos/familias.json')}
VECES = 2000

grupos = {
    'tema': lambda n: TEMA_DE[Q[n]['familia']],
    'familia': lambda n: Q[n]['familia'],
}
tamano = {g: Counter(f(n) for n in Q) for g, f in grupos.items()}

with sync_playwright() as p:
    nav = p.chromium.launch()
    pag = nav.new_page()
    errores = []
    pag.on('pageerror', lambda e: errores.append(str(e)))
    pag.goto(URL)
    pag.wait_for_selector('main')
    sorteos, azar, intento = pag.evaluate("""async veces => {
        const m = await import('/src/lib/simulacro.ts')
        const s = []
        for (let k = 0; k < veces; k++) s.push(m.sortearEquilibrado())
        const a = []
        for (let k = 0; k < 200; k++) a.push(m.sortear('azar'))
        return [s, a, m.nuevoIntento(Date.now(), 'equilibrado')]
    }""", VECES)
    nav.close()

assert not errores, errores
assert len(sorteos) == VECES
vistas = Counter()
agrupados = 0
for k, s in enumerate(sorteos):
    assert len(s) == 40 == len(set(s)) and set(s) <= set(Q), (k, s)
    for g, f in grupos.items():
        salio = Counter(f(n) for n in s)
        for nombre, total in tamano[g].items():
            assert salio[nombre] in (math.floor(total / 5), math.ceil(total / 5)), (k, g, nombre, total, salio[nombre])
    vistas.update(s)
    # Agrupadas por tema: cada tema en un solo tramo seguido
    temas = [grupos['tema'](n) for n in s]
    tramos = [t for j, t in enumerate(temas) if j == 0 or t != temas[j - 1]]
    agrupados += len(tramos) == len(set(tramos))
print(f'OK {VECES} sorteos equilibrados: 40 sin repetir, cada tema y familia con su tamaño ÷ 5, redondeado')
for g in grupos:
    print(f'   {len(tamano[g])} {g}s, por ejemplo:',
          ', '.join(f'{n} ({t} -> {math.floor(t / 5)} o {math.ceil(t / 5)})' for n, t in list(tamano[g].items())[:3]))

assert agrupados == 0, ('salieron agrupadas por tema', agrupados)
assert len(vistas) == 200 and min(vistas.values()) > VECES * 0.12, ('todas salen alguna vez', len(vistas), min(vistas.values()))
distintos = len({tuple(sorted(s)) for s in sorteos})
assert distintos > VECES * 0.99, ('los sorteos cambian', distintos)
print(f'OK mezcladas (ninguna agrupada por tema); las 200 salen (la que menos, {min(vistas.values())} veces); '
      f'{distintos} sorteos distintos')

assert all(len(a) == 40 == len(set(a)) for a in azar)
fuera = sum(1 for a in azar
            if any(Counter(grupos['tema'](n) for n in a)[t] not in (math.floor(s / 5), math.ceil(s / 5))
                   for t, s in tamano['tema'].items()))
assert fuera > 0, 'al azar no está forzado a la proporción'
assert intento['modo'] == 'equilibrado' and len(intento['preguntas']) == 40
print(f'OK "Al azar" sigue siendo 40 cualquiera ({fuera} de 200 fuera de la proporción por tema); '
      'el intento guarda el modo')
print('Todo bien')
