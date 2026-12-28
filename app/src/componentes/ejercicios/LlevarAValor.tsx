import { useState } from 'react'
import { Button } from '@/components/ui/button'
import type { EjercicioValores } from '@/familias/tipos'
import { mezclar } from '@/lib/orden'
import { Disco } from '../Disco'
import { FinEjercicio, Mensaje } from './FinEjercicio'

type Props = { ejercicio: EjercicioValores; alTerminar: () => void; irAPreguntas: () => void }

/** Ejercicio "llevar cada elemento a su valor". */
export function LlevarAValor({ ejercicio: e, alTerminar, irAPreguntas }: Props) {
  const inicio = () => ({ cola: mezclar(e.elementos.map((_, i) => i)), hechos: [] as number[], mensaje: '', errores: 0 })
  const [s, setS] = useState(inicio)
  const actual = s.cola[0]
  const fin = s.cola.length === 0

  function elegir(v: number) {
    const el = e.elementos[actual]
    if (el.valor === v) {
      const cola = s.cola.slice(1)
      setS({ ...s, cola, hechos: [...s.hechos, actual], mensaje: `${el.texto}: ${v}. Correcto.${el.nota ? ` ${el.nota}` : ''}` })
      if (!cola.length) alTerminar()
    } else {
      const pista = el.pista ?? (el.valor < v ? 'Es más bajo.' : 'Es más alto.')
      setS({ ...s, errores: s.errores + 1, mensaje: `${v} no. ${pista}` })
    }
  }

  return (
    <>
      <h2>{fin ? e.fin : e.pregunta}</h2>
      {!fin && (
        <p className="rounded-xl bg-senal p-[18px] text-center text-[26px] font-extrabold text-tinta">{e.elementos[actual].texto}</p>
      )}
      <Mensaje texto={s.mensaje} />
      <div className="grid grid-cols-[repeat(auto-fit,minmax(130px,1fr))] gap-2.5">
        {e.valores.map((v) => (
          <Button
            key={v}
            data-valor={v}
            disabled={fin}
            aria-label={`${v} ${e.unidad}`}
            onClick={() => elegir(v)}
            className="flex-col items-center gap-2 text-center text-[15px]"
          >
            <Disco valor={v} tam={70} />
            {s.hechos
              .filter((i) => e.elementos[i].valor === v)
              .map((i) => (
                <span key={i}>{e.elementos[i].texto}</span>
              ))}
          </Button>
        ))}
      </div>
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio())} />}
    </>
  )
}
