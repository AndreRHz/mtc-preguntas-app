# Practica tu balotario A-I

App web para aprender las 200 preguntas del examen de conocimientos de la licencia A-I (Perú). Cuando fallas, muestra la regla completa y no solo la respuesta correcta.

Proyecto independiente, sin relación con el MTC. Las preguntas salen del [balotario publicado en gob.pe](https://www.gob.pe/institucion/mtc/informes-publicaciones/1928110-examen-de-conocimientos-para-postulantes-a-licencias-de-conducir).

## Estado
Hay un prototipo con 2 de 39 familias y 18 preguntas. Para verlo, abre `prototipo/index.html` en el navegador.

El plan y el siguiente paso están en [docs/task_plan.md](docs/task_plan.md).

## Carpetas
| Carpeta | Contenido |
|---|---|
| `datos/` | Las 200 preguntas, las 39 familias, las 67 imágenes y el PDF original |
| `docs/` | Plan, decisiones y avance |
| `prototipo/` | Versión de prueba que funciona en el navegador |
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
```

Para la prueba automática, instala antes el navegador con `playwright install chromium` y ejecuta `python pruebas/probar_prototipo.py`.
