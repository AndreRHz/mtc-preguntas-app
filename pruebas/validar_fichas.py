"""Valida los JSON de datos/fichas/ sin abrir la app.

Revisa en cada archivo: cobertura (cada familia del tema, con todas sus
preguntas), ids, imágenes, dibujos (ilus), opciones, explicaciones y resaltados.
Entre archivos: que no se repitan ids de familia y que la app cargue todos.
Sin rutas, también la app entera: las 39 familias de familias.json y las 200
preguntas, cada una en una sola familia.

Uso: python pruebas/validar_fichas.py [rutas de JSON]   (sin rutas: todos)
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
leer = lambda p: json.load(open(RAIZ / p, encoding='utf-8'))
TODOS = sorted((RAIZ / 'datos/fichas').glob('*.json'))
ARCHIVOS = [Path(a) for a in sys.argv[1:]] or TODOS
PREGUNTAS = {p['n']: p for p in leer('datos/preguntas.json')}
LISTA = {f['familia']: f for f in leer('datos/familias.json')}
IMAGENES = {int(p.stem) for p in (RAIZ / 'datos/imagenes').glob('*.png')}
EN_APP = {int(p.stem) for p in (RAIZ / 'app/public/img').glob('*.png')}
ILUS = {p.stem for p in (RAIZ / 'datos/ilustraciones').glob('*.svg')}
# Familias escritas en app/src/familias/*.ts, no en un JSON
YA_EN_LA_APP = {'velocidad': 'Límites de velocidad', 'ciclistas': 'Ciclistas, peatones y escolares'}
CARGA = (RAIZ / 'app/src/familias/fichas.ts').read_text(encoding='utf-8')

errores = []
error = lambda *x: errores.append(' | '.join(map(str, x)))


def imagen(familia, donde, n):
    if not isinstance(n, int):
        error(familia, donde, 'imagen no es un número', n)
    elif n not in IMAGENES:
        error(familia, donde, f'la imagen {n} no está en datos/imagenes')
    elif n not in EN_APP:
        error(familia, donde, f'la imagen {n} no está en app/public/img (ejecuta scripts/5_imagenes_app.py)')


def dibujo(familia, donde, nombre):
    if not isinstance(nombre, str) or nombre not in ILUS:
        error(familia, donde, f'el dibujo {nombre!r} no está en datos/ilustraciones')


ids_familia = {k: 'app/src/familias' for k in YA_EN_LA_APP}


def revisar_familia(f, FICHAS):
    fid = f['id']
    if fid in ids_familia:
        error(fid, 'id de familia repetido', ids_familia[fid], FICHAS['_archivo'])
    ids_familia[fid] = FICHAS['_archivo']

    listada = LISTA.get(f['nombre'])
    if not listada:
        error(fid, 'el nombre no está en datos/familias.json', f['nombre'])
        return 0
    if listada['tema'] != FICHAS['tema']:
        error(fid, 'tema distinto al de familias.json', listada['tema'])
    preguntas = sorted(n for n, p in PREGUNTAS.items() if p['familia'] == f['nombre'])
    if preguntas != sorted(listada['preguntas']):
        error(fid, 'preguntas distintas en preguntas.json y familias.json', preguntas, listada['preguntas'])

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
        for s in g.get('senales', []):
            for campo in ('id', 'dibujo', 'significa'):
                if not s.get(campo):
                    error(fid, g['id'], 'señal sin', campo)
            if s['id'] in ids:
                error(fid, 'id repetido', s['id'])
            ids.add(s['id'])
            if 'img' in s and 'ilus' in s:
                error(fid, s['id'], 'señal con imagen y dibujo a la vez')
            if 'img' in s:
                imagen(fid, f'señal {s["id"]}', s['img'])
            if 'ilus' in s:
                dibujo(fid, f'señal {s["id"]}', s['ilus'])
    if not f['portada']:
        error(fid, 'portada vacía')
    for n in f['portada']:
        (dibujo if isinstance(n, str) else imagen)(fid, 'portada', n)

    # Ejercicio
    e = f['ejercicio']
    if e['tipo'] != 'elegir':
        error(fid, 'tipo de ejercicio', e['tipo'])
    for campo in ('pregunta', 'fin'):
        if not e.get(campo):
            error(fid, 'ejercicio sin', campo)
    for k, el in enumerate(e['elementos']):
        donde = f'ejercicio {k + 1}'
        if sum(k in el for k in ('img', 'ilus', 'texto')) != 1:
            error(fid, donde, 'debe tener imagen, dibujo o texto: uno solo')
        if 'img' in el:
            imagen(fid, donde, el['img'])
        if 'ilus' in el:
            dibujo(fid, donde, el['ilus'])
        if el['correcta'] not in el['opciones']:
            error(fid, donde, 'la respuesta correcta no está entre las opciones', el['correcta'])
        if len(set(el['opciones'])) != len(el['opciones']) or len(el['opciones']) < 2:
            error(fid, donde, 'opciones repetidas o insuficientes', el['opciones'])
        if not el.get('pista'):
            error(fid, donde, 'sin pista')
        # Pregunta propia: si está, reemplaza a la del ejercicio
        if 'pregunta' in el and (not isinstance(el['pregunta'], str) or not el['pregunta'].strip()):
            error(fid, donde, 'pregunta propia vacía')
        extra = set(el) - {'img', 'ilus', 'texto', 'pregunta', 'correcta', 'opciones', 'pista'}
        if extra:
            error(fid, donde, 'campos desconocidos', sorted(extra))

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
    return len(preguntas)


def revisar_archivo(ruta):
    FICHAS = json.load(open(ruta, encoding='utf-8'))
    FICHAS['_archivo'] = ruta.name
    for campo in ('tema', 'fuente', 'familias'):
        if not FICHAS.get(campo):
            error(ruta.name, 'falta', campo)
    total = sum(revisar_familia(f, FICHAS) for f in FICHAS.get('familias', []))
    # Cobertura: están todas las familias del tema (salvo las escritas en .ts)
    del_tema = {n for n, f in LISTA.items() if f['tema'] == FICHAS.get('tema')} - set(YA_EN_LA_APP.values())
    faltan = del_tema - {f['nombre'] for f in FICHAS.get('familias', [])}
    if faltan:
        error(ruta.name, 'faltan familias del tema', sorted(faltan))
    if not del_tema:
        error(ruta.name, 'ninguna familia de familias.json tiene el tema', FICHAS.get('tema'))
    if ruta.resolve().parent == (RAIZ / 'datos/fichas') and f"'{ruta.name}'" not in CARGA:
        error(ruta.name, 'la app no lo carga: súmalo en ARCHIVOS de app/src/familias/fichas.ts')
    return len(FICHAS.get('familias', [])), total


resumen = []
for ruta in ARCHIVOS:
    familias, total = revisar_archivo(ruta)
    resumen.append(f'{ruta.name}: {familias} familias y {total} preguntas')
if not sys.argv[1:]:
    # La app entera: cada pregunta, en una sola familia
    de = {}
    for ruta in TODOS:
        for f in json.load(open(ruta, encoding='utf-8'))['familias']:
            for n in {int(n) for n in [*f['explicaciones'], *f['resaltar']]}:
                de.setdefault(n, []).append(f['id'])
    for fid, nombre in YA_EN_LA_APP.items():
        for n, p in PREGUNTAS.items():
            if p['familia'] == nombre:
                de.setdefault(n, []).append(fid)
    if faltan := sorted(set(PREGUNTAS) - set(de)):
        error('preguntas que no están en ninguna familia de la app', faltan)
    for n, fams in sorted(de.items()):
        if len(fams) > 1:
            error(n, 'pregunta en más de una familia', fams)
    if set(ids_familia) and len(ids_familia) != len(LISTA):
        error('la app tiene', len(ids_familia), 'familias; familias.json tiene', len(LISTA))
    resumen.append(f'la app: {len(ids_familia)} familias y {len(de)} preguntas, cada una en una sola familia')
    for nombre in sorted(set(re.findall(r"'([\w-]+\.json)'", CARGA)) - {r.name for r in TODOS}):
        error(nombre, 'fichas.ts lo carga, pero no está en datos/fichas')

if errores:
    print('\n'.join(errores))
    sys.exit(f'{len(errores)} errores')
print('OK, todo en orden:', '; '.join(resumen))
