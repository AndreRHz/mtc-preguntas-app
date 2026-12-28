import { useState } from 'react'
import { imagen } from '@/datos/preguntas'
import type { EjercicioCuadricula, FichaCuadricula } from '@/familias/tipos'
import { mezclar } from '@/lib/orden'
import { cn } from 'cn'
import { casilla, encabezado, imgCasilla } from '../FichaVista'
import { FinEjercicio, Mensaje } from './FinEjercicio'

type Props = {
  ficha: FichaCuadricula
  ejercicio: EjercicioCuadricula
  alTerminar: () => void
  irAPreguntas: () => void
}

/** Ejercicio "ubicar en una cuadrícula": cada celda de la ficha va a su casilla. */
export function UbicarEnCuadricula({ ficha, ejercicio: e, alTerminar, irAPreguntas }: Props) {
  const cols = ficha.columnas.length
  const inicio = () => ({ cola: mezclar(ficha.celdas.map((_, i) => i)), hechos: [] as number[], mensaje: '', errores: 0 })
  const [s, setS] = useState(inicio)
  const actual = s.cola[0]
  const fin = s.cola.length === 0
  const filaDe = (i: number) => Math.floor(i / cols)

  function elegir(j: number) {
    if (j === actual) {
      const cola = s.cola.slice(1)
      setS({ ...s, cola, hechos: [...s.hechos, actual], mensaje: `${ficha.celdas[actual].texto}. Correcto.` })
      if (!cola.length) alTerminar()
    } else {
      const mensaje = filaDe(j) !== filaDe(actual) ? e.pistasFila[filaDe(actual)] : e.pistasColumna[actual % cols]
      setS({ ...s, errores: s.errores + 1, mensaje })
    }
  }

  return (
    <>
      <h2>{fin ? e.fin : e.pregunta}</h2>
      {!fin && (
        <div className="flex justify-center">
          <img src={imagen(ficha.celdas[actual].img)} alt="Señal por ubicar" className="h-[190px] w-auto" />
        </div>
      )}
      <Mensaje texto={s.mensaje} />
      <div className="grid grid-cols-3 gap-2">
        {ficha.columnas.map((c) => (
          <div key={c.titulo} className={encabezado}>
            {c.corto}
          </div>
        ))}
        {ficha.celdas.map((c, j) =>
          s.hechos.includes(j) ? (
            <div key={c.id} className={casilla}>
              <img src={imagen(c.img)} alt="" className={imgCasilla} />
              {c.texto}
            </div>
          ) : (
            <button
              key={c.id}
              type="button"
              data-casilla={j}
              aria-label={`${ficha.filas[filaDe(j)]}, ${ficha.columnas[j % cols].corto.toLowerCase()}`}
              onClick={() => elegir(j)}
              className={cn(
                casilla,
                'min-h-28 justify-center border-2 border-dashed font-semibold text-[15px] hover:border-foreground',
              )}
            >
              {ficha.filas[filaDe(j)]}
            </button>
          ),
        )}
      </div>
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio())} />}
    </>
  )
}
