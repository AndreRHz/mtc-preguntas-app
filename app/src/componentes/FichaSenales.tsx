import { useState } from 'react'
import { ilus } from '@/datos/ilustraciones'
import { imagen } from '@/datos/preguntas'
import type { FichaSenales as Ficha, Senal } from '@/familias/tipos'
import { cn } from 'cn'

/** Más ancha que esto (ancho / alto), la imagen va encima del texto y a todo lo ancho. */
const ANCHA = 1.4

/** Ficha de señales: grupos con su idea y, en cada señal, imagen o dibujo, descripción, significado y "ojo". */
export function FichaSenales({ ficha, resaltar }: { ficha: Ficha; resaltar: string[] }) {
  return (
    <div className="grid gap-6">
      {ficha.grupos.map((g) => (
        <section
          key={g.id}
          data-id={g.id}
          className={cn('grid gap-3 rounded-xl', resaltar.includes(g.id) && 'bg-resaltado p-3 outline-3 outline-senal')}
        >
          <div>
            <h3>{g.titulo}</h3>
            <p className="text-muted-foreground">{g.idea}</p>
          </div>
          {g.senales?.length ? (
            <div className="grid gap-2.5 min-[700px]:grid-cols-2">
              {g.senales.map((s) => (
                <Tarjeta key={s.id} senal={s} marcada={resaltar.includes(s.id)} />
              ))}
            </div>
          ) : null}
        </section>
      ))}
    </div>
  )
}

function Tarjeta({ senal: s, marcada }: { senal: Senal; marcada: boolean }) {
  // La forma se decide por la proporción real de la imagen, al cargarla.
  const [ancha, setAncha] = useState(false)
  return (
    <div
      data-id={s.id}
      data-ancha={ancha || undefined}
      className={cn(
        'flex gap-3.5 rounded-[10px] bg-card p-3',
        ancha ? 'flex-col min-[700px]:col-span-2' : 'items-center',
        marcada && 'bg-resaltado outline-3 outline-senal',
      )}
    >
      {s.img !== undefined && (
        <img
          src={imagen(s.img)}
          alt={s.dibujo}
          onLoad={(e) => setAncha(e.currentTarget.naturalWidth / e.currentTarget.naturalHeight > ANCHA)}
          className={ancha ? 'mx-auto max-h-48 w-full object-contain' : 'h-20 w-20 flex-none object-contain'}
        />
      )}
      {s.ilus !== undefined && (
        // Grande: en las líneas hay que ver de qué lado está cada una.
        <img src={ilus(s.ilus)} alt={s.dibujo} className="size-32 flex-none" />
      )}
      <div className="grid gap-0.5 text-[15px] leading-snug">
        <p className="text-muted-foreground">{s.dibujo}</p>
        <p className="text-[17px] font-bold">{s.significa}</p>
        {s.ojo && (
          <p>
            <b>Ojo:</b> {s.ojo}
          </p>
        )}
      </div>
    </div>
  )
}
