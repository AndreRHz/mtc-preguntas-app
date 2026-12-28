# Guía para trabajar en este proyecto

## Al empezar
Lee `docs/task_plan.md` (siguiente paso), `docs/findings.md` (decisiones) y `docs/progress.md` (avance). Al terminar, actualízalos.

## Qué es
PWA en español para aprender las 200 preguntas del balotario A-I del MTC. Al fallar, se muestra la ficha de la familia completa con el error resaltado.

## Reglas
- La app es solo para el examen. Enseña la clave del balotario aunque la norma vigente sea otra, y no muestres valores "al manejar". Si la norma cambió, anótalo en `docs/findings.md` solo como referencia interna.
- No inventes normas. Cada ficha necesita una fuente, anotada en `docs/findings.md`.
- Las alternativas se mezclan, pero "Todas…" y "Ninguna…" van al final. Si una alternativa cita letras, no mezcles esa pregunta.
- El simulacro no da ayudas: 40 preguntas, 40 minutos, 35 para aprobar.
- Textos cortos y claros, en español de Perú.
- Sin cuentas ni servidor en la primera versión.

## Datos
- `datos/preguntas.json`: `n`, `tema`, `familia`, `q`, `alts`, `clave`, `img`, `senal`, `fijo`, `nota`.
- `datos/familias.json`: las 39 familias, con la idea y el ejercicio.
- `datos/imagenes/NNN.png`: la imagen de la pregunta NNN.
- No edites a mano los JSON: cambia `scripts/2_asignar_familias.py` y vuelve a ejecutarlo.

## App
React, TypeScript, Vite, Tailwind y shadcn/ui, en `app/`.
- Cada familia es solo datos, en `app/src/familias/`. Los ejercicios están en `app/src/componentes/ejercicios/`.
- Para una familia nueva con un ejercicio existente, no escribas código: agrega su archivo y súmala en `familias/index.ts`.
- Las imágenes de `app/public/img/` las genera `scripts/5_imagenes_app.py`.
- Pruebas, con la app abierta: `python pruebas/probar_app.py URL` (recorrido en celular y PC) y `python pruebas/probar_dias.py URL` (días distintos, ronda guardada y conversión del avance).
- Si cambias el formato del avance, sube `version` en `app/src/lib/avance.ts` y convierte lo guardado sin perder datos.

## Git
Commits pequeños, en español, que digan qué cambió. No subas claves ni archivos `.env`.
