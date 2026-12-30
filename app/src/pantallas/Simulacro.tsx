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
  empezar: () => void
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

function Reglas({ simulacro: s, empezar }: Props) {
  return (
    <>
      <h2>Simulacro del examen</h2>
      <ul className="grid list-disc gap-2 pl-6" data-reglas>
        <li>
          {CANTIDAD} preguntas al azar de las 200, en {MINUTOS} minutos. Apruebas con {PARA_APROBAR}.
        </li>
        <li>Sin ayudas: hasta entregar no sabes si acertaste.</li>
        <li>Puedes cambiar tus respuestas hasta entregar. Las que dejes sin responder cuentan como error.</li>
        <li>Si sales o recargas, puedes continuar. Al llegar a 0, se entrega solo.</li>
        <li>Con teclado: A, B, C y D eligen; Enter pasa a la siguiente.</li>
      </ul>
      <Button variant="default" data-empezar onClick={empezar}>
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
  const ir = (pos: number) => {
    setConfirmar(null)
    cambiarIntento((x) => ({ ...x, pos }))
    // El foco no se queda en una alternativa de la pregunta nueva: otro Enter la elegiría.
    const activo = document.activeElement
    if (activo instanceof HTMLElement && activo.matches('[data-alt]')) activo.blur()
    scrollTo(0, 0)
  }

  // Con una confirmación abierta, el foco va a su texto: Enter no confirma por accidente.
  useEffect(() => {
    if (confirmar) confirmarRef.current?.focus()
  }, [confirmar])

  // Teclas: A, B, C y D eligen; Enter pasa a la siguiente.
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
        if (i.pos >= CANTIDAD - 1) return // en la 40, Enter no entrega
        ir(i.pos + 1)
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
      <div className="grid grid-cols-2 gap-2.5">
        <Button data-anterior disabled={i.pos === 0} onClick={() => ir(i.pos - 1)} className="justify-center">
          Anterior
        </Button>
        <Button
          data-siguiente
          disabled={i.pos === CANTIDAD - 1}
          onClick={() => ir(i.pos + 1)}
          className="justify-center"
        >
          Siguiente
        </Button>
      </div>

      <nav aria-label="Ir a una pregunta" className="grid gap-2">
        <p className="text-[15px] text-muted-foreground">
          {hechas} de {CANTIDAD} respondidas
        </p>
        <div className="grid grid-cols-8 gap-1.5 min-[700px]:grid-cols-10">
          {i.preguntas.map((m, k) => {
            const hecha = i.respuestas[m] !== undefined
            return (
              <button
                key={m}
                type="button"
                data-celda={k + 1}
                data-respondida={hecha || undefined}
                aria-current={k === i.pos ? 'step' : undefined}
                aria-label={`Pregunta ${k + 1}, ${hecha ? 'respondida' : 'sin responder'}`}
                onClick={() => ir(k)}
                className={cn(
                  'min-h-10 cursor-pointer rounded-md border-2 text-[15px] font-semibold tabular-nums focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-ring',
                  hecha ? 'border-foreground bg-foreground text-background' : 'border-border bg-background',
                  k === i.pos && 'outline-3 outline-offset-1 outline-senal',
                )}
              >
                {k + 1}
              </button>
            )
          })}
        </div>
      </nav>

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
        <>
          <Button variant="default" data-entregar onClick={() => setConfirmar('entregar')}>
            Entregar
          </Button>
          <button
            type="button"
            data-abandonar
            onClick={() => setConfirmar('abandonar')}
            className="cursor-pointer justify-self-start py-2 font-semibold underline"
          >
            Abandonar el simulacro
          </button>
        </>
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
  empezar,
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

      <Button
        variant="default"
        onClick={() => {
          empezar()
          irSimulacro()
        }}
      >
        Hacer otro simulacro
      </Button>
      <Button onClick={irAlInicio}>Ver las familias</Button>
      <Historial historial={historial.filter((h) => h.id !== sinGuardar)} />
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
            <span>{fecha(h.termino)}</span>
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
