import { PREGUNTAS } from '@/datos/preguntas'
import { type Avance, CLAVE_AVANCE, diaLocal, migrar, RESTAURADO } from '@/lib/avance'
import { contar, type Cuenta } from '@/lib/cuenta'
import { CANTIDAD, CLAVE_SIMULACRO, MODOS, type Modo, respondidas, type Simulacro } from '@/lib/simulacro'

/** Lo que había antes de la última restauración, para deshacerla. */
export const CLAVE_DESHACER = 'balotario-a1-deshacer'
const APP = 'balotario-a1'
const VERSION = 1

/** El archivo .json de la copia. */
export type Copia = {
  app: typeof APP
  version: typeof VERSION
  /** Cuándo se hizo la copia (ISO). */
  fecha: string
  avance: Avance
  /** Incluye el intento en curso, si hay uno. */
  simulacro: Simulacro
}

export function hacerCopia(avance: Avance, simulacro: Simulacro, ahora = new Date()): Copia {
  return { app: APP, version: VERSION, fecha: ahora.toISOString(), avance, simulacro }
}

/** Guarda la copia como archivo en el dispositivo. */
export function descargar(copia: Copia) {
  const blob = new Blob([JSON.stringify(copia, null, 1)], { type: 'application/json' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  // El día del reloj del celular, no el de UTC (en Lima, después de las 7 p. m. ya es mañana en UTC).
  a.download = `balotario-a1-copia-${diaLocal(new Date(copia.fecha))}.json`
  document.body.append(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

// ---------- Validar ----------

const DANADO = 'El archivo está dañado: no se puede leer como copia. No se cambió nada.'
const OTRA_APP = 'Este archivo no es una copia de esta app. No se cambió nada.'
const NUEVA = 'Esta copia es de una versión más nueva de la app. Actualiza la app y vuelve a intentarlo. No se cambió nada.'

export type Lectura = { ok: true; copia: Copia } | { ok: false; motivo: string }

const esObjeto = (x: unknown): x is Record<string, unknown> => typeof x === 'object' && x !== null && !Array.isArray(x)
const entero = (x: unknown, min = 0, max = Infinity) => Number.isInteger(x) && (x as number) >= min && (x as number) <= max
const numero = (x: unknown) => typeof x === 'number' && Number.isFinite(x)
const pregunta = (x: unknown) => entero(Number(x), 1) && Number(x) in PREGUNTAS
const lista = (x: unknown, f: (y: unknown) => boolean) => Array.isArray(x) && x.every(f)
const fecha = (x: unknown) => typeof x === 'string' && !Number.isNaN(Date.parse(x))
/** Índice de una alternativa de la pregunta n. */
const alternativa = (n: unknown, x: unknown) => entero(x, 0, PREGUNTAS[Number(n)].alternativas.length - 1)
const respuestas = (x: unknown) => esObjeto(x) && Object.entries(x).every(([n, v]) => pregunta(n) && alternativa(n, v))

function avanceValido(a: Record<string, unknown>) {
  const preguntas = a.preguntas ?? {}
  if (!esObjeto(preguntas)) return false
  for (const [n, p] of Object.entries(preguntas)) {
    if (!pregunta(n) || !esObjeto(p) || !entero(p.aciertos) || !entero(p.fallos) || !fecha(p.ultima)) return false
    if (a.version === 2 ? !entero(p.diasBien) : typeof p.alPrimero !== 'boolean') return false
  }
  const ejercicios = a.ejercicios ?? {}
  if (!esObjeto(ejercicios) || !Object.values(ejercicios).every((v) => v === true)) return false
  const rondas = a.rondas ?? {}
  if (!esObjeto(rondas)) return false
  return Object.values(rondas).every(
    (r) =>
      esObjeto(r) &&
      lista(r.cola, pregunta) &&
      entero(r.total) &&
      lista(r.resueltas, pregunta) &&
      lista(r.malas, pregunta) &&
      lista(r.orden, (i) => entero(i, 0, 3)) &&
      (r.elegida === null || entero(r.elegida, 0, 3)),
  )
}

/** Las copias de antes del modo no lo traen: cuentan como "Al azar". */
const modoValido = (m: unknown) => m === undefined || MODOS.includes(m as Modo)

function simulacroValido(s: Record<string, unknown>) {
  const i = s.intento
  if (i !== null && i !== undefined) {
    if (!esObjeto(i) || typeof i.id !== 'string' || !numero(i.inicio) || !numero(i.fin)) return false
    if (!modoValido(i.modo)) return false
    if (!lista(i.preguntas, pregunta) || (i.preguntas as unknown[]).length !== CANTIDAD) return false
    if (!entero(i.pos, 0, CANTIDAD - 1) || !respuestas(i.respuestas) || !esObjeto(i.orden)) return false
    const orden = i.orden
    const bienOrdenada = (n: number) => {
      const o = orden[n]
      const total = PREGUNTAS[n].alternativas.length
      return lista(o, (x) => alternativa(n, x)) && (o as number[]).length === total && new Set(o as number[]).size === total
    }
    if (!(i.preguntas as number[]).every(bienOrdenada)) return false
  }
  return lista(
    s.historial ?? [],
    (h) =>
      esObjeto(h) &&
      typeof h.id === 'string' &&
      numero(h.inicio) &&
      numero(h.termino) &&
      lista(h.preguntas, pregunta) &&
      respuestas(h.respuestas) &&
      modoValido(h.modo) &&
      (h.como === 'entregado' || h.como === 'tiempo'),
  )
}

/** Revisa el texto de un archivo sin cambiar nada. */
export function leerCopia(texto: string): Lectura {
  let c: unknown
  try {
    c = JSON.parse(texto)
  } catch {
    return { ok: false, motivo: DANADO }
  }
  if (!esObjeto(c)) return { ok: false, motivo: DANADO }
  if (c.app !== APP) return { ok: false, motivo: OTRA_APP }
  if (!entero(c.version, 1)) return { ok: false, motivo: DANADO }
  if ((c.version as number) > VERSION) return { ok: false, motivo: NUEVA }
  const { avance: a, simulacro: s } = c
  if (!esObjeto(a) || !esObjeto(s) || !fecha(c.fecha)) return { ok: false, motivo: DANADO }
  if (!entero(a.version, 1) || !entero(s.version, 1)) return { ok: false, motivo: DANADO }
  if ((a.version as number) > 2 || (s.version as number) > 1) return { ok: false, motivo: NUEVA }
  if (!avanceValido(a) || !simulacroValido(s)) return { ok: false, motivo: DANADO }
  const simulacro: Simulacro = { version: 1, intento: (s.intento as Simulacro['intento']) ?? null, historial: (s.historial as Simulacro['historial']) ?? [] }
  return { ok: true, copia: { app: APP, version: VERSION, fecha: c.fecha as string, avance: migrar(a), simulacro } }
}

// ---------- Resumen ----------

export type Resumen = {
  /** Dominadas, aprendidas y por repasar de las 200, como en el inicio. */
  cuenta: Cuenta
  simulacros: number
  /** Intento en curso: cuántas respondió, si ya venció y cuánto queda. */
  intento: { respondidas: number; vencido: boolean; quedaMs: number } | null
}

export function resumir(avance: Avance, simulacro: Simulacro, ahora = Date.now()): Resumen {
  const i = simulacro.intento
  return {
    cuenta: contar(avance.preguntas, Object.keys(PREGUNTAS).map(Number)),
    simulacros: simulacro.historial.length,
    intento: i ? { respondidas: respondidas(i), vencido: ahora >= i.fin, quedaMs: i.fin - ahora } : null,
  }
}

// ---------- Escribir sin dejar nada a medias ----------

/**
 * Escribe varias claves a la vez. Si alguna falla, o al leerla no quedó igual,
 * devuelve todas a como estaban. null borra la clave.
 */
function escribir(cambios: Record<string, string | null>): boolean {
  const antes = Object.fromEntries(Object.keys(cambios).map((k) => [k, localStorage.getItem(k)]))
  const poner = (k: string, v: string | null) => (v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v))
  try {
    for (const [k, v] of Object.entries(cambios)) poner(k, v)
    if (Object.entries(cambios).every(([k, v]) => localStorage.getItem(k) === v)) return true
  } catch {
    // Se devuelve todo abajo.
  }
  for (const [k, v] of Object.entries(antes)) {
    try {
      poner(k, v)
    } catch {
      // Si ni siquiera esto se puede, lo que no se escribió sigue como estaba.
    }
  }
  return false
}

const avisar = () => dispatchEvent(new Event(RESTAURADO))

/** Reemplaza el avance y el simulacro por la copia. Guarda lo de ahora para deshacer. */
export function restaurar(copia: Copia, ahora = new Date()): boolean {
  const deshacer = JSON.stringify({
    fecha: ahora.toISOString(),
    avance: localStorage.getItem(CLAVE_AVANCE),
    simulacro: localStorage.getItem(CLAVE_SIMULACRO),
  })
  const ok = escribir({
    [CLAVE_DESHACER]: deshacer,
    [CLAVE_AVANCE]: JSON.stringify(copia.avance),
    [CLAVE_SIMULACRO]: JSON.stringify(copia.simulacro),
  })
  if (ok) avisar()
  return ok
}

type Deshacer = { fecha: string; avance: string | null; simulacro: string | null }

/** Lo guardado para deshacer la última restauración, si hay. */
export function paraDeshacer(): Deshacer | null {
  try {
    const d = JSON.parse(localStorage.getItem(CLAVE_DESHACER) ?? 'null')
    return esObjeto(d) && fecha(d.fecha) ? (d as Deshacer) : null
  } catch {
    return null
  }
}

/** Vuelve a lo que había antes de la última restauración. */
export function deshacer(): boolean {
  const d = paraDeshacer()
  if (!d) return false
  const ok = escribir({ [CLAVE_AVANCE]: d.avance, [CLAVE_SIMULACRO]: d.simulacro, [CLAVE_DESHACER]: null })
  if (ok) avisar()
  return ok
}
