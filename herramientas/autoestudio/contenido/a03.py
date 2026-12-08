"""A3 · Formatos de archivo y almacenamiento (notebook 06)."""
from auto import Guia

NB = [("06", "06_lectura_y_escritura_de_datos.ipynb", "ida y vuelta en CSV con contrato, una carga que se puede repetir")]


def construir():
    g = Guia(3, "Formatos de archivo y almacenamiento", "py601_A03_formatos_de_archivo_y_almacenamiento_v1.pptx")
    g.portada("Formatos de archivo y almacenamiento",
              "Guía para estudiar por tu cuenta: cómo guardar los datos para leerlos rápido y escribirlos sin duplicar",
              "Esta guía explica cómo guarda Spark los datos en disco: formatos, compresión, número de archivos, carpetas por valor y "
              "escrituras que se pueden repetir. Acompaña al notebook 06.")
    g.introduccion(
        "¿Cómo se guardan los datos para leerlos rápido?",
        "los formatos CSV, JSON y Parquet, la compresión, el número de archivos, el particionado en disco y los modos de escritura.",
        "una canalización lee y escribe todo el tiempo: el formato y la forma de escribir deciden cuánto tarda y si una repetición duplica datos.",
        "elegir un formato, explicar por qué un formato columnar lee menos, evitar archivos pequeños y escribir de forma idempotente.",
        ("pila", [("DataFrame", "en memoria, repartido en particiones"), ("Escritor de Spark", "formato, compresión, modo"),
                  ("Directorio en disco", "un archivo por partición con datos")], {"flechas": True, "resaltar": (1,)}),
        "El diagrama es el hilo de la guía: un DataFrame repartido en particiones pasa por el escritor de Spark, donde se eligen "
        "el formato, la compresión y el modo, y termina como un directorio con varios archivos.",
        prerreq="Prerrequisito: guías A1 y A2 (esquema, partición, shuffle).")
    g.necesitas("Tres ideas de las guías anteriores", [
        ("A1 · Esquema", "La descripción de qué columnas hay y de qué tipo es cada una; en el notebook 05 es el contrato de un DataFrame."),
        ("A2 · Partición", "Una porción de los datos en memoria; cada una se procesa en una tarea."),
        ("A2 · Shuffle", "Mover datos por la red para reagruparlos; es la operación más costosa."),
    ], "Esta guía usa tres ideas de las guías A1 y A2: esquema, partición y shuffle. Si alguna no te suena, vuelve a esa guía "
       "antes de seguir.")
    g.temas("Cuatro partes, del formato a la escritura segura", [
        ("Formatos de archivo", "CSV, JSON y Parquet; filas frente a columnas"),
        ("Leer con un contrato", "esquema explícito y filas malformadas"),
        ("Cuántos archivos y dónde", "compresión, archivos pequeños, particionado en disco y poda"),
        ("Escribir sin duplicar", "modos de escritura e idempotencia"),
    ], "La guía tiene cuatro partes y un repaso. La primera elige el formato; la última garantiza que repetir una escritura no "
       "duplique datos.")

    g.parte(1, "Formatos de archivo", "Texto o binario; filas o columnas.",
            "La primera parte compara los tres formatos que usa el curso.")
    g.concepto("Parte 1 · Directorios", "Spark escribe directorios, no archivos sueltos", "Un archivo por cada partición con datos",
               "Al escribir, cada partición del DataFrame se guarda como un archivo dentro de un directorio. Al leer un directorio, se leen todos sus archivos.",
               "Explica por qué el número de particiones en memoria decide cuántos archivos quedan en disco.",
               "Para escribir con el modo por omisión, el directorio de destino no debe existir.",
               ("flujo", [("Partición 0", "en memoria"), ("Escritor", "un archivo por partición"), ("Directorio", "archivo 0, archivo 1…")]),
               "A diferencia de un programa de Python común, Spark lee y escribe directorios. Cada partición con datos produce un "
               "archivo, y leer el directorio lee todos. El esquema del notebook 05 se aplica aquí al leer archivos.")
    g.concepto("Parte 1 · Tres formatos", "CSV, JSON y Parquet", "Qué guarda cada uno",
               "CSV es texto, una fila por línea. JSON es texto, un objeto con pares nombre-valor por línea. Parquet es binario y columnar (guarda los valores por columna), con nombres y tipos exactos.",
               "El formato decide si los tipos sobreviven al viaje: en CSV todo es texto y en Parquet nada se pierde.",
               "Leer CSV o JSON sin esquema obliga a Spark a adivinar los tipos, y el resultado puede ser distinto del original.",
               ("tabla", [["Formato", "Tipos", "Uso"], ["CSV", "Ninguno: todo es texto", "Intercambio"],
                          ["JSON", "Números y texto; fechas como texto", "Datos semiestructurados"],
                          ["Parquet", "Exactos", "Formato por omisión de una canalización"]],
                {"anchos": [1.3, 2.3, 1.85], "tam": 13, "alto_fila": 0.7}),
               "CSV es legible y universal, pero lento y sin tipos. JSON guarda nombres y algunos tipos, y sirve para datos "
               "semiestructurados: datos con nombres de campo pero sin un esquema fijo, donde cada registro puede traer campos distintos "
               "o anidados. Parquet es binario y columnar, conserva los tipos y es el formato recomendado para una canalización.",
               define=["CSV", "JSON", "Parquet", "semiestructurado", "columnar"])
    g.concepto("Parte 1 · Filas frente a columnas", "Un formato columnar lee solo lo que usa", "Guardar por columnas en lugar de por filas",
               "Un formato columnar guarda juntos los valores de cada columna, en lugar de guardar fila por fila como CSV o JSON.",
               "Una consulta que usa pocas columnas lee solo esas columnas, y los valores parecidos, juntos, se comprimen mejor.",
               "Columnar no ayuda si siempre se leen todas las columnas de pocas filas; su ventaja está en el análisis de muchas filas.",
               ("dos", ("Por filas (CSV, JSON)", ["Norte, hogar, 73.25", "Sur, comercio, 126.50", "Leer una columna obliga a leer todo"]),
                       ("Por columnas (Parquet)", ["sector: Norte, Sur", "volumen: 73.25, 126.50", "Se lee solo la columna pedida"])),
               "En un formato por filas, cada línea tiene todos los valores de un registro. En un formato columnar, los valores de una "
               "misma columna van juntos. Si la consulta pide solo el volumen, un formato columnar lee esa columna y salta las demás.",
               define=["columnar"])

    g.parte(2, "Leer con un contrato", "El esquema se aplica al leer archivos.",
            "La segunda parte aplica el contrato de datos al leer archivos, y muestra qué pasa con las filas que no lo cumplen.")
    g.concepto("Parte 2 · Esquema explícito", "Leer con esquema explícito", "No dejar que Spark adivine",
               "Pasar el esquema al leer, en lugar de inferirlo. Ese esquema escrito a mano es un contrato de datos: el acuerdo sobre la forma de la tabla (guía A4).",
               "El resultado es el mismo cada día, sin importar qué traigan los archivos.",
               "Los archivos no conservan la propiedad «no nulo»: al leer, todas las columnas aceptan nulos aunque el contrato diga lo contrario.",
               ("pila", [("Sin opciones", "el encabezado es una fila; columnas sin nombre"), ("Con encabezado", "nombres correctos, todo es texto"),
                         ("Con esquema explícito", "nombres y tipos del contrato")], {"resaltar": (2,)}),
               "El notebook lee el mismo CSV de tres formas. Sin opciones, el encabezado se lee como fila de datos. Con encabezado, "
               "los nombres son correctos pero todos los valores son texto. Con un esquema explícito se obtienen los tipos del contrato de datos. "
               "Aun así, la marca de columna obligatoria se pierde al leer; la revisión de valores ausentes se estudia en la guía A4.",
               define=["contrato de datos"])
    g.concepto("Parte 2 · Filas malformadas", "Una fila que no cabe en el esquema", "Tres modos de lectura",
               "Una fila es malformada cuando un valor no se puede convertir al tipo del esquema, como el texto «abc» en una columna entera.",
               "El modo de lectura decide si el problema se ve: un dato roto puede colarse sin aviso.",
               "El modo por omisión conserva la fila con nulo en el campo que falló: un dato que el contrato prohíbe entra al DataFrame.",
               ("tabla", [["Modo", "Qué hace con la fila"], ["PERMISSIVE (por omisión)", "La conserva con nulo en el campo"],
                          ["DROPMALFORMED", "La descarta"], ["FAILFAST", "Detiene la lectura con un error"]],
                {"anchos": [2.6, 2.85], "tam": 13, "alto_fila": 0.7}),
               "En el notebook se crea un CSV con tres filas, una con «abc» en la columna entera. Con el modo por omisión quedan 3 "
               "filas, una con nulo; con DROPMALFORMED, las acciones que muestran o traen las filas (show y collect) dejan 2, pero la acción que las cuenta (count) da 3, porque Spark puede contar las filas sin revisar su contenido; y con el modo estricto la lectura falla al ejecutar la acción. Ninguno "
               "guarda el valor original con su motivo: la guía A4 muestra cómo conservarlo.",
               define=["malformada"])

    g.parte(3, "Cuántos archivos y dónde", "Compresión, archivos pequeños y carpetas por valor.",
            "La tercera parte trata el tamaño, el número y la ubicación de los archivos.")
    g.concepto("Parte 3 · Compresión", "Compresión: menos espacio a cambio de cálculo", "Se elige un códec al escribir",
               "Reducir el tamaño de los archivos con un algoritmo (códec). El nombre de cada archivo incluye el códec usado.",
               "Archivos más pequeños se leen y se mueven más rápido, y cuestan menos en almacenamiento.",
               "Comprimir más no siempre es mejor: un códec más fuerte tarda más en escribir y en leer.",
               ("tabla", [["Códec", "Características"], ["snappy", "Por omisión en Parquet; rápido, compresión moderada"],
                          ["gzip", "Archivos más pequeños, más lento"], ["zstd", "Buena compresión con buena velocidad"],
                          ["none", "Sin compresión"]], {"anchos": [1.4, 4.05], "tam": 13, "alto_fila": 0.65}),
               "La compresión cambia espacio por tiempo de cálculo. Parquet usa snappy por omisión. En el notebook se escribe con "
               "gzip y el nombre del archivo resultante lo indica.",
               define=["compresión", "códec"])
    g.concepto("Parte 3 · Archivos pequeños", "El problema de los archivos pequeños", "Muchos archivos diminutos son lentos",
               "Con datos pequeños repartidos en muchas particiones resultan muchos archivos diminutos.",
               "Listar y abrir miles de archivos es más lento que leer pocos archivos grandes, aunque los datos sean los mismos.",
               "Reducir particiones con shuffle cuesta; para consolidar la salida conviene la opción que no lo hace.",
               ("dos", ("repartition", ["Exactamente n particiones", "Mueve datos por la red", "Hace un shuffle"]),
                       ("coalesce", ["n particiones o menos", "Sin shuffle", "Para consolidar la salida"])),
               "Cada partición con datos produce un archivo. Dos métodos cambian el número de particiones antes de escribir: "
               "repartition reparte en exactamente n particiones con un shuffle; coalesce reduce a n o menos sin shuffle. En el "
               "notebook, repartition a 4 deja 4 archivos de datos y coalesce a 1 deja uno.",
               define=["archivos pequeños"])
    g.formula("Parte 3 · Fórmula", "Tamaño medio de archivo", "Una medida rápida del problema de los archivos pequeños",
              "tamaño medio = tamaño total ÷ número de archivos",
              [("tamaño medio", "cuánto pesa, en promedio, cada archivo de datos del directorio."),
               ("tamaño total", "la suma de lo que pesan todos los archivos de datos del directorio."),
               ("número de archivos", "cuántos archivos de datos hay; sin contar los archivos de control que Spark agrega.")],
              ["Notebook 06, las mismas 8 lecturas escritas en Parquet:",
               "En 4 archivos: 5 934 bytes en total.",
               "5 934 ÷ 4 = 1 483.5 ≈ 1 484 bytes por archivo.",
               "En 1 archivo: 1 627 ÷ 1 = 1 627 bytes por archivo.",
               "Los 4 archivos ocupan en total más que el único archivo."],
              "Con datos tan pequeños, la diferencia del tamaño medio (≈ 1 484 frente a 1 627 bytes) es poca; la señal es el total: el total de los 4 archivos es 3.6 veces el del archivo único, por la información fija que guarda cada archivo. Con datos reales, un tamaño medio de pocos KB o MB frente a cientos de MB es la señal típica.",
              "El notebook 06 calcula el tamaño medio de las dos salidas de la sección 8. Con solo 8 lecturas, repartirlas en 4 "
              "archivos no baja en proporción el tamaño medio (1 483.5 ≈ 1 484 frente a 1 627 bytes), porque cada archivo guarda información fija propia "
              "(el esquema y la información de sus bloques). Además, el total de los 4 archivos, 5 934 bytes, supera al del archivo "
              "único, 1 627 bytes. Ese gasto fijo por archivo es parte del problema de los archivos pequeños.")
    g.concepto("Parte 3 · Particionar en disco", "Particionar la salida en disco", "Una carpeta por cada valor de una columna",
               "Escribir un subdirectorio por cada valor de una columna, con nombre columna=valor. La columna ya no va dentro de los archivos: su valor está en el nombre de la carpeta.",
               "Al leer con un filtro sobre esa columna, Spark lee solo las carpetas necesarias. Eso se llama poda de particiones.",
               "Conviene particionar por columnas con pocos valores distintos (sector, mes); un identificador crearía miles de carpetas diminutas.",
               ("pila", [("lecturas_sector/", "directorio padre"), ("sector=Norte/", "se lee con el filtro Norte"),
                         ("sector=Sur/", "se salta"), ("sector=Centro/", "se salta")], {"resaltar": (1,)}),
               "Estas particiones son carpetas en disco, distintas de las particiones en memoria de la guía A2. Al leer el directorio "
               "padre, Spark reconstruye la columna a partir de los nombres de carpeta y la pone al final. Si se filtra por sector "
               "Norte, solo se lee esa carpeta: es la poda de particiones.",
               define=["particionar en disco", "poda de particiones"])

    g.parte(4, "Escribir sin duplicar", "Modos de escritura e idempotencia.",
            "La última parte responde qué pasa cuando se escribe en un destino que ya existe y cómo repetir una carga sin duplicar.")
    g.concepto("Parte 4 · Modos de escritura", "Qué pasa si el destino ya existe", "Cuatro modos de escritura",
               "El modo de escritura decide qué hace Spark si el directorio de destino ya existe.",
               "Elegir mal el modo puede borrar datos o duplicarlos sin ningún aviso.",
               "El modo ignore no escribe nada y no avisa: un dato nuevo puede perderse en silencio.",
               ("tabla", [["Modo", "Si el destino existe"], ["errorifexists (por omisión)", "Produce un error"],
                          ["overwrite", "Reemplaza todo el contenido"], ["append", "Agrega las filas nuevas"],
                          ["ignore", "No escribe y no avisa"]], {"anchos": [2.6, 2.85], "tam": 13, "alto_fila": 0.65}),
               "Con el modo por omisión, escribir en un directorio existente falla con un error de ruta existente. Los otros tres "
               "modos reemplazan, agregan o ignoran. En el notebook se parte de 8 filas y se prueba cada modo.")
    g.concepto("Parte 4 · Idempotencia", "Una escritura idempotente se puede repetir", "Una vez o varias, el mismo resultado",
               "Una escritura es idempotente si ejecutarla una vez o varias deja el mismo resultado.",
               "Si un proceso falla y se vuelve a ejecutar, no debe duplicar datos: es una propiedad esencial de una canalización.",
               "overwrite reemplaza todo el directorio, incluidas las carpetas que no se están cargando.",
               ("barras", [("append ×1", 8), ("append ×2", 16), ("append ×3", 24), ("overwrite ×3", 8)], {"unidad": " filas"}),
               "append no es idempotente: cada ejecución agrega las mismas filas otra vez, 8, 16, 24. overwrite sí lo es: cada "
               "ejecución deja las mismas 8 filas. Pero overwrite reemplaza todo el directorio; la siguiente diapositiva muestra cómo "
               "recargar una sola carpeta.",
               define=["idempotente"])
    g.concepto("Parte 4 · Sobrescritura dinámica", "Recargar una sola carpeta", "Sobrescritura dinámica de particiones",
               "Con el modo dinámico de sobrescritura de particiones, overwrite reemplaza solo las carpetas presentes en los datos nuevos.",
               "Permite recargar un sector, o un lote, sin tocar los demás: la carga sigue siendo idempotente.",
               "Con el modo estático, que es el de omisión, recargar un sector borra todos los demás.",
               ("flujo", [("Antes", "Norte 3 · Sur 3 · Centro 2"), ("Recargar Norte", "1 lectura nueva"), ("Después", "Norte 1 · Sur 3 · Centro 2")],
                {"resaltar": (1,)}),
               "En el notebook había 8 filas: 3 de Norte, 3 de Sur y 2 de Centro. Con el modo dinámico se recarga Norte con una sola "
               "lectura y quedan 6 filas: 1 de Norte y las 5 de los otros sectores. La opción se fija en la SparkSession o en cada "
               "escritura. La guía A7 usa esta idea para recargar un lote.",
               ejemplo="8 filas antes; se recarga Norte con 1 lectura; quedan 6.")
    g.errores("Cuatro errores comunes", [
        ("CSV como destino", "guardar los datos de una canalización en CSV.", "usar Parquet; CSV y JSON, solo para intercambiar con otros sistemas."),
        ("Inferir tipos", "leer sin esquema y confiar en los tipos adivinados.", "leer siempre con un esquema explícito."),
        ("Carpetas por id", "particionar en disco por una columna con muchos valores.", "particionar por columnas con pocos valores: sector, mes."),
        ("append al reintentar", "repetir una carga con append después de un fallo.", "usar overwrite, y el modo dinámico para recargar una carpeta."),
    ], "Cuatro errores frecuentes al leer y escribir. El último es el más peligroso: duplica datos sin ningún aviso.")
    g.repaso("Lo que conviene llevarse", [
        "Spark escribe directorios: un archivo por partición con datos.",
        "Parquet es columnar y conserva los tipos; CSV y JSON son para intercambiar datos.",
        "Lee con esquema explícito; el modo de lectura decide qué pasa con las filas malformadas.",
        "Evita archivos pequeños; particiona en disco por columnas con pocos valores para aprovechar la poda.",
        "append no es idempotente; overwrite sí, y el modo dinámico recarga solo las carpetas nuevas.",
    ], "Cinco ideas para llevarse de esta guía.")
    g.resumen("Cada decisión y su efecto", [
        ["Decisión", "Opciones", "Efecto"],
        ["Formato", "CSV, JSON, Parquet", "Tipos conservados y velocidad de lectura"],
        ["Esquema al leer", "Inferido o explícito", "Tipos predecibles o adivinados"],
        ["Modo de lectura", "PERMISSIVE, DROPMALFORMED, FAILFAST", "Nulo, descarte o error"],
        ["Compresión", "snappy, gzip, zstd, none", "Espacio frente a tiempo"],
        ["Número de archivos", "repartition, coalesce", "Evitar archivos pequeños"],
        ["Particionar en disco", "Una carpeta por valor", "Poda de particiones al filtrar"],
        ["Modo de escritura", "errorifexists, overwrite, append, ignore", "Error, reemplazo, suma o nada"],
        ["Sobrescritura", "Estática o dinámica", "Todo el directorio o solo las carpetas nuevas"],
    ], "Tabla para llevarse: cada decisión de lectura y escritura, sus opciones y su efecto.", anchos=[3.0, 4.6, 4.23])
    g.explicalo([
        "¿Por qué un formato columnar lee menos datos que un CSV?",
        "¿Qué diferencia hay entre una partición en memoria y una carpeta en disco?",
        "¿Por qué append no es idempotente?",
        "¿Cuándo conviene el modo dinámico de sobrescritura?",
    ], [
        "eliges Parquet para una canalización y sabes decir por qué;",
        "calculas el tamaño medio de archivo y reconoces el problema de los archivos pequeños;",
        "eliges una columna adecuada para particionar en disco;",
        "escribes una carga que da lo mismo una vez o tres.",
    ], "Comprueba lo que entendiste antes de pasar al notebook 06.")
    g.practica([
        "CSV, JSON y Parquet; filas frente a columnas.",
        "Esquema explícito y modos de lectura.",
        "Compresión, archivos pequeños, particionado en disco y poda.",
        "Modos de escritura, idempotencia y sobrescritura dinámica.",
    ], NB, "Siguiente guía: A4 · Esquemas, contratos y calidad de datos.",
        "Resumen: el formato, el número de archivos y el modo de escritura deciden cuánto cuesta leer y si una repetición "
        "duplica datos. Practica con los ejercicios del notebook 06 y su reto: recargar un solo sector.")
    return g
