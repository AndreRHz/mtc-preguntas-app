// Familias leídas de los JSON de datos/fichas/. Los textos no se copian aquí:
// se usan tal cual vienen del JSON.
// Para un tema nuevo: importa su JSON y súmalo en ARCHIVOS. TypeScript revisa su
// forma contra los tipos de tipos.ts; pruebas/validar_fichas.py revisa el contenido
// (ids, imágenes, dibujos, respuestas) y que todos los JSON estén en ARCHIVOS.
import conduccionSegura from '@datos/fichas/conduccion-segura.json'
import documentosSoatAccidentes from '@datos/fichas/documentos-soat-accidentes.json'
import licenciaInfracciones from '@datos/fichas/licencia-infracciones.json'
import luces from '@datos/fichas/luces.json'
import maniobras from '@datos/fichas/maniobras.json'
import partesDeLaVia from '@datos/fichas/partes-de-la-via.json'
import preferenciaDePaso from '@datos/fichas/preferencia-de-paso.json'
import semaforosPoliciaMarcas from '@datos/fichas/semaforos-policia-marcas.json'
import senalesVerticales from '@datos/fichas/senales-verticales.json'
import { hayIlus } from '@/datos/ilustraciones'
import type { EjercicioElegir, Familia, FichaSenales } from './tipos'

/** Lo que trae un JSON de datos/fichas. */
type ArchivoFichas = {
  tema: string
  fuente: string
  familias: (Omit<Familia, 'portada' | 'ficha' | 'ejercicio' | 'explicaciones' | 'resaltar'> & {
    /** Un número es una imagen de datos/imagenes; un texto, un dibujo de datos/ilustraciones. */
    portada: (number | string)[]
    ficha: Omit<FichaSenales, 'tipo'> & { tipo: string }
    ejercicio: Omit<EjercicioElegir, 'tipo'> & { tipo: string }
    explicaciones: Record<string, string | undefined>
    resaltar: Record<string, string[] | undefined>
  })[]
}

const ARCHIVOS: Record<string, ArchivoFichas> = {
  'senales-verticales.json': senalesVerticales,
  'semaforos-policia-marcas.json': semaforosPoliciaMarcas,
  'preferencia-de-paso.json': preferenciaDePaso,
  'maniobras.json': maniobras,
  'licencia-infracciones.json': licenciaInfracciones,
  'luces.json': luces,
  'conduccion-segura.json': conduccionSegura,
  'documentos-soat-accidentes.json': documentosSoatAccidentes,
  'partes-de-la-via.json': partesDeLaVia,
}

/** TypeScript une las claves de todas las familias: se quedan solo las presentes. */
const presentes = <T>(o: Record<string, T | undefined>) =>
  Object.fromEntries(Object.entries(o).filter((e): e is [string, T] => e[1] !== undefined))

function cargar(archivo: string, { familias }: ArchivoFichas): Familia[] {
  /** En el JSON, "tipo" es un texto cualquiera: se comprueba que sea el esperado. */
  function tipo<T extends string>(valor: string, esperado: T): T {
    if (valor !== esperado) throw new Error(`${archivo}: tipo "${valor}", se esperaba "${esperado}"`)
    return esperado
  }
  function dibujo(nombre: string | undefined) {
    if (nombre !== undefined && !hayIlus(nombre)) throw new Error(`${archivo}: falta el dibujo "${nombre}"`)
  }
  return familias.map((f) => {
    f.ficha.grupos.forEach((g) => g.senales?.forEach((s) => dibujo(s.ilus)))
    f.ejercicio.elementos.forEach((e) => dibujo(e.ilus))
    return {
      ...f,
      portada: f.portada.map((p) => {
        if (typeof p === 'number') return { img: p, alto: 110 }
        dibujo(p)
        return { ilus: p, alto: 110 }
      }),
      explicaciones: presentes(f.explicaciones),
      resaltar: presentes(f.resaltar),
      ficha: { ...f.ficha, tipo: tipo(f.ficha.tipo, 'senales') },
      ejercicio: { ...f.ejercicio, tipo: tipo(f.ejercicio.tipo, 'elegir') },
    }
  })
}

export const FAMILIAS_JSON: Familia[] = Object.entries(ARCHIVOS).flatMap(([archivo, a]) => cargar(archivo, a))
