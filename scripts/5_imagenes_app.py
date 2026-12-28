"""Prepara las imágenes de la app en app/public/img/.

Copia las 67 imágenes de datos/imagenes/. A las señales de RECORTAR les quita
el código impreso debajo (P-46A…) y el fondo blanco, como en el prototipo.
La lista es explícita: hay imágenes sin código debajo y el recorte automático
las dañaría.
"""
from collections import deque
from pathlib import Path
import shutil

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
ORIGEN = RAIZ / 'datos/imagenes'
DESTINO = RAIZ / 'app/public/img'

# Ciclistas, peatones y escolares (P-46, P-48 y P-49): tienen el código debajo.
RECORTAR = [120, 121, 122, 123, 124, 125, 126, 127, 128]


def recortar(origen: Path, destino: Path) -> None:
    im = Image.open(origen).convert('RGB')
    oscuro = np.array(im).min(axis=2) < 200
    filas = oscuro.sum(axis=1) > 0
    y = len(filas) - 1
    while not filas[y]:  # blanco al final
        y -= 1
    while filas[y]:  # sube por el código
        y -= 1
    while not filas[y]:  # espacio entre señal y código
        y -= 1
    cols = np.where((np.array(im).min(axis=2)[: y + 1] < 235).any(axis=0))[0]
    im = im.crop((cols[0], 0, cols[-1] + 1, y + 1)).convert('RGBA')
    p = np.array(im)
    # El blanco que toca el borde se vuelve transparente.
    h, w = p.shape[:2]
    blanco = p[:, :, :3].min(axis=2) > 215
    visto = np.zeros((h, w), bool)
    cola = deque([(i, j) for i in range(h) for j in (0, w - 1)] + [(i, j) for j in range(w) for i in (0, h - 1)])
    while cola:
        i, j = cola.popleft()
        if 0 <= i < h and 0 <= j < w and blanco[i, j] and not visto[i, j]:
            visto[i, j] = True
            cola.extend([(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)])
    p[visto, 3] = 0
    Image.fromarray(p).save(destino)


DESTINO.mkdir(parents=True, exist_ok=True)
copiadas = 0
for f in sorted(ORIGEN.glob('*.png')):
    if int(f.stem) in RECORTAR:
        recortar(f, DESTINO / f.name)
    else:
        shutil.copyfile(f, DESTINO / f.name)
        copiadas += 1
print(f'{len(RECORTAR)} recortadas y {copiadas} copiadas en {DESTINO}')
