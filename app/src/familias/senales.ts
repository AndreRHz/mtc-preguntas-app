// Las 10 familias de señales verticales, leídas de datos/fichas/senales-verticales.json.
// Los textos no se copian aquí: se usan tal cual vienen del JSON.
// TypeScript revisa la forma del JSON contra los tipos de tipos.ts;
// pruebas/validar_fichas.py revisa el contenido (ids, imágenes, respuestas).
import json from '@datos/fichas/senales-verticales.json'
import type { Familia } from './tipos'

/** En el JSON, "tipo" es un texto cualquiera: se comprueba que sea el esperado. */
function tipo<T extends string>(valor: string, esperado: T): T {
  if (valor !== esperado) throw new Error(`senales-verticales.json: tipo "${valor}", se esperaba "${esperado}"`)
  return esperado
}

/** TypeScript une las claves de las 10 familias: se quedan solo las presentes. */
const presentes = <T>(o: Record<string, T | undefined>) =>
  Object.fromEntries(Object.entries(o).filter((e): e is [string, T] => e[1] !== undefined))

export const SENALES_VERTICALES: Familia[] = json.familias.map((f) => ({
  ...f,
  portada: f.portada.map((img) => ({ img, alto: 110 })),
  explicaciones: presentes(f.explicaciones),
  resaltar: presentes(f.resaltar),
  ficha: { ...f.ficha, tipo: tipo(f.ficha.tipo, 'senales') },
  ejercicio: { ...f.ejercicio, tipo: tipo(f.ejercicio.tipo, 'elegir') },
}))
