import { useEffect, useRef, useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { Progress } from '@/components/ui/progress'
import { FichaVista } from '@/componentes/FichaVista'
import { imagen, PREGUNTAS, preguntasDe } from '@/datos/preguntas'
import type { Familia } from '@/familias/tipos'
import type { Ronda } from '@/lib/avance'
import { mezclar, ordenAlternativas } from '@/lib/orden'
import { cn } from 'cn'

type Props = {
  familia: Familia
  responder: (n: number, bien: boolean) => void
  /** Ronda sin terminar de esta familia, si hay una guardada. */
  guardada?: Ronda
  guardarRonda: (familia: string, r: Ronda | null) => void
  irAlInicio: () => void
  arriba: () => void
}

/** Una pregunta fallada vuelve después de estas otras. */
const VUELVE_TRAS = 3

function nuevaRonda(lista: number[]): Ronda {
  const cola = mezclar(lista)
  return { cola, total: cola.length, resueltas: [], malas: [], orden: ordenDe(cola[0]), elegida: null }
}
const ordenDe = (n: number | undefined) => (n === undefined ? [] : ordenAlternativas(PREGUNTAS[n]))

/** Una ronda guardada sirve si sus preguntas siguen siendo de la familia. */
function sirve(r: Ronda | undefined, todas: number[]): r is Ronda {
  if (!r?.cola?.length || !Array.isArray(r.resueltas) || !Array.isArray(r.malas)) return false
  const p = PREGUNTAS[r.cola[0]]
  const ordenBien = [...r.orden].sort().join() === p.alternativas.map((_, i) => i).join()
  return r.cola.every((n) => todas.includes(n)) && ordenBien
}

export function Preguntas({ familia, responder, guardada, guardarRonda, irAlInicio, arriba }: Props) {
  const todas = preguntasDe(familia.nombre)
  const [continuada, setContinuada] = useState(() => sirve(guardada, todas))
  const [r, setR] = useState(() => (sirve(guardada, todas) ? guardada : nuevaRonda(todas)))

  // Guarda la ronda en cada cambio; al terminarla, la borra.
  useEffect(() => guardarRonda(familia.id, r.cola.length ? r : null), [r, familia.id, guardarRonda])
  const siguienteRef = useRef<HTMLButtonElement>(null)
  const cajaRef = useRef<HTMLDivElement>(null)

  const n = r.cola[0]
  const p = n === undefined ? undefined : PREGUNTAS[n]
  const ya = r.elegida !== null

  function elegir(i: number) {
    if (!p || ya) return
    const bien = i === p.clave
    const primerIntento = !r.malas.includes(p.n)
    responder(p.n, bien)
    setR({ ...r, elegida: i, malas: !bien && primerIntento ? [...r.malas, p.n] : r.malas })
  }

  function siguiente() {
    if (!p) return
    const [, ...cola] = r.cola
    const bien = r.elegida === p.clave
    if (!bien) cola.splice(Math.min(VUELVE_TRAS, cola.length), 0, p.n)
    setR({ ...r, cola, resueltas: bien ? [...r.resueltas, p.n] : r.resueltas, orden: ordenDe(cola[0]), elegida: null })
    setContinuada(false)
    arriba()
  }

  function empezar(lista: number[]) {
    setR(nuevaRonda(lista))
    setContinuada(false)
    arriba()
  }

  // Tras responder: el foco va a "Siguiente" y se ve la explicación.
  useEffect(() => {
    if (!ya) return
    siguienteRef.current?.focus({ preventScroll: true })
    cajaRef.current?.scrollIntoView({ block: 'nearest' })
  }, [ya])

  // Teclas A, B, C y D
  useEffect(() => {
    function tecla(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey || e.altKey || ya || !p) return
      const j = 'abcd'.indexOf(e.key.toLowerCase())
      if (j >= 0 && e.key.length === 1 && j < r.orden.length) elegir(r.orden[j])
    }
    addEventListener('keydown', tecla)
    return () => removeEventListener('keydown', tecla)
  })

  if (!p) return <Resultado r={r} familia={familia} empezar={empezar} todas={todas} irAlInicio={irAlInicio} />

  const bien = r.elegida === p.clave
  const aviso = familia.avisos?.[p.n]
  const titulo = bien
    ? 'Correcto'
    : aviso && r.elegida === 'abcd'.indexOf(aviso.alternativa)
      ? aviso.titulo
      : 'No es esa'
  const ficha = <FichaVista ficha={familia.ficha} resaltar={familia.resaltar[p.n]} />

  return (
    <>
      {continuada && (
        <p className="flex flex-wrap items-center gap-x-3 text-[15px]" id="continuada">
          Sigues la ronda que dejaste.
          <button type="button" className="cursor-pointer py-2 font-semibold underline" onClick={() => empezar(todas)}>
            Empezar de nuevo
          </button>
        </p>
      )}
      <div>
        <p className="text-[15px] text-muted-foreground">
          Pregunta {p.n} del balotario. {r.resueltas.length} de {r.total} resueltas
        </p>
        <Progress value={(r.resueltas.length / r.total) * 100} className="h-2 bg-border" aria-label="Avance" />
      </div>
      <h2 className="text-[23px]">{p.texto}</h2>
      {p.img && (
        <div className="flex justify-center">
          <img src={imagen(p.n)} alt="Señal de la pregunta" className="h-[190px] w-auto" />
        </div>
      )}
      <div className="grid gap-2.5">
        {r.orden.map((i, j) => (
          <Button
            key={i}
            data-alt={i}
            disabled={ya}
            onClick={() => elegir(i)}
            className={cn(
              ya && i === p.clave && 'border-current bg-ok text-ok-texto',
              ya && i === r.elegida && i !== p.clave && 'border-current bg-no text-no-texto',
            )}
          >
            <b className="flex-none">{'ABCD'[j]}</b>
            <span>{p.alternativas[i]}</span>
          </Button>
        ))}
      </div>
      <div aria-live="polite" ref={cajaRef}>
        {ya && (
          <div className={cn('grid gap-1.5 rounded-xl p-4', bien ? 'bg-ok text-ok-texto' : 'bg-no text-no-texto')}>
            <h3>{titulo}</h3>
            <p>{familia.explicaciones[p.n]}</p>
            {!bien && <p>La volverás a ver en un momento.</p>}
          </div>
        )}
      </div>
      {ya && (
        <>
          <Button variant="default" id="siguiente" ref={siguienteRef} onClick={siguiente}>
            Siguiente
          </Button>
          {bien ? (
            <Collapsible>
              <CollapsibleTrigger className="group flex cursor-pointer items-center gap-1 py-2.5 font-semibold">
                <ChevronDown className="size-5 transition-transform group-data-[state=open]:rotate-180" aria-hidden />
                Ver la ficha completa
              </CollapsibleTrigger>
              <CollapsibleContent>{ficha}</CollapsibleContent>
            </Collapsible>
          ) : (
            <>
              <h3>La familia completa</h3>
              {ficha}
            </>
          )}
        </>
      )}
    </>
  )
}

type PropsResultado = {
  r: Ronda
  familia: Familia
  todas: number[]
  empezar: (lista: number[]) => void
  irAlInicio: () => void
}

function Resultado({ r, familia, todas, empezar, irAlInicio }: PropsResultado) {
  const aLaPrimera = r.total - r.malas.length
  return (
    <>
      <h2>
        Acertaste {aLaPrimera} de {r.total} a la primera
      </h2>
      <Progress value={(aLaPrimera / r.total) * 100} className="h-2 bg-border" aria-label="Aciertos" />
      {r.malas.length ? (
        <>
          <p>Estas te costaron. Ya las respondiste bien al final, pero conviene repetirlas mañana:</p>
          <div className="grid gap-4">
            {r.malas.map((n) => {
              const p = PREGUNTAS[n]
              return (
                <div key={n} className="flex items-center gap-4 rounded-[10px] bg-card px-4 py-3.5">
                  {p.img && <img src={imagen(n)} alt="" className="h-16 w-auto flex-none" />}
                  <p>
                    {!p.img && (
                      <>
                        <b>{p.texto}</b>
                        <br />
                      </>
                    )}
                    {familia.explicaciones[n]}
                  </p>
                </div>
              )
            })}
          </div>
          <Button variant="default" onClick={() => empezar(r.malas)}>
            Repetir solo las que fallé
          </Button>
        </>
      ) : (
        <p>Dominaste esta familia hoy. Vuelve mañana para comprobar que no se te olvidó.</p>
      )}
      <Button onClick={() => empezar(todas)}>Repetir las {todas.length}</Button>
      <Button onClick={irAlInicio}>Ver las familias</Button>
    </>
  )
}
