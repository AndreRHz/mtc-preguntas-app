import { useEffect, useRef, useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { Progress } from '@/components/ui/progress'
import { FichaVista } from '@/componentes/FichaVista'
import { Separados } from '@/componentes/Separados'
import { imagen, PREGUNTAS, preguntasDe } from '@/datos/preguntas'
import type { Familia } from '@/familias/tipos'
import type { AvancePregunta, Ronda } from '@/lib/avance'
import { aprendidas, avisoAprendidas, contar, type Cuenta } from '@/lib/cuenta'
import { anotarPosicion, mezclar, ordenPregunta } from '@/lib/orden'
import { useEnter } from '@/componentes/ejercicios/teclas'
import { cn } from 'cn'

type Props = {
  familia: Familia
  responder: (n: number, bien: boolean) => void
  /** Lo guardado de cada pregunta, para el resultado. */
  avance: Record<string, AvancePregunta>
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
/** Azar, pero la correcta no queda 3 veces seguidas en la misma posición. */
const ordenDe = (n: number | undefined) => (n === undefined ? [] : ordenPregunta(PREGUNTAS[n]))

/** Una ronda guardada sirve si sus preguntas siguen siendo de la familia. */
function sirve(r: Ronda | undefined, todas: number[]): r is Ronda {
  if (!r?.cola?.length || !Array.isArray(r.resueltas) || !Array.isArray(r.malas)) return false
  const p = PREGUNTAS[r.cola[0]]
  const ordenBien = [...r.orden].sort().join() === p.alternativas.map((_, i) => i).join()
  return r.cola.every((n) => todas.includes(n)) && ordenBien
}

export function Preguntas({ familia, responder, avance, guardada, guardarRonda, irAlInicio, arriba }: Props) {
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

  // Anota dónde quedó la correcta en cada aparición; "vistas" las distingue.
  const [montaje] = useState(() => Math.random().toString(36).slice(2))
  const [vistas, setVistas] = useState(0)
  const clave = p && `${montaje}:${vistas}`
  useEffect(() => {
    if (clave && p) anotarPosicion('preguntas', clave, r.orden.indexOf(p.clave))
  }, [clave]) // eslint-disable-line react-hooks/exhaustive-deps
  // Enter mantenido no elige y salta "Siguiente" de golpe.
  useEnter(null)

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
    setVistas((v) => v + 1)
    setR({ ...r, cola, resueltas: bien ? [...r.resueltas, p.n] : r.resueltas, orden: ordenDe(cola[0]), elegida: null })
    setContinuada(false)
    arriba()
  }

  function empezar(lista: number[]) {
    setVistas((v) => v + 1)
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

  if (!p) return (
      <Resultado
        r={r}
        familia={familia}
        cuenta={contar(avance, todas)}
        practica={r.malas.filter((m) => (avance[m]?.diasBien ?? 0) > 0)}
        empezar={empezar} todas={todas} irAlInicio={irAlInicio} />
    )

  const bien = r.elegida === p.clave
  const titulo = bien ? 'Correcto' : 'No es esa'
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
  /** Estado de las preguntas de la familia, ya con esta ronda. */
  cuenta: Cuenta
  /**
   * Falladas que siguen con días a favor: hoy ya se habían acertado a la primera,
   * así que el fallo fue práctica y su avance se mantiene.
   */
  practica: number[]
  todas: number[]
  empezar: (lista: number[]) => void
  irAlInicio: () => void
}

function Resultado({ r, familia, cuenta, practica, todas, empezar, irAlInicio }: PropsResultado) {
  const aLaPrimera = r.total - r.malas.length
  const varias = r.malas.length > 1
  const mezcla = practica.length > 0 && practica.length < r.malas.length
  return (
    <>
      <h2>
        Acertaste {aLaPrimera} de {r.total} a la primera
      </h2>
      <Progress value={(aLaPrimera / r.total) * 100} className="h-2 bg-border" aria-label="Aciertos" />
      <EstadoFamilia c={cuenta} />
      {r.malas.length ? (
        <>
          <p data-explica>
            {mezcla
              ? 'Estas te costaron. Las que dicen "Fue práctica" ya las habías acertado hoy a la primera: su avance se mantiene. Las demás hoy ya no cuentan: mañana debes acertarlas a la primera.'
              : practica.length
                ? varias
                  ? 'Hoy ya las habías acertado a la primera: estos fallos fueron práctica y su avance se mantiene.'
                  : 'Hoy ya la habías acertado a la primera: este fallo fue práctica y su avance se mantiene.'
                : varias
                  ? 'Estas te costaron. Hoy ya no cuentan, aunque las aciertes al repetir: mañana debes acertarlas a la primera.'
                  : 'Esta te costó. Hoy ya no cuenta, aunque la aciertes al repetir: mañana debes acertarla a la primera.'}
          </p>
          <div className="grid gap-4">
            {r.malas.map((n) => {
              const p = PREGUNTAS[n]
              return (
                <div key={n} className="flex items-center gap-4 rounded-[10px] bg-card px-4 py-3.5">
                  {p.img && <img src={imagen(n)} alt="" className="h-16 w-auto flex-none" />}
                  <p>
                    {mezcla && practica.includes(n) && (
                      <>
                        <b data-practica>Fue práctica: su avance se mantiene.</b>
                        <br />
                      </>
                    )}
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
          <p className="-mt-2 text-[15px] text-muted-foreground">Es práctica: no cambia tu avance de hoy.</p>
        </>
      ) : (
        <QueFalta c={cuenta} />
      )}
      <Button onClick={() => empezar(todas)}>Repetir las {todas.length}</Button>
      <Button onClick={irAlInicio}>Ver las familias</Button>
    </>
  )
}

/** "De las 9: 2 dominadas · 5 aprendidas · 2 por repasar", sin cuentas en 0. */
function EstadoFamilia({ c }: { c: Cuenta }) {
  const partes = [
    c.dominadas && `${c.dominadas} ${c.dominadas > 1 ? 'dominadas' : 'dominada'}`,
    c.aprendidas && aprendidas(c.aprendidas),
    c.porRepasar && `${c.porRepasar} por repasar`,
    c.sinResponder && `${c.sinResponder} sin responder`,
  ].filter(Boolean) as string[]
  return (
    <p className="font-semibold" data-resumen>
      De las {c.total}: <Separados partes={partes} />
    </p>
  )
}

/** Qué le falta a cada grupo para quedar dominado. */
function QueFalta({ c }: { c: Cuenta }) {
  if (c.dominadas === c.total)
    return <p data-falta>Dominas toda la familia. Vuelve otro día para comprobar que no se te olvidó.</p>
  const uno = (n: number, singular: string, plural: string) => (n > 1 ? plural : singular)
  return (
    <ul className="grid list-disc gap-2 pl-6" data-falta>
      {c.aprendidas > 0 && (
        <li>
          {aprendidas(c.aprendidas)}: {avisoAprendidas(c)}. Si {uno(c.aprendidas, 'la aciertas', 'las aciertas')} a la
          primera, {uno(c.aprendidas, 'queda dominada', 'quedan dominadas')}.
        </li>
      )}
      {c.porRepasar > 0 && (
        <li>
          {c.porRepasar} por repasar: {uno(c.porRepasar, 'aciértala', 'aciértalas')} a la primera mañana y otro día
          más.
        </li>
      )}
      {c.sinResponder > 0 && (
        <li>
          {c.sinResponder} sin responder: {uno(c.sinResponder, 'aciértala', 'aciértalas')} a la primera en 2 días de
          práctica.
        </li>
      )}
    </ul>
  )
}
