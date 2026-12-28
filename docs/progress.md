# Avance

## 28 de diciembre de 2026
Hecho
- Extraídas las 200 preguntas con 4 alternativas y clave.
- Propuestas 39 familias en 9 temas.
- Creada la hoja de revisión.

Comprobado
- Las 200 preguntas están, sin repetidas, cada una en una sola familia.
- Todas tienen 4 alternativas y una clave de la a a la d.

Sin comprobar
- Respuestas contra el reglamento vigente, salvo la 54 y la 55.
- Clasificación en familias: es propuesta, falta la revisión de Christian.

## 28 de diciembre de 2026, segunda parte
Hecho
- Christian aprobó las 39 familias sin cambios.
- Recortadas las 67 imágenes, cada una asociada a su pregunta.
- Creada la página de prueba con 2 familias y 18 preguntas.

Comprobado
- Recorrido completo de las dos familias en tamaño celular y computadora, sin errores.
- Una pregunta fallada vuelve hasta que se acierta.
- Límites máximos de velocidad vigentes, contrastados con notas de prensa. El mínimo (la mitad del máximo) sale solo del balotario.

Sin comprobar
- Uso en el celular real de Christian.
- Si el método ayuda a recordar.

## 28 de diciembre de 2026, tercera parte
Hecho
- La app muestra "Examen" y "Al manejar" en los límites de velocidad.
- Proyecto ordenado en una carpeta y con Git.
- Los 4 scripts se ejecutan desde el proyecto y generan los mismos datos.

Comprobado
- El simulador oficial coincide con el balotario en 6 preguntas de velocidad.
- La prueba automática pasa en tamaño celular y computadora.

## 28 de diciembre de 2026, cuarta parte
Hecho
- App en `app/` con React, TypeScript, Vite, Tailwind y shadcn/ui, con las 2 familias del prototipo y el mismo flujo: ficha, comparar y preguntas.
- Familias como datos y dos ejercicios reutilizables.
- Avance por pregunta con aciertos, fallos y fecha, y número de versión.
- `scripts/5_imagenes_app.py`: 9 señales recortadas y 58 imágenes copiadas.
- `pruebas/probar_app.py`: recorrido automático de la app.

Comprobado
- Recorrido completo de las 2 familias en celular (390 px, modo claro) y PC (1280 px, modo oscuro), en desarrollo y en la versión compilada: sin errores, sin desborde horizontal, sin imágenes rotas.
- Vite lee `../datos` en desarrollo y al compilar.
- Las 9 señales recortadas son idénticas a las del prototipo.
- Una pregunta fallada vuelve hasta que se acierta; el resultado cuenta las acertadas a la primera.
- La 19, la 27 y la 83 no se mezclan; "Todas" y "Ninguna" quedan al final en las 200.
- El botón "atrás" vuelve al paso anterior.
- Capturas revisadas a ojo: el diseño coincide con el prototipo.

Sin comprobar
- Uso en el celular real de Christian.
- Si el método ayuda a recordar.
