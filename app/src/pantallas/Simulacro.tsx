import { useEffect, useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import { Separados } from '@/componentes/Separados'
import { Progress } from '@/components/ui/progress'
import { imagen, PREGUNTAS } from '@/datos/preguntas'
import { FAMILIAS } from '@/familias'
import {
  aprobado,
  AVISO_MS,
  bien,
  CANTIDAD,
  type Entregado,
  type Intento,
  MINUTOS,
  type Modo,
  MODOS,
  modoDe,
  NOMBRE_MODO,
  nota,
  PARA_APROBAR,
  porTema,
  reloj,
  respondidas,
  type Simulacro as Datos,
  usado,
} from '@/lib/simulacro'
import { irSimulacro, type VistaSimulacro } from '@/lib/ruta'
import { cn } from 'cn'

type Props = {
  vista: VistaSimulacro
  simulacro: Datos
  ahora: number
  /** false si el navegador no está guardando. */
  guardando: boolean
  /** Id del intento entregado que no se pudo guardar. */
  sinGuardar: string | null
  empezar: (modo: Modo) => void
  cambiarIntento: (f: (i: Intento) => Intento) => void
  abandonar: () => void
  entregar: (id: string, como: Entregado['como']) => Promise<void>
  /** Abre la ficha de una familia, recordando que se viene del resultado. */
  verFicha: (familia: string) => void
  irAlInicio: () => void
}

export function Simulacro(props: Props) {
  const { vista, simulacro: s } = props
  const ultimo = s.historial[0]

  // Si el intento que se veía se entregó (a mano o al llegar a 0), se pasa al resultado.
  const visto = useRef<string | undefined>(s.intento?.id)
  useEffect(() => {
    if (s.intento) visto.current = s.intento.id
    else if (visto.current && ultimo?.id === visto.current) {
      visto.current = undefined
      irSimulacro('resultado')
    }
  }, [s.intento, ultimo])

  if (vista === 'resultado' && ultimo && !s.intento)
    return <Resultado e={ultimo} historial={s.historial} {...props} />
  if (s.intento) return <Examen key={s.intento.id} i={s.intento} {...props} />
  return <Reglas {...props} />
}

// ---------- Antes de empezar ----------

const EXPLICA_MODO: Record<Modo, string> = {
  azar: '40 preguntas cualesquiera de las 200: algunos temas pueden salir más que otros.',
  equilibrado: 'Cada tema y cada familia salen según su tamaño: repasas un poco de todo.',
}

function Reglas({ simulacro: s, empezar }: Props) {
  // Queda marcado el modo del último intento.
  const [modo, setModo] = useState<Modo>(() => (s.historial[0] ? modoDe(s.historial[0]) : 'azar'))
  return (
    <>
      <h2>Simulacro del examen</h2>
      <ul className="grid list-disc gap-2 pl-6" data-reglas>
        <li>
          {CANTIDAD} preguntas, en {MINUTOS} minutos. Apruebas con {PARA_APROBAR}.
        </li>
        <li>Como en el examen: una pregunta a la vez. No puedes volver atrás ni pasar sin responder.</li>
        <li>Puedes cambiar tu respuesta hasta pulsar "Siguiente". En la {CANTIDAD}, "Entregar".</li>
        <li>Sin ayudas: hasta entregar no sabes si acertaste.</li>
        <li>Si sales o recargas, sigues en la misma pregunta. Al llegar a 0, se entrega solo y las que falten cuentan como error.</li>
        <li>Con teclado: A, B, C y D eligen; Enter pasa a la siguiente.</li>
      </ul>
      <fieldset className="grid gap-2.5" data-modos>
        <legend className="mb-2 font-extrabold">Elige cómo salen las preguntas</legend>
        {MODOS.map((m) => (
          <label
            key={m}
            data-modo={m}
            className={cn(
              'flex cursor-pointer items-start gap-3 rounded-[10px] border-2 px-4 py-3 has-focus-visible:outline-3 has-focus-visible:outline-offset-2 has-focus-visible:outline-ring',
              modo === m ? 'border-foreground bg-card' : 'border-border',
            )}
          >
            <input
              type="radio"
              name="modo"
              value={m}
              checked={modo === m}
              onChange={() => setModo(m)}
              className="mt-1 size-5 flex-none accent-current"
            />
            <span className="grid gap-0.5">
              <b>{NOMBRE_MODO[m]}</b>
              <span className="text-[15px] text-muted-foreground">{EXPLICA_MODO[m]}</span>
            </span>
          </label>
        ))}
      </fieldset>
      <Button variant="default" data-empezar onClick={() => empezar(modo)}>
        Empezar
      </Button>
      {s.historial[0] && <Button onClick={() => irSimulacro('resultado')}>Ver el último resultado</Button>}
      <Historial historial={s.historial} />
    </>
  )
}

// ---------- Intento en curso ----------

type Confirmar = 'entregar' | 'abandonar' | null

function Examen({ i, ahora, guardando, cambiarIntento, entregar, abandonar }: Props & { i: Intento }) {
  const [confirmar, setConfirmar] = useState<Confirmar>(null)
  const confirmarRef = useRef<HTMLDivElement>(null)
  const n = i.preguntas[i.pos]
  const p = PREGUNTAS[n]
  const orden = i.orden[n]
  const elegida = i.respuestas[n]
  const restante = i.fin - ahora
  const hechas = respondidas(i)
  const faltan = CANTIDAD - hechas

  const elegir = (alt: number) => cambiarIntento((x) => ({ ...x, respuestas: { ...x.respuestas, [n]: alt } }))
  const ultima = i.pos >= CANTIDAD - 1
  /** Solo hacia adelante, y solo si la pregunta actual ya tiene respuesta. */
  const siguiente = () => {
    if (elegida === undefined || ultima) return
    setConfirmar(null)
    cambiarIntento((x) =>
      x.respuestas[x.preguntas[x.pos]] === undefined || x.pos >= CANTIDAD - 1 ? x : { ...x, pos: x.pos + 1 },
    )
    // El foco no se queda en una alternativa de la pregunta nueva: otro Enter la elegiría.
    const activo = document.activeElement
    if (activo instanceof HTMLElement && activo.matches('[data-alt]')) activo.blur()
    scrollTo(0, 0)
  }

  // Con una confirmación abierta, el foco va a su texto: Enter no confirma por accidente.
  useEffect(() => {
    if (confirmar) confirmarRef.current?.focus()
  }, [confirmar])

  // Teclas: A, B, C y D eligen; Enter pasa a la siguiente. No hay tecla para volver.
  useEffect(() => {
    function tecla(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey || e.altKey) return
      const activo = document.activeElement as HTMLElement | null
      // Si el foco está en un botón o enlace, Enter solo lo activa a él.
      const enControl = activo?.closest('button, a, input, select, textarea')
      // Salvo en la alternativa ya elegida: ahí Enter pasa a la siguiente.
      const enElegida = activo?.matches('[data-alt][aria-pressed="true"]')
      if (e.key === 'Enter') {
        if (confirmar || (enControl && !enElegida)) return
        e.preventDefault() // en la elegida, que Enter no la vuelva a pulsar
        if (e.repeat) return // Enter mantenido no pasa varias
        siguiente() // sin respuesta no avanza; en la 40, Enter no entrega
        return
      }
      if (confirmar) return // con una confirmación abierta, no se cambia la respuesta
      const j = 'abcd'.indexOf(e.key.toLowerCase())
      if (j >= 0 && e.key.length === 1 && j < orden.length) elegir(orden[j])
    }
    addEventListener('keydown', tecla)
    return () => removeEventListener('keydown', tecla)
  })

  return (
    <>
      <div className="sticky top-0 z-10 -mx-1 flex items-center justify-between gap-3 bg-background px-1 py-2">
        <p className="font-semibold" data-numero>
          Pregunta {i.pos + 1} de {CANTIDAD}
        </p>
        <p
          className={cn('text-[19px] font-extrabold tabular-nums', restante <= AVISO_MS && 'text-no-texto')}
          role="timer"
          aria-label={`Quedan ${reloj(restante)} minutos`}
          data-tiempo
        >
          {reloj(restante)}
        </p>
      </div>
      {!guardando && (
        <p role="alert" className="rounded-[10px] bg-no px-4 py-3 font-semibold text-no-texto" data-sin-guardar>
          Este navegador no está guardando. Si cierras la app, pierdes el intento.
        </p>
      )}
      {restante <= AVISO_MS && (
        <p role="alert" className="rounded-[10px] bg-no px-4 py-3 font-semibold text-no-texto" data-aviso>
          Quedan 5 minutos o menos. Al llegar a 0, se entrega solo.
        </p>
      )}
      <Progress value={(hechas / CANTIDAD) * 100} className="h-2 bg-border" aria-label="Respondidas" />
      <h2 className="text-[23px]" data-pregunta={n}>
        {p.texto}
      </h2>
      {p.img && (
        <div className="flex justify-center">
          <img src={imagen(n)} alt="Imagen de la pregunta" className="h-[190px] w-auto" />
        </div>
      )}
      <div className="grid gap-2.5">
        {orden.map((alt, j) => (
          <Button
            key={alt}
            data-alt={alt}
            aria-pressed={elegida === alt}
            onClick={() => elegir(alt)}
            className={cn(elegida === alt && 'border-tinta bg-senal text-tinta')}
          >
            <b className="flex-none">{'ABCD'[j]}</b>
            <span>{p.alternativas[alt]}</span>
          </Button>
        ))}
      </div>
      {ultima ? (
        elegida === undefined && (
          <p className="text-[15px] text-muted-foreground" data-falta-responder>
            Elige una respuesta para poder entregar.
          </p>
        )
      ) : (
        <Button variant="default" data-siguiente disabled={elegida === undefined} onClick={siguiente}>
          Siguiente
        </Button>
      )}

      {confirmar === 'entregar' ? (
        <div className="grid gap-3 rounded-xl bg-card p-4" data-confirmar="entregar">
          <p ref={confirmarRef} tabIndex={-1} className="font-semibold outline-0">
            {faltan
              ? `Te ${faltan > 1 ? `faltan ${faltan}` : 'falta 1'} sin responder: ${faltan > 1 ? 'cuentan' : 'cuenta'} como error. ¿Entregas el simulacro?`
              : `Respondiste las ${CANTIDAD}. ¿Entregas el simulacro?`}
          </p>
          <Button variant="default" data-si onClick={() => void entregar(i.id, 'entregado')}>
            Entregar
          </Button>
          <Button data-no onClick={() => setConfirmar(null)}>
            Seguir respondiendo
          </Button>
        </div>
      ) : confirmar === 'abandonar' ? (
        <div className="grid gap-3 rounded-xl bg-card p-4" data-confirmar="abandonar">
          <p ref={confirmarRef} tabIndex={-1} className="font-semibold outline-0">
            Se borra este intento y no cuenta. ¿Abandonas el simulacro?
          </p>
          <Button data-si onClick={abandonar}>
            Abandonar el simulacro
          </Button>
          <Button variant="default" data-no onClick={() => setConfirmar(null)}>
            Seguir respondiendo
          </Button>
        </div>
      ) : (
        ultima &&
        elegida !== undefined && (
          <Button variant="default" data-entregar onClick={() => setConfirmar('entregar')}>
            Entregar
          </Button>
        )
      )}

      {/* Solo informa: no se puede saltar a otra pregunta. */}
      <section className="mt-6 grid gap-2.5 border-t-2 border-border pt-5" aria-labelledby="avance-simulacro" data-avance>
        <h3 id="avance-simulacro" className="text-[17px]">
          Tu avance en el simulacro
        </h3>
        <p className="text-[15px] text-muted-foreground">
          {hechas} de {CANTIDAD} respondidas
        </p>
        <ol className="grid grid-cols-10 gap-1" aria-hidden>
          {i.preguntas.map((m, k) => {
            const hecha = i.respuestas[m] !== undefined
            return (
              <li
                key={m}
                data-celda={k + 1}
                data-respondida={hecha || undefined}
                data-actual={k === i.pos || undefined}
                className={cn(
                  'flex h-7 items-center justify-center rounded text-[13px] tabular-nums',
                  hecha ? 'bg-border text-foreground' : 'border border-border text-muted-foreground',
                  k === i.pos && 'border-2 border-foreground font-bold text-foreground',
                )}
              >
                {k + 1}
              </li>
            )
          })}
        </ol>
      </section>
      {confirmar !== 'abandonar' && (
        <button
          type="button"
          data-abandonar
          onClick={() => setConfirmar('abandonar')}
          className="cursor-pointer justify-self-start py-2 font-semibold underline"
        >
          Abandonar el simulacro
        </button>
      )}
    </>
  )
}

// ---------- Resultado ----------

const buscar = (nombre: string) => FAMILIAS.find((f) => f.nombre === nombre)

function Resultado({
  e,
  historial,
  sinGuardar,
  verFicha,
  irAlInicio,
}: Props & { e: Entregado; historial: Entregado[] }) {
  const repasar = e.preguntas.filter((n) => !bien(e, n))
  return (
    <>
      <h2 data-veredicto className={aprobado(e) ? 'text-ok-texto' : 'text-no-texto'}>
        {aprobado(e) ? 'Aprobado' : 'No aprobado'}
      </h2>
      <p className="text-[19px]" data-nota>
        <b>
          {nota(e)} de {CANTIDAD}
        </b>
        <Separados partes={['', `Tiempo: ${reloj(usado(e))} de ${MINUTOS}:00`]} />
      </p>
      <p data-modo-resultado>Modo: {NOMBRE_MODO[modoDe(e)]}</p>
      <p className="text-muted-foreground">
        {e.como === 'tiempo' ? 'Se entregó solo al acabarse el tiempo. ' : ''}Para aprobar necesitas {PARA_APROBAR}.
      </p>
      {sinGuardar === e.id && (
        <p role="alert" className="rounded-[10px] bg-no px-4 py-3 font-semibold text-no-texto" data-no-guardado>
          Este navegador no pudo guardar el resultado: no queda en tu historial ni contó para tu avance.
        </p>
      )}

      <h3>Por tema</h3>
      <ul className="grid gap-3" data-por-tema>
        {porTema(e).map((t) => (
          <li key={t.tema} className="grid gap-1" data-tema-resultado={t.tema}>
            <span className="flex justify-between gap-3">
              <span>{t.tema}</span>
              <b className="flex-none tabular-nums">
                {t.bien} de {t.total}
              </b>
            </span>
            <Progress value={(t.bien / t.total) * 100} className="h-2 bg-border" aria-label={`Aciertos en ${t.tema}`} />
          </li>
        ))}
      </ul>

      <h3>{repasar.length ? `Para repasar (${repasar.length})` : `Acertaste las ${CANTIDAD}`}</h3>
      <div className="grid gap-4">
        {repasar.map((n) => {
          const p = PREGUNTAS[n]
          const f = buscar(p.familia)
          const tuya = e.respuestas[n]
          return (
            <div key={n} className="grid gap-2 rounded-[10px] bg-card px-4 py-3.5" data-repaso={n}>
              <b>{p.texto}</b>
              {p.img && <img src={imagen(n)} alt="" className="h-20 w-auto justify-self-start" />}
              <p data-tuya>
                {tuya === undefined ? (
                  <span className="font-semibold text-no-texto">Sin responder</span>
                ) : (
                  <>
                    Tu respuesta: <span className="text-no-texto">{p.alternativas[tuya]}</span>
                  </>
                )}
              </p>
              <p data-correcta>
                Correcta: <b className="text-ok-texto">{p.alternativas[p.clave]}</b>
              </p>
              {f && <p className="text-muted-foreground">{f.explicaciones[n]}</p>}
              {f && (
                <Button data-ficha={f.id} onClick={() => verFicha(f.id)}>
                  Ver la ficha: {f.nombre}
                </Button>
              )}
            </div>
          )
        })}
      </div>

      <Historial historial={historial.filter((h) => h.id !== sinGuardar)} />
      {/* Lleva a las reglas, para elegir el modo antes de empezar. */}
      <Button variant="default" data-otro onClick={() => irSimulacro()}>
        Hacer otro simulacro
      </Button>
      <Button data-ver-familias onClick={irAlInicio}>
        Ver las familias
      </Button>
    </>
  )
}

function Historial({ historial }: { historial: Entregado[] }) {
  if (!historial.length) return null
  const fecha = (ms: number) =>
    new Date(ms).toLocaleString('es-PE', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
  return (
    <section className="grid gap-2" data-historial>
      <h3>Tus intentos</h3>
      <ul className="grid gap-1.5">
        {historial.map((h) => (
          <li key={h.id} className="flex flex-wrap justify-between gap-x-4 rounded-[10px] bg-card px-4 py-2.5" data-intento>
            <span>
              <Separados partes={[fecha(h.termino), NOMBRE_MODO[modoDe(h)]]} />
            </span>
            <span>
              <b className={aprobado(h) ? 'text-ok-texto' : 'text-no-texto'}>
                {nota(h)} de {CANTIDAD}
              </b>
              <Separados partes={['', reloj(usado(h))]} />
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
