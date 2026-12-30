// Una familia es solo contenido. Las pantallas y los ejercicios son comunes a todas.
// Para agregar una familia: crea su archivo con estos tipos y súmala en familias/index.ts.

export type Valor = number | string

// ---------- Ficha ----------

export type FilaTabla = {
  /** Se usa en `resaltar` para marcar la fila. */
  id: string
  titulo: string
  detalle?: string
  /** Disco a la izquierda del título. */
  valor?: Valor
}

export type FichaTabla = {
  tipo: 'tabla'
  filas: FilaTabla[]
}

export type CeldaCuadricula = {
  /** Se usa en `resaltar` para marcar la celda. */
  id: string
  /** Número de la imagen en datos/imagenes. */
  img: number
  alt: string
  texto: string
}

export type FichaCuadricula = {
  tipo: 'cuadricula'
  /** Lo que distingue a cada columna. */
  columnas: { titulo: string; corto: string }[]
  /** Lo que distingue a cada fila. */
  filas: string[]
  /** Fila por fila, de izquierda a derecha. */
  celdas: CeldaCuadricula[]
}

export type Senal = {
  /** Se usa en `resaltar` para marcar la señal. */
  id: string
  /** Número de la imagen en datos/imagenes. Algunas señales no tienen. */
  img?: number
  /** Nombre de un dibujo en datos/ilustraciones/<nombre>.svg. */
  ilus?: string
  dibujo: string
  significa: string
  ojo?: string
}

export type FichaSenales = {
  tipo: 'senales'
  grupos: {
    /** Se usa en `resaltar` para marcar el grupo entero. */
    id: string
    titulo: string
    idea: string
    /** Algunos grupos son solo título e idea. */
    senales?: Senal[]
  }[]
}

export type Ficha = FichaTabla | FichaCuadricula | FichaSenales

// ---------- Ejercicios ----------

/** Llevar cada elemento a su valor. */
export type EjercicioValores = {
  tipo: 'valores'
  pregunta: string
  fin: string
  /** Para lectores de pantalla: "30 kilómetros por hora". */
  unidad: string
  valores: number[]
  elementos: {
    texto: string
    valor: number
    /** Pista al fallar. Sin ella se dice si es más alto o más bajo. */
    pista?: string
  }[]
}

/** Ubicar cada celda de la ficha (tipo cuadrícula) en su casilla. */
export type EjercicioCuadricula = {
  tipo: 'cuadricula'
  pregunta: string
  fin: string
  /** Una por fila de la ficha: se muestra si eligió otra fila. */
  pistasFila: string[]
  /** Una por columna: se muestra si acertó la fila pero no la columna. */
  pistasColumna: string[]
}

/** Elegir la respuesta entre opciones; se muestra una imagen, un dibujo o un texto. */
export type EjercicioElegir = {
  tipo: 'elegir'
  pregunta: string
  fin: string
  elementos: {
    img?: number
    /** Nombre de un dibujo en datos/ilustraciones/<nombre>.svg. */
    ilus?: string
    texto?: string
    /** Si está, se muestra en lugar de la pregunta del ejercicio. */
    pregunta?: string
    correcta: string
    /** Se muestran mezcladas, pero "Todas…" y "Ninguna…" van al final. */
    opciones: string[]
    /** Se muestra al elegir una opción equivocada. */
    pista: string
  }[]
}

export type Ejercicio = EjercicioValores | EjercicioCuadricula | EjercicioElegir

// ---------- Familia ----------

export type Portada = { disco: Valor; tam: number } | { img: number; alto: number } | { ilus: string; alto: number }

export type Familia = {
  /** Va en la dirección: #/velocidad/ficha */
  id: string
  /** Igual que el campo "familia" de datos/preguntas.json */
  nombre: string
  portada: Portada[]
  intro: string
  /** Truco para recordar, tras "Para recordarlo:" */
  recordar: string
  ficha: Ficha
  ejercicio: Ejercicio
  /** Por qué es esa la respuesta, por número de pregunta. */
  explicaciones: Record<number, string>
  /** Filas o celdas de la ficha que se resaltan en cada pregunta. */
  resaltar: Record<number, string[]>
}
