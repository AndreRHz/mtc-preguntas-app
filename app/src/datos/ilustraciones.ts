// Dibujos de datos/ilustraciones/<nombre>.svg. Vite los copia al compilar.
const URLS = import.meta.glob<string>('@datos/ilustraciones/*.svg', { eager: true, query: '?url', import: 'default' })

const ILUS: Record<string, string> = Object.fromEntries(
  Object.entries(URLS).map(([ruta, url]) => [ruta.slice(ruta.lastIndexOf('/') + 1, -'.svg'.length), url]),
)

export const hayIlus = (nombre: string) => nombre in ILUS

/** Dirección del dibujo, para un <img>. */
export function ilus(nombre: string): string {
  const url = ILUS[nombre]
  if (!url) throw new Error(`Falta datos/ilustraciones/${nombre}.svg`)
  return url
}
