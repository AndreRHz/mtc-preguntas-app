import { useState } from 'react'
import { Check } from 'lucide-react'
import { Button } from '@/components/ui/button'
import type { EjercicioValores } from '@/familias/tipos'
import { mezclar } from '@/lib/orden'
import { cn } from 'cn'
import { Disco } from '../Disco'
import { FinEjercicio, Mensaje, Siguiente } from './FinEjercicio'
import { useEnter, VERDE } from './teclas'

type Props = { ejercicio: EjercicioValores; alTerminar: () => void; irAPreguntas: () => void }

/** Ejercicio "llevar cada elemento a su valor". */
export function LlevarAValor({ ejercicio: e, alTerminar, irAPreguntas }: Props) {
  const inicio = () => ({
    cola: mezclar(e.elementos.map((_, i) => i)),
    hechos: [] as number[],
    mensaje: '',
    errores: 0,
    /** Valor acertado, mientras se ve "Correcto". */
    acierto: null as number | null,
  })
  const [s, setS] = useState(inicio)
  const actual = s.cola[0]
  const fin = s.cola.length === 0
  useEnter(null)

  function elegir(v: number) {
    if (s.acierto !== null) return
    const el = e.elementos[actual]
    if (el.valor === v) {
      setS({ ...s, hechos: [...s.hechos, actual], mensaje: '', acierto: v })
      // El último acierto ya completa el ejercicio, aunque no se pulse "Siguiente".
      if (s.cola.length === 1) alTerminar()
    } else {
      const pista = el.pista ?? (el.valor < v ? 'Es más bajo.' : 'Es más alto.')
      setS({ ...s, errores: s.errores + 1, mensaje: `${v} no. ${pista}` })
    }
  }

  const siguiente = () => setS({ ...s, cola: s.cola.slice(1), mensaje: '', acierto: null })

  return (
    <>
      <h2>{fin ? e.fin : e.pregunta}</h2>
      {!fin && (
        <p className="rounded-xl bg-senal p-[18px] text-center text-[26px] font-extrabold text-tinta">{e.elementos[actual].texto}</p>
      )}
      <Mensaje texto={s.mensaje} acierto={s.acierto === null ? null : { volvera: false }} />
      <div className="grid grid-cols-[repeat(auto-fit,minmax(130px,1fr))] gap-2.5">
        {e.valores.map((v) => (
          <Button
            key={v}
            data-valor={v}
            data-correcta={s.acierto === v || undefined}
            disabled={fin || s.acierto !== null}
            aria-label={`${v} ${e.unidad}`}
            onClick={() => elegir(v)}
            className={cn('flex-col items-center gap-2 text-center text-[15px]', s.acierto === v && VERDE)}
          >
            {s.acierto === v && <Check className="size-6" aria-hidden />}
            <Disco valor={v} tam={70} />
            {s.hechos
              .filter((i) => e.elementos[i].valor === v)
              .map((i) => (
                <span key={i}>{e.elementos[i].texto}</span>
              ))}
          </Button>
        ))}
      </div>
      {s.acierto !== null && <Siguiente siguiente={siguiente} />}
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio())} />}
    </>
  )
}
