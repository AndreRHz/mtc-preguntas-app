import { useEffect, useState } from 'react'
import { Check, CheckCheck, ChevronDown, Clock, X, type LucideIcon } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible'
import { Progress } from '@/components/ui/progress'
import { Disco } from '@/componentes/Disco'
import { Separados } from '@/componentes/Separados'
import { TuAvance } from '@/componentes/TuAvance'
import { ilus } from '@/datos/ilustraciones'
import { imagen, preguntasDe, TEMA_DE } from '@/datos/preguntas'
import { FAMILIAS } from '@/familias'
import type { Familia } from '@/familias/tipos'
import type { Avance } from '@/lib/avance'
import { cn } from 'cn'
import { irSimulacro } from '@/lib/ruta'
import { aprobado, CANTIDAD, MINUTOS, nota, PARA_APROBAR, reloj, type Simulacro } from '@/lib/simulacro'
import { contar, empezada, principal, resto, restoConAviso, simbolo, type Cuenta, type Simbolo } from '@/lib/cuenta'

/** Familias agrupadas por tema, en el orden de FAMILIAS. */
function porTema(): [string, Familia[]][] {
  const temas = new Map<string, Familia[]>()
  for (const f of FAMILIAS) {
    const tema = TEMA_DE[f.nombre] ?? 'Otros'
    temas.set(tema, [...(temas.get(tema) ?? []), f])
  }
  return [...temas]
}

/**
 * Tema que se abre al abrir o recargar la app: el primero con preguntas por
 * repasar; si no hay, el primero con aprendidas; si tampoco, el primero sin terminar.
 * Si todo está dominado, el primero.
 */
function temaInicial(avance: Avance, temas: [string, Familia[]][]): string | undefined {
  const cuentas = temas.map(
    ([t, fs]) =>
      [
        t,
        contar(
          avance.preguntas,
          fs.flatMap((f) => preguntasDe(f.nombre)),
        ),
      ] as const,
  )
  const primero = (cumple: (c: Cuenta) => boolean) => cuentas.find(([, c]) => cumple(c))?.[0]
  return (
    primero((c) => c.porRepasar > 0) ??
    primero((c) => c.aprendidas > 0) ??
    primero((c) => c.dominadas < c.total) ??
    temas[0]?.[0]
  )
}

type Props = {
  avance: Avance
  abrir: (id: string) => void
  /** Familia de la que se vuelve. Sin ella (al abrir o recargar), se usa temaInicial. */
  desde?: string
  simulacro: Simulacro
  ahora: number
}

export function Inicio({ avance, abrir, desde, simulacro, ahora }: Props) {
  const temas = porTema()
  const [abiertos, setAbiertos] = useState<string[]>(() => {
    const deFamilia = desde && FAMILIAS.find((f) => f.id === desde)
    const tema = deFamilia ? (TEMA_DE[deFamilia.nombre] ?? 'Otros') : temaInicial(avance, temas)
    return tema ? [tema] : []
  })
  const cambiar = (tema: string, abierto: boolean) =>
    setAbiertos((a) => (abierto ? [...a, tema] : a.filter((t) => t !== tema)))

  // Al volver de una familia, la pantalla queda a su altura y con el foco en ella.
  useEffect(() => {
    if (!desde) return
    const fila = document.querySelector<HTMLElement>(`[data-familia="${CSS.escape(desde)}"]`)
    fila?.scrollIntoView({ block: 'center' })
    fila?.focus({ preventScroll: true })
  }, [desde])

  return (
    <>
      <p className="mb-2 text-[15px] font-semibold text-muted-foreground" data-que-es>
        Simulacro y práctica gratis del examen de conocimientos para el brevete A1 (A-I) en Perú.
      </p>
      <h1>Aprende la regla completa, no solo la respuesta</h1>
      <p className="mt-2 text-muted-foreground" data-regla>
        Aprendida: la aciertas a la primera. Dominada: la aciertas a la primera también otro día.
      </p>
      <Leyenda />
      <TarjetaSimulacro s={simulacro} ahora={ahora} />
      <div className="mt-[26px] grid gap-7">
        {temas.map(([tema, familias]) => {
          const c = contar(
            avance.preguntas,
            familias.flatMap((f) => preguntasDe(f.nombre)),
          )
          const cuantas = `${familias.length} ${familias.length > 1 ? 'familias' : 'familia'}`
          const abierto = abiertos.includes(tema)
          return (
            <Collapsible key={tema} open={abierto} onOpenChange={(v) => cambiar(tema, v)} asChild>
              <section data-tema={tema} data-abierto={abierto || undefined} className="grid gap-3">
                <div className="grid gap-1.5">
                  <h2 className="text-[25px]">
                    <CollapsibleTrigger className="group flex min-h-12 w-full cursor-pointer items-center justify-between gap-3 text-left">
                      {tema}
                      <ChevronDown
                        className="size-7 flex-none transition-transform group-data-[state=open]:rotate-180"
                        aria-hidden
                      />
                    </CollapsibleTrigger>
                  </h2>
                  <p className="text-[15px] text-muted-foreground" data-estado-tema>
                    <Separados
                      partes={
                        empezada(c)
                          ? [cuantas, principal(c), ...resto(c)]
                          : [cuantas, `${c.total} preguntas, sin empezar`]
                      }
                    />
                  </p>
                  <Progress
                    value={(c.dominadas / c.total) * 100}
                    className="h-2 bg-border"
                    aria-label={`Avance en ${tema}`}
                  />
                </div>
                <CollapsibleContent className="grid gap-2.5 min-[700px]:grid-cols-2">
                  {familias.map((f) => (
                    <FilaFamilia
                      key={f.id}
                      familia={f}
                      cuenta={contar(avance.preguntas, preguntasDe(f.nombre))}
                      abrir={abrir}
                    />
                  ))}
                </CollapsibleContent>
              </section>
            </Collapsible>
          )
        })}
      </div>
      <TuAvance avance={avance} simulacro={simulacro} />
    </>
  )
}

/** Entrada al simulacro, arriba de los temas. */
function TarjetaSimulacro({ s, ahora }: { s: Simulacro; ahora: number }) {
  const ultimo = s.historial[0]
  return (
    <section className="mt-[26px] grid gap-3 rounded-xl border-2 border-senal bg-card p-4" data-simulacro-inicio>
      <h2 className="text-[25px]">Simulacro del examen</h2>
      {s.intento ? (
        <>
          <p data-estado-simulacro>
            <Separados
              partes={[`En curso: quedan ${reloj(s.intento.fin - ahora)}`, `${s.intento.pos} de ${CANTIDAD} respondidas`]}
            />
          </p>
          <Button variant="default" data-ir-simulacro onClick={() => irSimulacro()}>
            Continuar el simulacro
          </Button>
        </>
      ) : (
        <>
          <p data-estado-simulacro>
            {CANTIDAD} preguntas, {MINUTOS} minutos y {PARA_APROBAR} para aprobar, sin ayudas.
            {ultimo && (
              <>
                {' '}
                Último: <b>{aprobado(ultimo) ? 'aprobado' : 'no aprobado'}</b>, {nota(ultimo)} de {CANTIDAD}.
              </>
            )}
          </p>
          <Button variant="default" data-ir-simulacro onClick={() => irSimulacro()}>
            Hacer un simulacro
          </Button>
          {ultimo && <Button onClick={() => irSimulacro('resultado')}>Ver el último resultado</Button>}
        </>
      )}
    </section>
  )
}

function FilaFamilia({
  familia: f,
  cuenta: c,
  abrir,
}: {
  familia: Familia
  cuenta: Cuenta
  abrir: (id: string) => void
}) {
  const portada = f.portada[0]
  return (
    <Button variant="tarjeta" data-familia={f.id} onClick={() => abrir(f.id)} className="w-full gap-3.5 p-3">
      <span className="flex size-16 flex-none items-center justify-center" aria-hidden>
        {'disco' in portada ? (
          <Disco valor={portada.disco} tam={56} />
        ) : 'ilus' in portada ? (
          <img src={ilus(portada.ilus)} alt="" className="size-16" />
        ) : (
          <img src={imagen(portada.img)} alt="" className="max-h-16 max-w-16 object-contain" />
        )}
      </span>
      <span className="grid min-w-0 flex-1 gap-0.5">
        <span className="text-[19px] leading-tight font-extrabold">{f.nombre}</span>
        {empezada(c) ? (
          <span className="text-[15px]" data-estado>
            {principal(c)}
            {resto(c).length > 0 && (
              <span className="block font-normal text-muted-foreground">
                <Separados partes={restoConAviso(c)} />
              </span>
            )}
          </span>
        ) : (
          <span className="text-[15px]" data-estado>
            {c.total} preguntas del balotario, sin empezar
          </span>
        )}
      </span>
      <IconoSimbolo s={simbolo(c)} sinEmpezar={!empezada(c)} />
    </Button>
  )
}

const SIMBOLOS: Record<Simbolo, { Icono: LucideIcon; color: string; leyenda: string; lector: string }> = {
  repasar: { Icono: X, color: 'text-simbolo-rojo', leyenda: 'Hay por repasar', lector: 'Tiene preguntas por repasar.' },
  pendiente: {
    Icono: Clock,
    color: 'text-simbolo-naranja',
    leyenda: 'Falta responder',
    lector: 'Tiene preguntas sin responder.',
  },
  respondida: {
    Icono: Check,
    color: 'text-simbolo-verde',
    leyenda: 'Todas respondidas',
    lector: 'Todas respondidas, ninguna por repasar.',
  },
  dominada: { Icono: CheckCheck, color: 'text-simbolo-verde', leyenda: 'Todas dominadas', lector: 'Todas dominadas.' },
}
const EN_LEYENDA: Simbolo[] = ['repasar', 'pendiente', 'respondida', 'dominada']

/** Símbolo de la familia: forma distinta en cada caso, para no depender solo del color. */
function IconoSimbolo({ s, sinEmpezar }: { s: Simbolo; sinEmpezar: boolean }) {
  const { Icono, color, lector } = SIMBOLOS[s]
  return (
    <span className="flex flex-none items-center self-center" data-simbolo={s}>
      <Icono className={cn('size-6', color)} strokeWidth={2.75} aria-hidden />
      <span className="sr-only">{sinEmpezar ? 'Sin empezar.' : lector}</span>
    </span>
  )
}

/** Qué quiere decir cada símbolo. */
function Leyenda() {
  return (
    <ul className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[15px] text-muted-foreground" data-leyenda>
      {EN_LEYENDA.map((s) => {
        const { Icono, color, leyenda } = SIMBOLOS[s]
        return (
          <li key={s} className="flex items-center gap-1.5 whitespace-nowrap">
            <Icono className={cn('size-5 flex-none', color)} strokeWidth={2.75} aria-hidden />
            {leyenda}
          </li>
        )
      })}
    </ul>
  )
}
