# Plan: app para practicar el balotario A-I

## Objetivo
Web instalable (PWA) para aprender las 200 preguntas del balotario A-I del MTC y aprobar el examen de conocimientos. Al fallar, enseña la familia completa, no solo la respuesta correcta.

## Siguiente paso
Fase 4, Simulacro: 40 preguntas al azar en 40 minutos, sin ayudas, con 35 para aprobar. Las 200 preguntas ya tienen su familia en la app. Mientras tanto, Christian estudia con las 39 familias y dice si recuerda mejor.

## Fases
### Fase 1. Contenido base (en curso)
- [x] Extraer las 200 preguntas, alternativas y claves del PDF
- [x] Proponer familias para las 200 preguntas
- [x] Revisión de Christian: todo aprobado
- [x] Recortar las 67 imágenes
- [ ] Contrastar las 200 respuestas con el reglamento vigente

Lista cuando: cada pregunta tiene familia aprobada, imagen si le toca y nota interna en `docs/findings.md` si la norma cambió.

### Fase 2. Dos familias de prueba (en curso)
- [x] Ficha, ejercicio y 9 preguntas de "Límites de velocidad"
- [x] Ficha, ejercicio y 9 preguntas de "Ciclistas, peatones y escolares"
- [ ] Christian estudia con ellas y opina

Lista cuando: Christian confirma que así recuerda mejor. Si no, se cambia el método antes de seguir.

### Fase 3. Aprender
- [x] App en React con las 2 familias de prueba: ficha, comparar y preguntas
- [x] Ejercicios reutilizables: "llevar a su valor" y "ubicar en una cuadrícula"
- [x] Avance guardado por pregunta: aciertos, fallos y fecha
- [x] "Dominada": acertada a la primera del día en 2 días distintos
- [x] Continuar la ronda si se recarga o se cierra la app
- [x] Tema "Señales verticales" completo: 10 familias desde `datos/fichas/senales-verticales.json` (57 preguntas)
- [x] Ficha "senales" y ejercicio "elegir"
- [x] Inicio agrupado por tema, con el avance de cada tema
- [x] Mensajes que explican "dominada": en camino, por repasar y qué falta
- [x] Tema "Semáforos, policía y marcas en la vía": 4 familias desde `datos/fichas/semaforos-policia-marcas.json` (27 preguntas), con dibujos propios (ilus)
- [x] Temas "Preferencia de paso" (4 familias, 16 preguntas) y "Maniobras, giros y estacionamiento" (5 familias, 19 preguntas)
- [x] Inicio con temas que se abren y cierran
- [x] Tema "Licencia, infracciones y alcohol": 4 familias desde `datos/fichas/licencia-infracciones.json` (23 preguntas)
- [ ] Pantallas: temas, familia, ficha, ejercicio y preguntas
- [ ] Practicar por tema o las 200
- [ ] Mis errores, con repaso en días distintos
- [x] Las 39 familias y las 200 preguntas, cada una en una sola familia (9 temas en `datos/fichas/` y 2 familias en `.ts`)

### Fase 4. Simulacro
- [ ] 40 preguntas, 40 minutos, 35 para aprobar, sin ayudas
- [ ] Modo real (al azar) y modo equilibrado (proporcional por tema)
- [ ] Teclas A, B, C, D y Enter; aviso al salir de la página
- [ ] Resultado por tema

### Fase 5. Cierre
- [ ] "¿Estoy listo?" con la probabilidad de aprobar
- [ ] Uso sin internet, instalación y exportar el avance
- [ ] Revisión de diseño, pruebas y publicación

## Fuera de la primera versión
Cuentas de usuario, servidor, otras categorías de licencia y tiendas de apps.
