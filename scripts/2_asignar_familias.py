import json,re
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'datos'
Q={q['n']:q for q in json.load(open(D/'extraido.json',encoding='utf-8'))}
F=[ # tema, familia, idea que se aprende, ejercicio, preguntas
('Señales verticales','Tipos de señal','R obliga o prohíbe, P advierte, I informa','Clasificar en 3 grupos',[75,76,114,119,177,192,197]),
('Señales verticales','Señales que prohíben','Qué no puedes hacer y dónde termina la prohibición','Unir señal y significado',[3,9,18,100,101,148]),
('Señales verticales','Sentido y giros obligatorios','Hacia dónde puedes ir desde tu carril','Elegir la maniobra permitida',[4,103,104,106,107,108]),
('Señales verticales','Otras señales reglamentarias','Obligaciones puntuales: luces, distancia, carga, peatones','Unir señal y significado',[109,110,111,112,113]),
('Señales verticales','Señales de velocidad','Velocidad máxima en salidas y curvas','Comparar lado a lado',[33,105]),
('Señales verticales','Curvas y caminos sinuosos','Curva, curva y contracurva, camino sinuoso, delineadores','Encontrar la diferencia',[32,115,116,117,151]),
('Señales verticales','Forma y estado de la vía','Carriles, reducción, resalto, badén, óvalo, fin de vía','Unir señal y significado',[28,50,67,102,118,181,182]),
('Señales verticales','Ciclistas, peatones y escolares','Sin letra: zona. Con A: te acercas. Con B: está ahí','Encontrar la diferencia',list(range(120,129))),
('Señales verticales','Peligros y presencia en la vía','Quién o qué puede aparecer en la vía','Unir señal y significado',[129,130,131,136,137,138,139]),
('Señales verticales','Te acercas a…','Avisan un control o elemento más adelante','Unir señal y significado',[132,133,134,135]),
('Señales verticales','Servicios y desvíos','Señales informativas de servicios y rutas','Unir señal y significado',list(range(140,148))),
('Semáforos, policía y marcas en la vía','Semáforo','Colores, flechas y luces intermitentes','Elegir la acción',[6,7,8,10,11,12,184]),
('Semáforos, policía y marcas en la vía','Policía y dispositivos de control','La orden del policía está por encima del semáforo','Ordenar por prioridad',[2,16,53,158]),
('Semáforos, policía y marcas en la vía','Líneas amarillas y blancas','Amarilla separa sentidos opuestos; blanca, el mismo sentido. Continua: no se cruza (la blanca, con excepciones)','¿Puedo cruzarla?',[5,51,72,84,92,97,99,200]),
('Semáforos, policía y marcas en la vía','Otras marcas en el pavimento','Línea de pare, malla amarilla, flechas, azul, canalizadoras','Unir marca y significado',[49,90,91,93,179,183,198,199]),
('Preferencia de paso','Quién pasa primero','Orden de paso cuando no hay señales','Elegir quién avanza',[15,30,35,36,37,41]),
('Preferencia de paso','PARE y CEDA EL PASO','PARE: detención total. CEDA: bajar y ceder','Comparar lado a lado',[31,78]),
('Preferencia de paso','Peatones y escolares','El peatón y el escolar van primero','Elegir la acción',[26,71,73,80,96,187]),
('Preferencia de paso','Vehículos de emergencia','Preferencia solo con señales audibles y visibles','¿Le cedo el paso?',[25,70]),
('Maniobras, giros y estacionamiento','Girar y cambiar de carril','Señalizar antes y ubicarse en el carril correcto','Ordenar los pasos',[13,14,42,82]),
('Maniobras, giros y estacionamiento','Señales con el brazo','Hacia abajo: frenar. Hacia arriba: derecha','Unir gesto y maniobra',[34,44]),
('Maniobras, giros y estacionamiento','Distancia para señalizar','20 m en vía urbana, 30 m en carretera','Unir número y regla',[194,195]),
('Maniobras, giros y estacionamiento','Adelantar','Por la izquierda, sin bocina y sin acelerar si te pasan','Verdadero o falso',[20,38,69]),
('Maniobras, giros y estacionamiento','Detenerse, estacionar y retroceder','Dónde y cómo se puede','¿Se puede o no?',[1,17,52,161,163,164,167,169]),
('Velocidad y luces','Límites de velocidad','Tabla completa de límites por tipo de vía','Unir vía y límite',[21,54,55,56,57,58,59,74,160]),
('Velocidad y luces','Luces','Bajas en ciudad, altas en carretera, bajas al cruzarse','Elegir la luz',[22,98,159,162,168]),
('Velocidad y luces','Luces de emergencia y vehículo detenido','Intermitentes y triángulo: aviso de vehículo detenido','Elegir la acción',[27,29,68]),
('Conducción segura','Cansancio y distracciones','Sueño, medicinas y celular reducen la atención','Elegir la acción',[39,185,186,188]),
('Conducción segura','Ocupantes, puertas y carga','Cinturón, número de personas, puertas y carga','¿Se puede o no?',[81,85,165,193]),
('Conducción segura','Conductas permitidas y prohibidas','Neutro, bocina, combustible, remolcar bicicletas, carreras','¿Se puede o no?',[43,83,86,87,88,153,166]),
('Conducción segura','Respeto en la vía','Usuarios vulnerables y comportamiento','Verdadero o falso',[149,150]),
('Licencia, infracciones y alcohol','Alcohol y drogas','Someterse es obligatorio; la sanción cambia si hubo accidente','Comparar lado a lado',[60,61,94,154,173]),
('Licencia, infracciones y alcohol','Licencia A-I: quién y qué','Qué vehículos, edad, vigencia y restricciones','¿Se puede o no?',[45,66,152,155,156,157,196]),
('Licencia, infracciones y alcohol','Puntos, sanciones y reincidencia','100 puntos en 24 meses, 12 meses, 3 años','Unir número y regla',[19,46,47,174,175,176,178]),
('Licencia, infracciones y alcohol','Reconocer infracciones','Qué conductas son infracción','Clasificar en 2 grupos',[77,79,89,95]),
('Documentos, SOAT y accidentes','Documentos del vehículo','DNI, SOAT, tarjeta de identificación y placa','Marcar lo que llevas',[40,171,172]),
('Documentos, SOAT y accidentes','SOAT e inspección técnica','SOAT 1 año; inspección anual desde el cuarto año','Unir número y regla',[23,24,62,63,64]),
('Documentos, SOAT y accidentes','Qué hacer en un accidente','Avisar a la policía y a la aseguradora','Ordenar los pasos',[65,170]),
('Partes de la vía','Partes de la vía','Calzada, carril, berma y acera','Señalar en un dibujo',[48,180,189,190,191]),
]
al=[n for f in F for n in f[4]]
assert sorted(al)==list(range(1,201)),(set(range(1,201))-set(al),[n for n in set(al) if al.count(n)>1])
fix=lambda s:re.sub(r'¿(U|CEDA EL PASO)[?¿]',r'"\1"',s).replace('¿prohibido voltear a la izquierda¿','"prohibido voltear a la izquierda"').replace('contra- curva','contracurva').replace('carretereras','carreteras')
NOTE={54:'Examen: 40 km/h (balotario y simulador del MTC). Al manejar: 30 km/h (D.S. 025-2021-MTC).',55:'Examen: 60 km/h (balotario y simulador del MTC). Al manejar: 50 km/h (D.S. 025-2021-MTC).',
160:'Usa 60 km/h como límite de avenida; hoy es 50. La respuesta no cambia.',
87:'La alternativa c está cortada en el PDF.',153:'La alternativa b está cortada en el PDF.',
140:'Mismo enunciado que la 141: solo cambia la imagen.',141:'Mismo enunciado que la 140: solo cambia la imagen.',3:'El PDF no trae la imagen de la señal.'}
# Alternativas cortadas en el PDF, completadas con otras fuentes (ver docs/findings.md)
COMPLETAR={(153,1):'b) Que otra persona tome el control de la dirección del vehículo, siempre y cuando sea por un breve período de tiempo.',
           (87,2):'c) Sí, siempre y cuando esta acción sea realizada a una velocidad no mayor a 20 km/h.'}
for (n,k),texto in COMPLETAR.items():
    assert texto.startswith(Q[n]['alts'][k]), (n,k,Q[n]['alts'][k])  # el PDF trae el comienzo
    Q[n]['alts'][k]=texto
R=[]
for i,(t,f,idea,ej,ns) in enumerate(F,1):
    for n in ns:
        q=Q[n]; full=' '.join([q['q']]+q['alts'])
        c=re.findall(r'\b([RPI]-\d+(?:-?\d)?(?:-?[A-Fa-f])?)\b',q['q'])
        lock=bool(re.search(r'todas (las|son)|ninguna de|\b[a-d] y [a-d]\b',' '.join(a[2:] for a in q['alts']).lower()))
        R.append(dict(n=n,tema=t,familia=f,q=fix(q['q']),alts=[fix(a) for a in q['alts']],clave=q['r'],resp=fix(q['alts']['abcd'.index(q['r'])]),img=bool(q['img']),senal=', '.join(c),fijo=lock,nota=NOTE.get(n,''),pag=q['pag']))
for r in R:
    if r['n']==172: r['q']=r['q'].replace('La faculta','La __________ faculta')
    r['senal']=', '.join(re.sub(r'-(?=[A-F]$)','',x.upper()) for x in r['senal'].split(', ')) if r['senal'] else ''
R.sort(key=lambda r:r['n'])
json.dump(R,open(D/'preguntas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump([dict(id=i,tema=t,familia=f,idea=d,ejercicio=e,preguntas=sorted(ns)) for i,(t,f,d,e,ns) in enumerate(F,1)],open(D/'familias.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import collections
print(len(F),'familias',collections.Counter(r['tema'] for r in R)); print('notas',sum(bool(r['nota']) for r in R),'orden fijo',sum(r['fijo'] for r in R))
