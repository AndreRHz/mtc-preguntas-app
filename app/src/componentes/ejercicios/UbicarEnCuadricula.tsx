import { useState } from 'react'
import { Check } from 'lucide-react'
import { imagen } from '@/datos/preguntas'
import type { EjercicioCuadricula, FichaCuadricula } from '@/familias/tipos'
import { mezclar } from '@/lib/orden'
import { cn } from 'cn'
import { casilla, encabezado, imgCasilla } from '../FichaVista'
import { FinEjercicio, Mensaje, Siguiente } from './FinEjercicio'
import { useEnter, VERDE } from './teclas'

type Props = {
  ficha: FichaCuadricula
  ejercicio: EjercicioCuadricula
  alTerminar: () => void
  irAPreguntas: () => void
}

/** Ejercicio "ubicar en una cuadrícula": cada celda de la ficha va a su casilla. */
export function UbicarEnCuadricula({ ficha, ejercicio: e, alTerminar, irAPreguntas }: Props) {
  const cols = ficha.columnas.length
  const inicio = () => ({
    cola: mezclar(ficha.celdas.map((_, i) => i)),
    hechos: [] as number[],
    mensaje: '',
    errores: 0,
    /** Mientras se ve "Correcto". */
    acierto: false,
  })
  const [s, setS] = useState(inicio)
  const actual = s.cola[0]
  const fin = s.cola.length === 0
  const filaDe = (i: number) => Math.floor(i / cols)
  useEnter(null)

  function elegir(j: number) {
    if (s.acierto) return
    if (j === actual) {
      setS({ ...s, hechos: [...s.hechos, actual], mensaje: '', acierto: true })
      // El último acierto ya completa el ejercicio, aunque no se pulse "Siguiente".
      if (s.cola.length === 1) alTerminar()
    } else {
      const mensaje = filaDe(j) !== filaDe(actual) ? e.pistasFila[filaDe(actual)] : e.pistasColumna[actual % cols]
      setS({ ...s, errores: s.errores + 1, mensaje })
    }
  }

  const siguiente = () => setS({ ...s, cola: s.cola.slice(1), mensaje: '', acierto: false })

  return (
    <>
      <h2>{fin ? e.fin : e.pregunta}</h2>
      {!fin && (
        <div className="flex justify-center">
          <img src={imagen(ficha.celdas[actual].img)} alt="Señal por ubicar" className="h-[190px] w-auto" />
        </div>
      )}
      <Mensaje texto={s.mensaje} acierto={s.acierto ? { volvera: false } : null} />
      <div className="grid grid-cols-3 gap-2">
        {ficha.columnas.map((c) => (
          <div key={c.titulo} className={encabezado}>
            {c.corto}
          </div>
        ))}
        {ficha.celdas.map((c, j) =>
          s.hechos.includes(j) ? (
            <div
              key={c.id}
              className={cn(casilla, s.acierto && j === actual && cn('border-2', VERDE))}
              data-correcta={(s.acierto && j === actual) || undefined}
            >
              {s.acierto && j === actual && <Check className="size-5" aria-hidden />}
              <img src={imagen(c.img)} alt="" className={imgCasilla} />
              {c.texto}
            </div>
          ) : (
            <button
              key={c.id}
              type="button"
              data-casilla={j}
              aria-label={`${ficha.filas[filaDe(j)]}, ${ficha.columnas[j % cols].corto.toLowerCase()}`}
              disabled={s.acierto}
              onClick={() => elegir(j)}
              className={cn(
                casilla,
                'disabled:cursor-default disabled:opacity-60',
                'min-h-28 justify-center border-2 border-dashed font-semibold text-[15px] hover:border-foreground',
              )}
            >
              {ficha.filas[filaDe(j)]}
            </button>
          ),
        )}
      </div>
      {s.acierto && <Siguiente siguiente={siguiente} />}
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio())} />}
    </>
  )
}
