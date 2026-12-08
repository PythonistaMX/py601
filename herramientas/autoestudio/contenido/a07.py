"""A7 · Una canalización por capas de punta a punta (notebook 17)."""
from auto import Guia

NB = [("17", "17_miniproyecto_parquet_bronce_a_plata.ipynb", "miniproyecto: de bronce a plata, con cuarentena y criterios")]


def construir():
    g = Guia(7, "Una canalización por capas de punta a punta", "py601_A07_una_canalizacion_por_capas_de_punta_a_punta_v1.pptx")
    g.portada("Una canalización por capas de punta a punta",
              "Guía para estudiar por tu cuenta: de los archivos crudos a una capa limpia que se puede comprobar y repetir",
              "Esta guía acompaña al miniproyecto del notebook 17: una canalización con capas bronce, plata y cuarentena. Reúne las "
              "ideas de las guías A1 a A6 en un solo recorrido.")
    g.introduccion(
        "¿Cuándo está terminada una canalización?",
        "el contrato de cada capa, las reglas y la deduplicación, los criterios de aceptación, la idempotencia y el reproceso.",
        "una canalización no está terminada cuando corre, sino cuando cumple condiciones que se pueden comprobar, una y otra vez.",
        "describir el contrato de bronce, plata y cuarentena; escribir criterios de aceptación; comprobar la conciliación y la idempotencia.",
        ("pila", [("Lotes CSV", "lote_1 y lote_2"), ("Bronce", "texto original + lote"), ("Plata", "tipos, sin duplicados"),
                  ("Cuarentena", "rechazos + motivo")], {"resaltar": (2,), "flechas": True}),
        "El diagrama resume el miniproyecto: dos lotes de archivos CSV llegan a bronce tal cual, se limpian y validan, y se "
        "reparten entre plata y cuarentena. Cada capa se guarda en Parquet.",
        prerreq="Prerrequisito: guías A1 a A6; el proyecto usa lo visto en los notebooks 01 a 14.")
    g.necesitas("Cuatro piezas de las guías anteriores", [
        ("A1 · Medallón", "Bronce guarda lo crudo; plata, lo limpio; oro, lo resumido. Bronce permite reprocesar."),
        ("A3 · Idempotencia", "overwrite deja el mismo resultado; el modo dinámico recarga solo las carpetas nuevas."),
        ("A4 · Calidad", "Reglas con nombre, cuarentena con motivo y conciliación de las cuentas."),
        ("A5 · Ventanas y uniones", "Numerar dentro de un grupo para elegir una fila; unir con el catálogo."),
    ], "El miniproyecto combina cuatro piezas. Si alguna no te suena, vuelve a su guía antes de empezar: el proyecto no "
       "introduce herramientas nuevas, solo las ordena.")
    g.temas("Cuatro partes, del enunciado a la verificación", [
        ("El proyecto", "lotes, capas y la red de agua ficticia"),
        ("El contrato de las capas", "bronce, plata, cuarentena, reglas y duplicados"),
        ("Criterios de aceptación", "condiciones que se comprueban con un assert"),
        ("Repetir sin miedo", "idempotencia, reproceso y el puente a py611"),
    ], "La guía tiene cuatro partes y un repaso.")

    g.parte(1, "El proyecto", "Qué llega, qué se construye y cuándo está terminado.",
            "La primera parte presenta el enunciado del miniproyecto.")
    g.concepto("Parte 1 · Lotes", "Los datos llegan por lotes", "Un envío de archivos en un momento dado",
               "Un lote es un envío de archivos en un momento dado. La red de agua ficticia del notebook envía los registros de sus medidores en dos lotes CSV; el catálogo de medidores llega en otro archivo.",
               "Trabajar por lote permite recargar un envío sin tocar los demás, y saber de qué envío vino cada fila.",
               "Los lotes traen los problemas habituales: valores ausentes o inválidos, texto sin normalizar, filas repetidas y registros reenviados corregidos.",
               ("dos", ("lote_1", ["102 filas", "El primer envío"]), ("lote_2", ["61 filas", "Más reciente; corrige registros"])),
               "El notebook 17 genera los datos con las funciones del módulo datos_red_agua, con reglas fijas, así que los conteos son exactos: 102 filas en el primer lote y 61 en el "
               "segundo. Algunos registros del segundo lote son reenvíos corregidos de registros del primero.",
               define=["lote"])
    g.concepto("Parte 1 · Capas", "Tres capas en Parquet", "Bronce, plata y cuarentena",
               "Bronce guarda los datos tal como llegaron, como texto y con su lote. Plata guarda los datos limpios, con tipos, sin duplicados y particionados por fecha. Cuarentena guarda los rechazos con su motivo.",
               "Cada capa tiene una sola responsabilidad: guardar, limpiar o explicar un rechazo.",
               "La capa oro, con datos resumidos para consumo, solo aparece en el reto del notebook.",
               ("pila", [("Plata", "limpia, con tipos, por fecha"), ("Cuarentena", "rechazos con motivo"),
                         ("Bronce", "texto original + lote, por lote")], {"resaltar": (2,)}),
               "Es la arquitectura de medallón de la guía A1 con una capa adicional, la cuarentena de la guía A4. Bronce no corrige nada: "
               "sirve para poder reconstruir lo demás. La capa oro queda como reto: un resumen por fecha y tipo de medidor, por ejemplo.")

    g.parte(2, "El contrato de las capas", "La forma de cada capa y las reglas para pasar de una a otra.",
            "La segunda parte describe el contrato de cada capa.")
    g.concepto("Parte 2 · Contrato de capas", "El contrato de cada capa", "Qué columnas y tipos tiene cada una",
               "El contrato de capas es el contrato de datos de la guía A4 aplicado a cada capa: qué columnas, de qué tipo y cómo se particiona.",
               "Quien lee una capa sabe qué esperar sin abrir el código que la produjo.",
               "La cuarentena conserva los valores originales en texto: si se convierten, se pierde justo lo que se quiere revisar.",
               ("tabla", [["Capa", "Columnas", "Particionada por"], ["Bronce", "6 columnas como texto + lote", "lote"],
                          ["Plata", "Tipos del contrato + volumen calculado", "fecha"],
                          ["Cuarentena", "Originales en texto + lote + motivo", "—"]],
                {"anchos": [1.4, 2.65, 1.4], "tam": 13, "alto_fila": 0.75}),
               "Bronce tiene las seis columnas del archivo como texto y la columna lote. Plata convierte el número de registro, los "
               "pulsos y la fecha; toma del catálogo el tipo de medidor y el factor (litros por pulso); y calcula el volumen como "
               "pulsos por factor, en litros y con dos decimales.",
               define=["contrato de capas"])
    g.concepto("Parte 2 · Reglas", "Seis reglas de calidad", "Una fila es válida si cumple las seis",
               "Las reglas se evalúan después de limpiar (quitar espacios, normalizar mayúsculas y convertir tipos con una conversión tolerante).",
               "Cada regla tiene nombre: la cuarentena dice exactamente cuál falló y se pueden contar por motivo.",
               "Comprobar que el medidor existe exige unir con el catálogo con una unión izquierda: una unión interna haría desaparecer la fila en lugar de mandarla a cuarentena.",
               ("rejilla", [("id válido", "se convierte a entero"), ("pulsos positivos", "entero mayor que 0"),
                            ("fecha válida", "se convierte a fecha"), ("estado permitido", "validado, estimado, anulado"),
                            ("medidor en catálogo", "unión izquierda"), ("sector presente", "no vacío")], {"cols": 2, "resaltar": (4,)}),
               "Las seis reglas combinan las guías A4 y A5. La quinta es la más interesante: con una unión izquierda, un registro con un "
               "medidor que no existe conserva su fila con NULL en las columnas del catálogo y la regla la manda a cuarentena. Con una "
               "unión interna, la fila desaparecería y la conciliación no cuadraría.")
    g.concepto("Parte 2 · Duplicados", "Una sola fila por registro: la más reciente", "Deduplicar con una ventana",
               "Entre las filas válidas, si un registro llega más de una vez se conserva la del lote más reciente. Las demás se cuentan como duplicados descartados.",
               "Así plata refleja la versión vigente de cada registro: un reenvío corregido reemplaza al original.",
               "Los duplicados descartados no van a cuarentena; no son errores: son versiones anteriores o copias idénticas.",
               ("flujo", [("Registro 95", "en lote_1 y lote_2"), ("Numerar", "por registro, lote descendente"), ("Posición 1", "lote_2 se queda")],
                {"resaltar": (2,)}),
               "Es la numeración de la guía A5: una ventana por número de registro, ordenada por lote de más reciente a más antiguo, y "
               "se conserva la posición 1. El registro 95 llega en los dos lotes; en plata queda con el estado validado del segundo lote.")

    g.parte(3, "Criterios de aceptación", "Condiciones que se pueden comprobar.",
            "La tercera parte define cuándo está terminado el proyecto.")
    g.concepto("Parte 3 · Criterios", "Un criterio de aceptación se comprueba", "Terminado quiere decir verificado",
               "Una condición que el proyecto terminado debe cumplir y que se puede comprobar con un assert: un conteo, un esquema, una partición, un total.",
               "Convierte «parece que funciona» en una lista que cualquiera puede repetir; si un cambio rompe algo, un criterio falla.",
               "Un criterio sin un valor esperado concreto no se puede comprobar: «plata está limpia» no es un criterio, «138 filas» sí.",
               ("tabla", [["Criterio", "Valor esperado"], ["Filas en bronce", "163 (102 + 61)"], ["Plata, cuarentena, duplicados", "138, 14 y 11"],
                          ["Esquema de plata", "Los tipos del contrato"], ["Particiones de plata", "Ocho fechas"],
                          ["Volumen total de plata", "6 720.00 litros, calculado aparte"]],
                {"anchos": [2.9, 2.55], "tam": 13, "alto_fila": 0.62}),
               "El notebook 17 define once criterios, numerados con la letra A seguida de un número (no confundir con las guías). Entre "
               "ellos: filas por capa, conciliación, filas de cuarentena por motivo, esquema, ausencia de duplicados, particiones, la "
               "versión vigente del registro 95, la normalización y el volumen total, calculado de forma independiente, sin sumar la "
               "propia plata.",
               define=["criterio de aceptación"])
    g.formula("Parte 3 · Conciliación", "La conciliación de punta a punta", "Cómo cuadrar las filas de bronce con las de plata y cuarentena",
              "bronce = plata + cuarentena + duplicados descartados",
              [("bronce", "todas las filas que llegaron, de los dos lotes."),
               ("plata", "las filas válidas, una por registro."),
               ("cuarentena", "las filas que violan al menos una regla, con su motivo."),
               ("duplicados descartados", "filas válidas cuyo id_registro ya está en plata; se conserva la del lote más reciente. En el notebook: 1 fila idéntica dentro del lote_1 y 10 registros reenviados en el lote_2 = 11.")],
              ["Notebook 17:",
               "bronce = 102 + 61 = 163",
               "plata = 138, cuarentena = 14,",
               "duplicados descartados = 11",
               "138 + 14 + 11 = 163: la cuenta cuadra."],
              "Si la suma no da 163, alguna etapa pierde o inventa filas: el criterio falla antes de publicar.",
              "A diferencia de A4, aquí se valida primero y después se quitan los duplicados por id_registro. 163 filas llegan a bronce; 138 quedan en plata, 14 van "
              "a cuarentena y 11 son duplicados descartados (1 idéntico y 10 reenvíos). Los 14 rechazos se reparten así: 4 por violar la regla de pulsos positivos y 2 por "
              "cada una de las otras cinco reglas.")

    g.parte(4, "Repetir sin miedo", "Idempotencia y reproceso.",
            "La última parte comprueba que la canalización se puede ejecutar otra vez sin dañar nada.")
    g.concepto("Parte 4 · Idempotencia", "Reejecutar o recargar un lote: mismo resultado", "El último criterio del notebook",
               "Reejecutar toda la canalización, o recargar solo el primer lote, deja los mismos conteos, las mismas particiones y las mismas filas.",
               "Es lo que permite repetir un proceso que falló a la mitad sin revisar a mano qué se duplicó.",
               "Con append, el lote recargado quedaría duplicado; con el modo estático en bronce, recargar el primer lote borraría el segundo.",
               ("tabla", [["Capa", "Escritura", "Por qué"], ["Bronce", "overwrite, modo dinámico", "Recargar un lote reemplaza solo su carpeta"],
                          ["Plata", "overwrite, modo estático", "Se reconstruye completa desde bronce"],
                          ["Cuarentena", "overwrite", "Se reconstruye completa desde bronce"]],
                {"anchos": [1.3, 2.0, 2.15], "tam": 13, "alto_fila": 0.75}),
               "La idempotencia de la guía A3 en un proyecto real. Bronce usa el modo dinámico para que recargar un lote reemplace solo "
               "su carpeta. Plata y cuarentena se reconstruyen completas a partir de bronce, así que usan el modo estático: una fecha que "
               "ya no tenga filas no debe quedar viva. Cada función fija su modo, para no depender del estado de la SparkSession.",
               define=["idempotencia"])
    g.concepto("Parte 4 · Reproceso", "Reprocesar desde bronce", "Cuando cambia una regla",
               "Reprocesar es volver a construir las capas a partir de bronce, por ejemplo cuando cambia una regla de calidad.",
               "Como bronce conserva el texto original y el lote, una regla corregida no exige pedir los archivos otra vez a la fuente.",
               "Si bronce se hubiera limpiado al guardarse, el error de la regla ya estaría en los datos y no habría vuelta atrás.",
               ("pila", [("Cambia una regla", "por ejemplo, un estado nuevo permitido"), ("Leer bronce", "texto original"),
                         ("Reconstruir plata y cuarentena", "con la regla nueva"), ("Comprobar los criterios", "con sus valores nuevos")],
                {"flechas": True, "resaltar": (1,)}),
               "Reprocesar es la razón de ser de la capa bronce. Como las funciones del proyecto se pueden repetir y las escrituras son "
               "idempotentes, reprocesar es tan simple como volver a ejecutar la canalización. Los criterios de aceptación se actualizan "
               "con los valores esperados de la regla nueva.",
               define=["reproceso"])
    g.diagrama("Parte 4 · Para otros proyectos", "Lo que te llevas a otros proyectos", "El mismo esquema sirve para cualquier canalización por lotes",
               ("rejilla", [("Contrato por capa", "antes de escribir código"), ("Reglas con nombre", "y cuarentena con motivo"),
                            ("Criterios con valores", "comprobados con assert"), ("Escrituras idempotentes", "y bronce para reprocesar")],
                {"resaltar": (2,)}),
               "Puente a py611: aquí cada capa es un conjunto de archivos, sin transacciones, sin historial ni actualización de filas.",
               "Estas cuatro costumbres sirven para cualquier canalización por lotes. El curso siguiente, py611, parte de este punto y "
               "añade formatos de tabla transaccionales: escrituras que se completan enteras o no se aplican, historial de versiones y "
               "actualización de filas en su lugar.")
    g.errores("Cuatro errores comunes", [
        ("Limpiar en bronce", "corregir datos al guardarlos en bronce.", "guardar el texto original y limpiar en plata."),
        ("Unión interna", "unir con el catálogo con una unión interna.", "usar una unión izquierda y una regla de catálogo."),
        ("Duplicados a cuarentena", "mandar versiones anteriores a cuarentena.", "contarlas como duplicados descartados."),
        ("Modo estático en bronce", "recargar un lote con el modo estático.", "usar el modo dinámico en bronce."),
    ], "Cuatro errores frecuentes en el miniproyecto. Cada uno rompe un criterio de aceptación distinto.")
    g.repaso("Lo que conviene llevarse", [
        "Una canalización por capas guarda lo crudo en bronce, lo limpio en plata y los rechazos en cuarentena, cada capa con su contrato.",
        "Las reglas se evalúan después de limpiar; el medidor se comprueba con una unión izquierda para no perder filas.",
        "La versión vigente de cada registro se elige con una ventana; las versiones anteriores son duplicados, no errores.",
        "Un proyecto está terminado cuando cumple sus criterios de aceptación; la conciliación 163 = 138 + 14 + 11 es uno de ellos.",
        "Escrituras idempotentes y una capa bronce intacta permiten reejecutar, recargar un lote y reprocesar.",
    ], "Cinco ideas para llevarse del curso.")
    g.resumen("Cada pieza del proyecto y su guía", [
        ["Pieza", "Qué hace en el proyecto", "Guía"],
        ["Medallón", "Ordena bronce, plata (y oro en el reto)", "A1"],
        ["Particiones y shuffle", "Ordenar y unir mueven datos", "A2"],
        ["Parquet, partición en disco, modos", "Bronce por lote, plata por fecha, overwrite", "A3"],
        ["Contrato, reglas, cuarentena", "Tipos de plata, seis reglas, motivo", "A4"],
        ["Conciliación", "163 = 138 + 14 + 11", "A4"],
        ["Ventana y unión izquierda", "Versión vigente y regla de catálogo", "A5"],
        ["SQL y conjuntos", "Consultas opcionales para verificar", "A6"],
        ["Criterios de aceptación", "Terminado quiere decir comprobado", "A7"],
        ["Idempotencia y reproceso", "Reejecutar y recargar sin daño", "A3 y A7"],
    ], "Tabla para llevarse: cada pieza del miniproyecto y la guía donde se estudió.", anchos=[3.6, 6.4, 1.83])
    g.explicalo([
        "¿Por qué bronce guarda todo como texto?",
        "¿Por qué los duplicados descartados no van a cuarentena?",
        "¿Qué pasaría al recargar el primer lote con el modo estático en bronce?",
        "¿Qué hace que un criterio de aceptación sea comprobable?",
    ], [
        "describes el contrato de las tres capas;",
        "explicas por qué la regla de catálogo usa una unión izquierda;",
        "compruebas la conciliación con los números del proyecto;",
        "reejecutas la canalización y obtienes los mismos conteos.",
    ], "Comprueba lo que entendiste antes de construir el miniproyecto del notebook 17.")
    g.practica([
        "Lotes, capas y su contrato.",
        "Reglas, cuarentena y versión vigente por registro.",
        "Criterios de aceptación y conciliación.",
        "Idempotencia, reproceso y reto de la capa oro.",
    ], NB, "Siguiente paso: el curso py611 parte de esta canalización.",
        "Resumen: una canalización está terminada cuando cumple criterios comprobables y se puede repetir sin daño. Construye el "
        "miniproyecto del notebook 17 etapa por etapa y comprueba los once criterios.")
    return g
