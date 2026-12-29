import { Fragment } from 'react'

/**
 * Une los textos con " · ". En Overpass el punto queda pegado a lo que sigue,
 * así que lleva un margen propio para que el espacio se vea. Cada parte va
 * en una sola línea.
 */
export function Separados({ partes }: { partes: string[] }) {
  return partes.map((p, i) => (
    <Fragment key={i}>
      {i > 0 && (
        <>
          {' '}
          <span className="mr-[0.3em]">·</span>{' '}
        </>
      )}
      <span className="whitespace-nowrap">{p}</span>
    </Fragment>
  ))
}
