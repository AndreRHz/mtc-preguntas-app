# Practica tu balotario A-I

App web para aprender las 200 preguntas del examen de conocimientos de la licencia A-I (Perú). Cuando fallas, muestra la regla completa y no solo la respuesta correcta.

**Abrir la app:** https://andrerhz.github.io/mtc-preguntas-app/

Proyecto independiente, sin relación con el MTC. Las preguntas salen del [balotario publicado en gob.pe](https://www.gob.pe/institucion/mtc/informes-publicaciones/1928110-examen-de-conocimientos-para-postulantes-a-licencias-de-conducir) (versión de enero de 2018). Tu avance se guarda solo en tu navegador: no hay cuentas ni servidor. Si encuentras un error, [repórtalo en Issues](https://github.com/AndreRHz/mtc-preguntas-app/issues).

## Qué tiene
- Las 200 preguntas en 9 temas y 39 familias. Cada familia tiene una ficha, un ejercicio para comparar y sus preguntas.
- Simulacro del examen, como el real: 40 preguntas, 40 minutos y 35 para aprobar. Sin volver atrás ni pasar sin responder. Dos modos: "Al azar" y "Equilibrado".
- Se puede instalar en el celular, funciona sin internet tras la primera visita y permite guardar y restaurar una copia del avance.

## Abrir la app en tu computador
Necesita Node.js.

```
cd app
npm install
npm run dev
```

Abre la dirección que aparece (normalmente http://localhost:5173/). Para la versión final: `npm run build` y luego `npm run preview`.

El plan y el siguiente paso están en [docs/task_plan.md](docs/task_plan.md).

## Publicación
Cada push a `main` compila `app/` y publica `app/dist` en GitHub Pages, con el flujo `.github/workflows/publicar.yml`. Antes, una sola vez, en GitHub: **Settings > Pages > Build and deployment > Source: GitHub Actions**. El avance de los usuarios no se pierde al publicar una versión nueva: la app avisa "Hay una versión nueva" y espera a que toquen "Actualizar".

## Carpetas
| Carpeta | Contenido |
|---|---|
| `datos/` | Las 200 preguntas, las 39 familias, las fichas, los dibujos, las 67 imágenes y el PDF original |
| `docs/` | Plan, decisiones y avance |
| `app/` | La app (React, TypeScript, Vite, Tailwind y shadcn/ui) |
| `prototipo/` | Primera versión de prueba, en un solo archivo HTML |
| `scripts/` | Pasos que convierten el PDF en datos e imágenes, del 1 al 7 |
| `pruebas/` | Pruebas automáticas de los datos y de la app |
| `.github/workflows/` | Publicación en GitHub Pages |

## Volver a generar los datos
Solo hace falta si cambia el PDF o una familia. Necesita Python; mejor en un entorno virtual del proyecto (`.venv`), para no tocar el Python del sistema.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
python scripts/1_extraer_preguntas.py
python scripts/2_asignar_familias.py
python scripts/3_recortar_imagenes.py
python scripts/4_armar_prototipo.py
python scripts/5_imagenes_app.py
python scripts/6_iconos.py
python scripts/7_imagen_compartir.py
```

`7_imagen_compartir.py` hace la imagen que se ve al compartir el enlace y usa la fuente de `app/node_modules`: antes, `npm install` en `app/`.

## Pruebas
Necesitan Playwright con Chromium (ver arriba).
- Sin abrir la app: `python pruebas/validar_fichas.py`.
- Con la app abierta (`npm run dev` o `npm run preview`), con su dirección, por ejemplo `http://localhost:5173/`:
  - `python pruebas/probar_app.py URL`
  - `python pruebas/probar_fichas.py URL`
  - `python pruebas/probar_dias.py URL`
  - `python pruebas/probar_inicio.py URL`
  - `python pruebas/probar_simulacro.py URL`
  - `python pruebas/probar_comparar.py URL`
- Solo con `npm run dev`: `python pruebas/probar_sorteo.py URL`.
- Tras `npm run build`: `python pruebas/probar_pwa.py` (sirve la app desde una subcarpeta por su cuenta).
- Prototipo: `python pruebas/probar_prototipo.py`.
