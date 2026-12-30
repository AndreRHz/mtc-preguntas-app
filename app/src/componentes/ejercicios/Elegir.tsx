import { useEffect, useState } from 'react'
import { Check } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { ilus } from '@/datos/ilustraciones'
import { imagen } from '@/datos/preguntas'
import type { EjercicioElegir } from '@/familias/tipos'
import { anotarPosicion, mezclar, ordenSinRacha } from '@/lib/orden'
import { cn } from 'cn'
import { FinEjercicio, Mensaje, Siguiente } from './FinEjercicio'
import { useEnter, VERDE } from './teclas'

type Props = { ejercicio: EjercicioElegir; alTerminar: () => void; irAPreguntas: () => void }

/** Una aparición de un elemento. */
type Turno = { elemento: number; vez: number }

/**
 * Ejercicio "elegir": cada elemento muestra una imagen, un dibujo o un texto, y sus opciones.
 * Al fallar se ve la pista y se puede intentar otra vez, pero el elemento vuelve
 * al final. Al acertar se ve "Correcto" y se pasa con "Siguiente". Termina cuando
 * cada elemento se acierta al primer intento en alguna de sus apariciones.
 */
export function Elegir({ ejercicio: e, alTerminar, irAPreguntas }: Props) {
  // Las opciones se ordenan al mostrar cada turno, para no repetir la posición de la correcta 3 veces.
  const ordenDe = (t: Turno | undefined) => {
    if (!t) return []
    const el = e.elementos[t.elemento]
    return ordenSinRacha('comparar', el.opciones, el.opciones.indexOf(el.correcta))
  }
  const inicio = (ronda = 0) => {
    const cola: Turno[] = mezclar(e.elementos.map((_, i) => i)).map((i) => ({ elemento: i, vez: 1 }))
    return {
      cola,
      orden: ordenDe(cola[0]),
      descartadas: [] as number[],
      mensaje: '',
      errores: 0,
      /** Tras acertar: si el elemento vuelve al final. */
      acierto: null as { volvera: boolean } | null,
      ronda,
    }
  }
  const [s, setS] = useState(() => inicio())
  const [vista] = useState(() => Math.random().toString(36).slice(2))
  const actual = s.cola[0]
  const fin = !actual
  const el = actual && e.elementos[actual.elemento]
  useEnter(null)

  // Anota dónde quedó la correcta de lo que se muestra.
  const clave = actual && `${vista}:${s.ronda}:${actual.elemento}:${actual.vez}`
  useEffect(() => {
    if (clave && el) anotarPosicion('comparar', clave, s.orden.indexOf(el.opciones.indexOf(el.correcta)))
  }, [clave]) // eslint-disable-line react-hooks/exhaustive-deps

  function elegir(j: number) {
    if (!actual || !el || s.acierto) return
    if (el.opciones[j] !== el.correcta) {
      setS({ ...s, descartadas: [...s.descartadas, j], errores: s.errores + 1, mensaje: el.pista })
      return
    }
    const volvera = s.descartadas.length > 0
    setS({ ...s, acierto: { volvera }, mensaje: '' })
    // El último acierto ya completa el ejercicio, aunque no se pulse "Siguiente".
    if (s.cola.length === 1 && !volvera) alTerminar()
  }

  function siguiente() {
    if (!actual || !s.acierto) return
    const cola = s.cola.slice(1)
    if (s.acierto.volvera) cola.push({ elemento: actual.elemento, vez: actual.vez + 1 })
    setS({ ...s, cola, orden: ordenDe(cola[0]), descartadas: [], mensaje: '', acierto: null })
  }

  return (
    <>
      <h2>{fin ? e.fin : (el?.pregunta ?? e.pregunta)}</h2>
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
      <Mensaje texto={s.mensaje} acierto={s.acierto} />
      {actual && el && (
        <div className="grid gap-2.5" key={`${s.ronda}-${actual.elemento}-${actual.vez}`}>
          {s.orden.map((j) => {
            const descartada = s.descartadas.includes(j)
            const bien = !!s.acierto && el.opciones[j] === el.correcta
            return (
              <Button
                key={j}
                data-opcion={j}
                data-correcta={bien || undefined}
                disabled={descartada || !!s.acierto}
                onClick={() => elegir(j)}
                className={cn(descartada && 'border-current bg-no text-no-texto', bien && VERDE)}
              >
                {bien && <Check className="size-5 flex-none" aria-hidden />}
                {el.opciones[j]}
              </Button>
            )
          })}
        </div>
      )}
      {s.acierto && <Siguiente siguiente={siguiente} />}
      {fin && <FinEjercicio errores={s.errores} preguntas={irAPreguntas} repetir={() => setS(inicio(s.ronda + 1))} />}
    </>
  )
}
