import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Disco } from '@/componentes/Disco'
import { Separados } from '@/componentes/Separados'
import { ilus } from '@/datos/ilustraciones'
import { imagen, preguntasDe, TEMA_DE } from '@/datos/preguntas'
import { FAMILIAS } from '@/familias'
import type { Familia } from '@/familias/tipos'
import type { Avance } from '@/lib/avance'
import { contar, empezada, principal, resto, type Cuenta } from '@/lib/cuenta'

/** Familias agrupadas por tema, en el orden de FAMILIAS. */
function porTema(): [string, Familia[]][] {
  const temas = new Map<string, Familia[]>()
  for (const f of FAMILIAS) {
    const tema = TEMA_DE[f.nombre] ?? 'Otros'
    temas.set(tema, [...(temas.get(tema) ?? []), f])
  }
  return [...temas]
}

export function Inicio({ avance, abrir }: { avance: Avance; abrir: (id: string) => void }) {
  return (
    <>
      <h1>Aprende la regla completa, no solo la respuesta</h1>
      <p className="mt-2 text-muted-foreground" data-regla>
        Dominas una pregunta cuando la aciertas a la primera en 2 días de práctica seguidos.
      </p>
      <div className="mt-[26px] grid gap-9">
        {porTema().map(([tema, familias]) => {
          const c = contar(avance.preguntas, familias.flatMap((f) => preguntasDe(f.nombre)))
          const cuantas = `${familias.length} ${familias.length > 1 ? 'familias' : 'familia'}`
          return (
            <section key={tema} data-tema={tema} className="grid gap-3">
              <div className="grid gap-1.5">
                <h2 className="text-[25px]">{tema}</h2>
                <p className="text-[15px] text-muted-foreground" data-estado-tema>
                  <Separados
                    partes={
                      empezada(c) ? [cuantas, principal(c), ...resto(c)] : [cuantas, `${c.total} preguntas, sin empezar`]
                    }
                  />
                </p>
                <Progress value={(c.dominadas / c.total) * 100} className="h-2 bg-border" aria-label={`Avance en ${tema}`} />
              </div>
              <div className="grid gap-2.5 min-[700px]:grid-cols-2">
                {familias.map((f) => (
                  <FilaFamilia key={f.id} familia={f} cuenta={contar(avance.preguntas, preguntasDe(f.nombre))} abrir={abrir} />
                ))}
              </div>
            </section>
          )
        })}
      </div>
    </>
  )
}

function FilaFamilia({ familia: f, cuenta: c, abrir }: { familia: Familia; cuenta: Cuenta; abrir: (id: string) => void }) {
  const portada = f.portada[0]
  return (
    <Button variant="tarjeta" data-familia={f.id} onClick={() => abrir(f.id)} className="gap-3.5 p-3">
      <span className="flex size-16 flex-none items-center justify-center" aria-hidden>
        {'disco' in portada ? (
          <Disco valor={portada.disco} tam={56} />
        ) : 'ilus' in portada ? (
          <img src={ilus(portada.ilus)} alt="" className="size-16" />
        ) : (
          <img src={imagen(portada.img)} alt="" className="max-h-16 max-w-16 object-contain" />
        )}
      </span>
      <span className="grid gap-0.5">
        <span className="text-[19px] leading-tight font-extrabold">{f.nombre}</span>
        {empezada(c) ? (
          <span className="text-[15px]" data-estado>
            {principal(c)}
            {resto(c).length > 0 && (
              <span className="block font-normal text-muted-foreground">
                <Separados partes={resto(c)} />
              </span>
            )}
          </span>
        ) : (
          <span className="text-[15px]" data-estado>
            {c.total} preguntas del balotario, sin empezar
          </span>
        )}
      </span>
    </Button>
  )
}
