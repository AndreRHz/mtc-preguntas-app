import { useEffect, useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import { Pasos } from '@/componentes/Pasos'
import { TOTAL_FAMILIAS } from '@/datos/preguntas'
import { buscarFamilia, FAMILIAS } from '@/familias'
import { useAvance } from '@/lib/avance'
import { ir, useRuta } from '@/lib/ruta'
import { Comparar } from '@/pantallas/Comparar'
import { Ficha } from '@/pantallas/Ficha'
import { Inicio } from '@/pantallas/Inicio'
import { Preguntas } from '@/pantallas/Preguntas'

const bloque = 'px-[max(5vw,16px)] *:mx-auto *:max-w-[860px]'

export default function App() {
  const ruta = useRuta()
  const { avance, responder, terminarEjercicio, guardarRonda } = useAvance()
  const main = useRef<HTMLElement>(null)
  const familia = ruta.familia ? buscarFamilia(ruta.familia) : undefined
  // Última familia abierta: al volver al inicio, se abre su tema. Al abrir o
  // recargar la app no hay ninguna.
  const [ultima, setUltima] = useState<string>()
  if (familia && familia.id !== ultima) setUltima(familia.id)
  const desde = familia ? undefined : ultima

  const arriba = () => {
    scrollTo(0, 0)
    main.current?.focus({ preventScroll: true })
  }
  // Cada cambio de pantalla empieza arriba, salvo al volver al inicio desde una
  // familia: ahí el inicio deja la pantalla a la altura de esa familia.
  useEffect(() => {
    if (!desde) arriba()
  }, [ruta.vez]) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <header className={`${bloque} bg-senal py-[18px] text-tinta`}>
        <div className="flex flex-wrap items-center gap-3">
          <b className="flex-1 text-[19px] font-extrabold">Practica tu balotario A-I</b>
          {familia && (
            <Button variant="cabecera" id="familias" onClick={() => ir(null)}>
              Familias
            </Button>
          )}
        </div>
      </header>
      <main ref={main} tabIndex={-1} className={`${bloque} pt-[26px] pb-11 outline-0`}>
        {!familia ? (
          <Inicio avance={avance} abrir={(id) => ir(id)} desde={desde} />
        ) : (
          <div>
            <Pasos actual={ruta.paso} ir={(p) => ir(familia.id, p)} />
            {/* key: cada navegación empieza el paso de cero */}
            <div className="grid gap-4" key={ruta.vez}>
              {ruta.paso === 'ficha' && <Ficha familia={familia} seguir={() => ir(familia.id, 'comparar')} />}
              {ruta.paso === 'comparar' && (
                <Comparar
                  familia={familia}
                  alTerminar={() => terminarEjercicio(familia.id)}
                  irAPreguntas={() => ir(familia.id, 'preguntas')}
                />
              )}
              {ruta.paso === 'preguntas' && (
                <Preguntas
                  familia={familia}
                  responder={responder}
                  avance={avance.preguntas}
                  guardada={avance.rondas[familia.id]}
                  guardarRonda={guardarRonda}
                  irAlInicio={() => ir(null)}
                  arriba={arriba}
                />
              )}
            </div>
          </div>
        )}
      </main>
      <footer className={`${bloque} border-t pt-[18px] pb-8`}>
        <p className="text-[15px] text-muted-foreground">
          Versión de prueba con {FAMILIAS.length} de {TOTAL_FAMILIAS} familias. Proyecto independiente: no es una página del
          MTC. Preguntas del balotario publicado en gob.pe.
        </p>
      </footer>
    </>
  )
}
