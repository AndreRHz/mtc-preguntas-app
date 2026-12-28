import { Disco } from '@/componentes/Disco'
import { imagen, preguntasDe } from '@/datos/preguntas'
import { FAMILIAS } from '@/familias'
import type { Avance } from '@/lib/avance'
import { Button } from '@/components/ui/button'

export function Inicio({ avance, abrir }: { avance: Avance; abrir: (id: string) => void }) {
  return (
    <>
      <h1>Aprende la regla completa, no solo la respuesta</h1>
      <div className="mt-[26px] grid grid-cols-[repeat(auto-fit,minmax(min(100%,300px),1fr))] gap-[18px]">
        {FAMILIAS.map((f) => {
          const lista = preguntasDe(f.nombre)
          const dominadas = lista.filter((n) => avance.preguntas[n]?.alPrimero).length
          return (
            <Button key={f.id} variant="tarjeta" data-familia={f.id} onClick={() => abrir(f.id)} className="flex-col items-stretch gap-3 p-5">
              <span className="flex h-[190px] items-center justify-center gap-2.5" aria-hidden>
                {f.portada.map((x, i) =>
                  'disco' in x ? (
                    <Disco key={i} valor={x.disco} tam={x.tam} />
                  ) : (
                    <img key={i} src={imagen(x.img)} alt="" style={{ height: x.alto }} className="w-auto" />
                  ),
                )}
              </span>
              <h2>{f.nombre}</h2>
              <span className="font-semibold">
                {dominadas ? `Dominas ${dominadas} de ${lista.length} preguntas` : `${lista.length} preguntas del balotario, sin empezar`}
              </span>
            </Button>
          )
        })}
      </div>
    </>
  )
}
