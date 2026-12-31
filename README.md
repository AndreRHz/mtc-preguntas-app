# Practica tu balotario A-I

App web para aprender las 200 preguntas del examen de conocimientos de la licencia A-I (Perú). Cuando fallas, muestra la regla completa y no solo la respuesta correcta.

Proyecto independiente, sin relación con el MTC. Las preguntas salen del [balotario publicado en gob.pe](https://www.gob.pe/institucion/mtc/informes-publicaciones/1928110-examen-de-conocimientos-para-postulantes-a-licencias-de-conducir).

## Estado
La app tiene las 39 familias y las 200 preguntas del balotario, en 9 temas, y un simulacro del examen: 40 preguntas, 40 minutos y 35 para aprobar. Se puede instalar, funciona sin internet tras la primera visita y permite guardar una copia del avance. El prototipo anterior sigue en `prototipo/index.html`.

## Abrir la app
Necesita Node.js.

```
cd app
npm install
npm run dev
```

Abre la dirección que aparece (normalmente http://localhost:5173/). Para la versión final: `npm run build` y luego `npm run preview`.

El plan y el siguiente paso están en [docs/task_plan.md](docs/task_plan.md).

## Carpetas
| Carpeta | Contenido |
|---|---|
| `datos/` | Las 200 preguntas, las 39 familias, las 67 imágenes y el PDF original |
| `docs/` | Plan, decisiones y avance |
| `app/` | La app (React, TypeScript, Vite, Tailwind y shadcn/ui) |
| `prototipo/` | Primera versión de prueba, en un solo archivo HTML |
| `scripts/` | Pasos que convierten el PDF en datos, en orden del 1 al 4 |
| `pruebas/` | Recorrido automático del prototipo |

## Volver a generar los datos
Solo hace falta si cambia el PDF o una familia. Necesita Python.

```
pip install -r requirements.txt
python scripts/1_extraer_preguntas.py
python scripts/2_asignar_familias.py
python scripts/3_recortar_imagenes.py
python scripts/4_armar_prototipo.py
python scripts/5_imagenes_app.py
python scripts/6_iconos.py
```

Para las pruebas automáticas, instala antes el navegador con `playwright install chromium`. Prototipo: `python pruebas/probar_prototipo.py`. App: `python pruebas/validar_fichas.py` (sin abrir la app) y, con la app abierta, `python pruebas/probar_app.py URL`, `python pruebas/probar_fichas.py URL` `python pruebas/probar_dias.py URL`, `python pruebas/probar_inicio.py URL` `python pruebas/probar_simulacro.py URL` y `python pruebas/probar_comparar.py URL`, y con `npm run dev`, `python pruebas/probar_sorteo.py URL`, con la dirección de la app (por ejemplo http://localhost:5173/). Tras `npm run build`: `python pruebas/probar_pwa.py` (sirve la app desde una subcarpeta por su cuenta).
