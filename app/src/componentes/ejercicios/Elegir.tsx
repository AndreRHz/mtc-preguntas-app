import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { ilus } from '@/datos/ilustraciones'
import { imagen } from '@/datos/preguntas'
import type { EjercicioElegir } from '@/familias/tipos'
import { mezclar } from '@/lib/orden'
import { cn } from 'cn'
import { FinEjercicio, Mensaje } from './FinEjercicio'

type Props = { ejercicio: EjercicioElegir; alTerminar: () => void; irAPreguntas: () => void }

/** Una aparición de un elemento, con sus opciones en un orden mezclado. */
type Turno = { elemento: number; orden: number[]; vez: number }

/**
 * Ejercicio "elegir": cada elemento muestra una imagen, un dibujo o un texto, y sus opciones.
 * Al fallar se ve la pista y se puede intentar otra vez, pero el elemento vuelve
 * al final con las opciones mezcladas de nuevo. Termina cuando cada elemento se
 * acierta al primer intento en alguna de sus apariciones.
 */
export function Elegir({ ejercicio: e, alTerminar, irAPreguntas }: Props) {
  const turno = (elemento: number, vez: number): Turno => ({
    elemento,
    orden: mezclar(e.elementos[elemento].opciones.map((_, i) => i)),
    vez,
  })
  const inicio = () => ({
    cola: mezclar(e.elementos.map((_, i) => i)).map((i) => turno(i, 1)),
    descartadas: [] as number[],
    mensaje: '',
    errores: 0,
  })
  const [s, setS] = useState(inicio)
  const actual = s.cola[0]
  const fin = !actual
  const el = actual && e.elementos[actual.elemento]

  function elegir(j: number) {
    if (!actual || !el) return
    if (el.opciones[j] !== el.correcta) {
      setS({ ...s, descartadas: [...s.descartadas, j], errores: s.errores + 1, mensaje: el.pista })
      return
    }
    const fallo = s.descartadas.length > 0
    const cola = s.cola.slice(1)
    if (fallo) cola.push(turno(actual.elemento, actual.vez + 1))
    setS({
      ...s,
      cola,
      descartadas: [],
      mensaje: fallo ? `${el.correcta}. Esta vuelve al final.` : `${el.correcta}. Correcto.`,
    })
    if (!cola.length) alTerminar()
  }

  return (
    <>
      <h2>{fin ? e.fin : e.pregunta}</h2>
      {actual && el && (
        <div data-elemento={actual.elemento} data-vez={actual.vez}>
          {el.img !== undefined ? (
            <div className="flex justify-center">
              <img src={imagen(el.img)} alt="Señal por reconocer" className="max-h-[190px] w-auto object-contain" />
            </div>
          ) : el.ilus !== undefined ? (
            <div className="flex justify-center">
              <img src={ilus(el.ilus)} alt="Dibujo por reconocer" className="size-[190px]" />
            </div>
          ) : (
            <p className="rounded-xl bg-senal p-[18px] text-center text-[22px] font-extrabold text-tinta">{el.texto}</p>
          )}
        </div>
      )}
      <Mensaje texto={s.mensaje} />
      {actual && el && (
        <div className="grid gap-2.5" key={`${actual.elemento}-${actual.vez}`}>
          {actual.orden.map((j) => {
            const descartada = s.descartadas.includes(j)
            return (
              <Button
                key={j}
                data-opcion={j}
                disabled={descartada}
                onClick={() => elegir(j)}
                className={cn(descartada && 'border-current bg-no text-no-texto')}
              >
                {el.opciones[j]}
              </Button>
            )
          })}
        </div>
      )}
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio())} />}
    </>
  )
}
