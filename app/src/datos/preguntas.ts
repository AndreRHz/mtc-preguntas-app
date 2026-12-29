// Lee las preguntas directamente de datos/preguntas.json (fuera de app/).
// Vite lo incluye en la versión compilada; en desarrollo lo permite vite.config.ts.
import crudas from '@datos/preguntas.json'
import familiasJson from '@datos/familias.json'

export type Pregunta = {
  n: number
  tema: string
  familia: string
  texto: string
  /** Sin la letra del inicio ("a) "). El índice 0 es la a. */
  alternativas: string[]
  /** Índice de la clave del balotario: 0 = a, 1 = b… */
  clave: number
  img: boolean
  nota: string
}

type Cruda = { n: number; tema: string; familia: string; q: string; alts: string[]; clave: string; img: boolean; nota: string }

// Las mismas limpiezas de texto que hacía scripts/4_armar_prototipo.py
const limpiar = (s: string) => s.replace(/\s+,/g, ',').replace(/(\d)km/g, '$1 km')
const sinSignoSuelto = (s: string) => (s.startsWith('¿') && !s.includes('?') ? s.slice(1) : s)

export const PREGUNTAS: Record<number, Pregunta> = Object.fromEntries(
  (crudas as Cruda[]).map((r) => [
    r.n,
    {
      n: r.n,
      tema: r.tema,
      familia: r.familia,
      texto: sinSignoSuelto(limpiar(r.q)),
      alternativas: r.alts.map((a) => limpiar(a.replace(/^[a-d]\)\s*/, ''))),
      clave: 'abcd'.indexOf(r.clave),
      img: r.img,
      nota: r.nota,
    },
  ]),
)

/** Números de las preguntas de una familia, según preguntas.json. */
export const preguntasDe = (familia: string) =>
  Object.values(PREGUNTAS).filter((p) => p.familia === familia).map((p) => p.n)

type FamiliaListada = { id: number; tema: string; familia: string }
const LISTA = familiasJson as FamiliaListada[]

export const TOTAL_FAMILIAS = LISTA.length

/** Tema de cada familia, según datos/familias.json. */
export const TEMA_DE: Record<string, string> = Object.fromEntries(LISTA.map((f) => [f.familia, f.tema]))

/** Posición de cada familia en datos/familias.json. */
export const ORDEN_FAMILIA: Record<string, number> = Object.fromEntries(LISTA.map((f) => [f.familia, f.id]))

/** Ruta de la imagen NNN.png (la genera scripts/5_imagenes_app.py). */
export const imagen = (n: number) => `${import.meta.env.BASE_URL}img/${String(n).padStart(3, '0')}.png`
