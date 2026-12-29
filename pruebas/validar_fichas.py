"""Valida datos/fichas/senales-verticales.json sin abrir la app.

Uso: python pruebas/validar_fichas.py [ruta del JSON]
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(RAIZ / p, encoding='utf-8'))
FICHAS = leer(sys.argv[1] if len(sys.argv) > 1 else 'datos/fichas/senales-verticales.json')
PREGUNTAS = {p['n']: p for p in leer('datos/preguntas.json')}
LISTA = {f['familia']: f for f in leer('datos/familias.json')}
IMAGENES = {int(p.stem) for p in (RAIZ / 'datos/imagenes').glob('*.png')}
EN_APP = {int(p.stem) for p in (RAIZ / 'app/public/img').glob('*.png')}
YA_EN_LA_APP = {'velocidad', 'ciclistas'}

errores = []
error = lambda *x: errores.append(' | '.join(map(str, x)))


def imagen(familia, donde, n):
    if not isinstance(n, int):
        error(familia, donde, 'imagen no es un número', n)
    elif n not in IMAGENES:
        error(familia, donde, f'la imagen {n} no está en datos/imagenes')
    elif n not in EN_APP:
        error(familia, donde, f'la imagen {n} no está en app/public/img (ejecuta scripts/5_imagenes_app.py)')


ids_familia = set()
total = 0
for f in FICHAS['familias']:
    fid = f['id']
    if fid in ids_familia or fid in YA_EN_LA_APP:
        error(fid, 'id de familia repetido')
    ids_familia.add(fid)

    listada = LISTA.get(f['nombre'])
    if not listada:
        error(fid, 'el nombre no está en datos/familias.json', f['nombre'])
        continue
    if listada['tema'] != FICHAS['tema']:
        error(fid, 'tema distinto al de familias.json', listada['tema'])
    preguntas = sorted(n for n, p in PREGUNTAS.items() if p['familia'] == f['nombre'])
    if preguntas != sorted(listada['preguntas']):
        error(fid, 'preguntas distintas en preguntas.json y familias.json', preguntas, listada['preguntas'])
    total += len(preguntas)

    # Ficha
    if f['ficha']['tipo'] != 'senales':
        error(fid, 'tipo de ficha', f['ficha']['tipo'])
    ids = set()
    for g in f['ficha']['grupos']:
        for campo in ('id', 'titulo', 'idea'):
            if not g.get(campo):
                error(fid, 'grupo sin', campo)
        if g['id'] in ids:
            error(fid, 'id repetido', g['id'])
        ids.add(g['id'])
        if not g['senales']:
            error(fid, g['id'], 'grupo sin señales')
        for s in g['senales']:
            for campo in ('id', 'dibujo', 'significa'):
                if not s.get(campo):
                    error(fid, g['id'], 'señal sin', campo)
            if s['id'] in ids:
                error(fid, 'id repetido', s['id'])
            ids.add(s['id'])
            if 'img' in s:
                imagen(fid, f'señal {s["id"]}', s['img'])
    for n in f['portada']:
        imagen(fid, 'portada', n)

    # Ejercicio
    e = f['ejercicio']
    if e['tipo'] != 'elegir':
        error(fid, 'tipo de ejercicio', e['tipo'])
    for campo in ('pregunta', 'fin'):
        if not e.get(campo):
            error(fid, 'ejercicio sin', campo)
    for k, el in enumerate(e['elementos']):
        donde = f'ejercicio {k + 1}'
        if ('img' in el) == ('texto' in el):
            error(fid, donde, 'debe tener imagen o texto, uno de los dos')
        if 'img' in el:
            imagen(fid, donde, el['img'])
        if el['correcta'] not in el['opciones']:
            error(fid, donde, 'la respuesta correcta no está entre las opciones', el['correcta'])
        if len(set(el['opciones'])) != len(el['opciones']) or len(el['opciones']) < 2:
            error(fid, donde, 'opciones repetidas o insuficientes', el['opciones'])
        if not el.get('pista'):
            error(fid, donde, 'sin pista')

    # Preguntas: explicación y resaltado
    for n in preguntas:
        if not f['explicaciones'].get(str(n)):
            error(fid, n, 'pregunta sin explicación')
        marcas = f['resaltar'].get(str(n))
        if not marcas:
            error(fid, n, 'pregunta sin resaltado')
        for r in marcas or []:
            if r not in ids:
                error(fid, n, 'resalta un id que no existe', r)
    sobran = {int(n) for n in [*f['explicaciones'], *f['resaltar']]} - set(preguntas)
    if sobran:
        error(fid, 'explicaciones o resaltados de preguntas de otra familia', sorted(sobran))

if len(FICHAS['familias']) != 10:
    error('se esperaban 10 familias', len(FICHAS['familias']))
if total != 57:
    error('se esperaban 57 preguntas', total)

if errores:
    print('\n'.join(errores))
    sys.exit(f'{len(errores)} errores')
print(f'OK: {len(FICHAS["familias"])} familias y {total} preguntas, todo en orden')
