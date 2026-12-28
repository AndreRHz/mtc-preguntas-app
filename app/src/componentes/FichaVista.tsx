import { cn } from 'cn'
import { imagen } from '@/datos/preguntas'
import type { Ficha, FichaCuadricula, FichaTabla } from '@/familias/tipos'
import { Disco } from './Disco'

/** Muestra la ficha de una familia. `resaltar` marca filas o celdas por su id. */
export function FichaVista({ ficha, resaltar = [] }: { ficha: Ficha; resaltar?: string[] }) {
  return ficha.tipo === 'tabla' ? (
    <Tabla ficha={ficha} resaltar={resaltar} />
  ) : (
    <Cuadricula ficha={ficha} resaltar={resaltar} />
  )
}

const fila = 'flex items-center gap-4 border-t px-2.5 py-2.5 max-[520px]:gap-3 max-[520px]:px-1.5'
const conValores = 'gap-[clamp(14px,5vw,40px)] max-[520px]:gap-[clamp(14px,5vw,40px)]'
const columna = 'w-[58px] flex-none text-center'

function Tabla({ ficha, resaltar }: { ficha: FichaTabla; resaltar: string[] }) {
  return (
    <ul className="m-0 list-none p-0">
      <li className={cn(fila, conValores, 'items-end border-0 pt-0 pb-1.5 text-[15px] leading-tight')}>
        <div className="flex-1" />
        {ficha.columnas.map((c) => (
          <b key={c} className={columna}>
            {c}
          </b>
        ))}
      </li>
      {ficha.filas.map((f) => (
        <li
          key={f.id}
          data-id={f.id}
          className={cn(fila, f.valores && conValores, resaltar.includes(f.id) && 'bg-resaltado')}
        >
          {f.icono !== undefined && <Disco valor={f.icono} tam={62} />}
          <div className="flex-1">
            <h3>{f.titulo}</h3>
            {f.detalle && <p className="text-[15px] text-muted-foreground">{f.detalle}</p>}
          </div>
          {f.valores?.map((v, i) => (
            <span key={i} className={columna}>
              <Disco valor={v} tam={58} />
            </span>
          ))}
        </li>
      ))}
    </ul>
  )
}

/** Clases de las casillas de la cuadrícula; también las usa el ejercicio. */
export const casilla =
  'flex flex-col items-center justify-end gap-2 rounded-[10px] bg-card px-1.5 py-2.5 text-center text-[15px] leading-[1.3]'
export const encabezado = 'flex flex-col items-center justify-end p-1 text-center text-[15px] leading-[1.3] font-extrabold'
export const imgCasilla = 'h-[clamp(80px,17vw,128px)] w-auto object-contain'

function Cuadricula({ ficha, resaltar }: { ficha: FichaCuadricula; resaltar: string[] }) {
  return (
    <div className="grid grid-cols-3 gap-2">
      {ficha.columnas.map((c) => (
        <div key={c.titulo} className={encabezado}>
          {c.titulo}
        </div>
      ))}
      {ficha.celdas.map((c) => (
        <div
          key={c.id}
          data-id={c.id}
          className={cn(casilla, resaltar.includes(c.id) && 'bg-resaltado outline-3 outline-senal')}
        >
          <img src={imagen(c.img)} alt={c.alt} className={imgCasilla} />
          {c.texto}
        </div>
      ))}
    </div>
  )
}
