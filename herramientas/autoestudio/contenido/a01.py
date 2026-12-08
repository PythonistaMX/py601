"""A1 · Arquitectura de datos (notebook 02)."""
from auto import Guia

NB = [("02", "02_arquitectura_de_spark.ipynb", "lote o flujo, ETL o ELT, capas del medallón")]


def construir():
    g = Guia(1, "Arquitectura de datos", "py601_A01_arquitectura_de_datos_v1.pptx")
    g.portada("Arquitectura de datos",
              "Guía para estudiar por tu cuenta: dónde se guardan los datos, cómo viajan y qué tan rápido deben llegar",
              "Esta es una guía para estudiar por tu cuenta los conceptos básicos de una arquitectura de datos. "
              "Acompaña al notebook 02 del curso. Puedes leerla antes o después del notebook; las notas de cada "
              "diapositiva amplían lo que aparece en pantalla.")
    g.introduccion(
        "¿Dónde viven los datos y cómo llegan a un reporte?",
        "las piezas con las que una organización guarda, mueve y prepara sus datos para analizarlos.",
        "antes de escribir una línea de código de ingeniería de datos hay que saber a qué capa va el resultado, "
        "qué tan limpio debe estar y para cuándo se necesita.",
        "distinguir un almacén, un lago y un lakehouse; elegir entre ETL y ELT, entre lote y flujo continuo; y "
        "asignar una tarea a su capa del medallón.",
        ("pila", [("Fuentes", "ventas, sensores"), ("Un proceso que mueve y transforma", "la parte 3 lo define"),
                  ("Destino", "tablas para analizar"), ("Reporte", "listo a tiempo")], {"resaltar": (1,), "flechas": True}),
        "Una arquitectura de datos responde tres preguntas: dónde se guardan los datos, cómo viajan desde sus fuentes "
        "y qué tan rápido deben llegar a quien los usa. Esta guía recorre las respuestas más comunes. El diagrama de la "
        "derecha es el hilo de toda la guía: fuentes, un proceso que mueve y transforma los datos, un destino y un "
        "reporte que debe estar listo a tiempo.",
        prerreq="Prerrequisito: Python y las herramientas del curso py301 (NumPy, pandas y Polars).")
    g.necesitas("Tres ideas que ya traes del curso py301", [
        ("Tablas en memoria", "Un DataFrame de pandas o Polars: filas, columnas con nombre y un tipo por columna."),
        ("Archivos de datos", "Leer y guardar archivos CSV, y saber que un archivo es solo texto hasta que alguien lo interpreta."),
        ("Una computadora tiene límites", "La memoria de un equipo se acaba: un DataFrame que no cabe en ella no se puede procesar de una vez."),
    ], "Esta guía se apoya en tres ideas que ya conoces. La primera: una tabla en memoria con columnas y tipos, como "
       "un DataFrame de pandas o Polars. La segunda: un archivo CSV es texto, y los tipos aparecen solo cuando un programa "
       "lo interpreta. La tercera: la memoria de una computadora es finita. Esa última idea abre la guía.")
    g.temas("Cinco partes, del volumen al tiempo", [
        ("Datos que no caben en un equipo", "Big Data, las cuatro V y el clúster"),
        ("Dónde se guardan", "almacén, esquema en escritura y en lectura, lago, lakehouse"),
        ("Cómo viajan", "canalización, ETL y ELT"),
        ("Cómo se ordenan", "arquitectura de medallón: bronce, plata y oro"),
        ("Qué tan rápido", "lote, flujo continuo y SLA; dónde encaja Spark"),
    ], "La guía tiene cinco partes y un repaso. Cada parte responde una pregunta y explica para qué sirve cada concepto. "
       "Puedes seguirlas en orden o volver a una en particular cuando la necesites.")

    g.parte(1, "Datos que no caben en un equipo", "Qué es Big Data y cuál es la respuesta habitual: repartir el trabajo.",
            "Empezamos por el problema que motiva todo el curso: datos que una sola computadora no puede procesar en un "
            "tiempo razonable.")
    g.concepto("Parte 1 · Big Data", "Big Data y las cuatro V", "Datos que no se procesan en un solo equipo en un tiempo razonable",
               "El conjunto de técnicas y herramientas para procesar datos que, por su cantidad, su velocidad o su falta de "
               "estructura, no caben en una sola computadora.",
               "Las cuatro V ayudan a describir un problema de datos antes de elegir herramientas: no todo problema grande lo es por volumen.",
               "Big Data no es una cantidad fija de gigabytes: depende del equipo y del tiempo disponible.",
               ("rejilla", [("Volumen", "cuántos datos hay"), ("Velocidad", "qué tan rápido llegan"),
                            ("Variedad", "tablas, texto, eventos, imágenes"), ("Veracidad", "cuánto confiar en ellos")]),
               "Big Data es el conjunto de técnicas y herramientas para procesar datos que, por su cantidad, su velocidad de "
               "llegada o su falta de estructura, no pueden procesarse en una sola computadora en un tiempo razonable. "
               "Se describe con cuatro características: volumen, velocidad, variedad y veracidad. Un problema puede ser "
               "grande por una sola de ellas: por ejemplo, pocos datos que llegan cada segundo.",
               define=["Big Data"])
    g.concepto("Parte 1 · Clúster", "Un clúster: varias computadoras que cooperan", "La respuesta habitual a Big Data",
               "Un grupo de computadoras conectadas en red que se reparten el trabajo y los datos como si fueran un solo sistema.",
               "Si los datos no caben en un equipo, se dividen en partes y cada computadora procesa la suya al mismo tiempo.",
               "Repartir tiene un costo: mover datos por la red entre computadoras es lento. Ese costo reaparece en las guías A2 y A5.",
               ("pila", [("Un trabajo grande", "demasiado para un equipo"), ("Se divide en partes", "una por computadora"),
                         ("Cada computadora procesa su parte", "al mismo tiempo"), ("Se juntan los resultados", "una sola respuesta")],
                {"flechas": True, "resaltar": (2,)}),
               "La respuesta habitual a Big Data es repartir el trabajo entre varias computadoras que cooperan. A ese grupo se le "
               "llama clúster. Cada computadora procesa una parte de los datos al mismo tiempo que las demás. El costo de repartir "
               "es la comunicación: cuando una computadora necesita datos que tiene otra, hay que enviarlos por la red.",
               define=["clúster"])

    g.parte(2, "Dónde se guardan los datos", "Almacén de datos, esquema, lago de datos y lakehouse.",
            "La segunda parte responde dónde se guardan los datos y cuándo se revisa que tengan la forma correcta.")
    g.concepto("Parte 2 · Almacén de datos", "El almacén de datos (data warehouse)", "Datos limpios y organizados en tablas, listos para reportes",
               "Un sistema que guarda datos ya limpios y organizados en tablas, diseñado para consultas de análisis y reportes.",
               "Sus fortalezas son la calidad y la velocidad de consulta: quien consulta confía en los datos.",
               "Es caro guardar mucho en él, y le cuesta guardar datos sin estructura, como texto libre o registros de eventos.",
               ("flujo", [("Sistemas de operación", "ventas, inventarios"), ("Transformar", "antes de guardar"),
                          ("Almacén de datos", "tablas limpias")], {"resaltar": (2,)}),
               "Un almacén de datos recibe datos de los sistemas de operación de una organización, como ventas e inventarios, "
               "y los transforma antes de guardarlos. Por eso lo que hay dentro ya está limpio. La contraparte es el costo y "
               "la rigidez: no es el lugar para guardar texto libre o eventos sin forma fija.",
               define=["almacén de datos"])
    g.concepto("Parte 2 · Esquema", "Esquema en escritura y esquema en lectura", "Cuándo se revisa que los datos tengan la forma correcta",
               "Un esquema describe la estructura de los datos: qué columnas hay y de qué tipo es cada una. Se puede aplicar al guardar o al leer.",
               "Decide cuándo aparecen los errores: al guardar, cuando todavía se puede rechazar el dato, o al consultar, cuando ya está guardado.",
               "En lectura todo se guarda sin protestar, así que un error puede pasar meses sin que nadie lo note.",
               ("dos", ("En escritura", ["Se valida al guardar", "Un registro que no cumple se rechaza", "Típico del almacén de datos"]),
                       ("En lectura", ["Se guarda tal como llega", "El esquema se aplica al leer", "Flexible; errores tardíos"])),
               "Un esquema es la descripción de la estructura de los datos. Con esquema en escritura, los datos se validan contra "
               "el esquema al guardarse y un registro que no cumple se rechaza. Con esquema en lectura, los datos se guardan "
               "tal como llegan y el esquema se aplica al leerlos. La diferencia práctica es el momento en que aparece un error.",
               define=["esquema", "esquema en escritura", "esquema en lectura"])
    g.concepto("Parte 2 · Lago de datos", "El lago de datos (data lake)", "Almacenamiento barato para datos en su formato original",
               "Un repositorio de almacenamiento barato (los discos de un clúster o el almacenamiento de objetos en la nube) con datos de muchas fuentes en su formato original.",
               "Permite guardar todo, estructurado o no, sin decidir de antemano cómo se usará. Usa esquema en lectura.",
               "Sin reglas, un lago se llena de archivos que nadie sabe interpretar ni en qué estado están.",
               ("rejilla", [("Tablas", "exportadas de sistemas"), ("Texto", "documentos, mensajes"),
                            ("Eventos", "registros de actividad"), ("Imágenes", "y otros binarios")], {"cols": 2}),
               "Un lago de datos es un repositorio barato donde se guardan datos de muchas fuentes en su formato original. "
               "Puede estar en los discos de un clúster o en almacenamiento de objetos en la nube. Como usa esquema en lectura, "
               "acepta cualquier cosa; por eso necesita orden, que es lo que aporta la idea de la siguiente diapositiva.",
               define=["lago de datos"])
    g.concepto("Parte 2 · Lakehouse", "El lakehouse une el lago y el almacén", "Archivos abiertos con las garantías de una tabla",
               "Archivos abiertos dentro de un lago de datos, más una capa de tablas que ofrece las garantías de un almacén de datos.",
               "Da lo mejor de ambos: almacenamiento barato y abierto, con escrituras confiables y esquema validado.",
               "En este curso se trabaja con archivos abiertos, sin esa capa de tablas; el curso py611 la estudia.",
               ("pila", [("Capa de tablas", "transacciones, esquema validado, historial de versiones"),
                         ("Archivos abiertos", "en el lago de datos")], {"resaltar": (0,)}),
               "Un lakehouse guarda los datos en archivos abiertos dentro de un lago de datos y añade una capa de tablas con tres "
               "garantías: transacciones confiables (una escritura se completa entera o no se aplica), validación del esquema en "
               "escritura e historial de versiones de cada tabla. En py601 no se usa esa capa: se trabaja directamente con archivos.",
               define=["lakehouse"])

    g.parte(3, "Cómo viajan los datos", "Una canalización extrae, transforma y carga. El orden importa.",
            "La tercera parte trata el movimiento de los datos desde sus fuentes hasta donde se analizan.")
    g.concepto("Parte 3 · Canalización", "Una canalización de datos (pipeline)", "Extraer, transformar y cargar",
               "Un proceso que mueve datos desde sus fuentes hasta donde se analizan, en tres pasos: extraer, transformar y cargar.",
               "Es el producto principal de la ingeniería de datos: cada reporte confiable depende de una canalización que funcione igual cada vez.",
               None,
               ("flujo", [("Extraer", "de las fuentes"), ("Transformar", "limpiar, unir, calcular"), ("Cargar", "en el destino")]),
               "Una canalización de datos es un proceso que mueve datos desde sus fuentes hasta donde se analizan. Tiene tres pasos: "
               "extraer de las fuentes; transformar, que incluye limpiar, unir y calcular; y cargar en el destino. "
               "En inglés se llaman Extract, Transform y Load.",
               define=["canalización"])
    g.concepto("Parte 3 · ETL y ELT", "ETL y ELT: el orden de los dos últimos pasos", "Transformar antes o después de guardar",
               "ETL transforma en un motor intermedio y después carga. ELT carga los datos crudos y los transforma en el propio destino.",
               "ETL encaja con el almacén de datos y su esquema en escritura; ELT, con el lago de datos y el lakehouse.",
               "No se elige por moda: depende de dónde vive el dato crudo y de dónde se valida el esquema.",
               ("pila", [("ETL", "Extraer → Transformar → Cargar"), ("ELT", "Extraer → Cargar → Transformar")]),
               "El orden de transformar y cargar da nombre a dos enfoques. En ETL se transforma en un motor intermedio, antes de "
               "guardar; es el uso típico con un almacén de datos. En ELT se cargan primero los datos crudos y se transforman en el "
               "destino; es lo típico en un lago de datos o un lakehouse.",
               define=["ETL", "ELT"])

    g.parte(4, "Cómo se ordenan los datos", "La arquitectura de medallón: tres capas, cada una de mayor calidad.",
            "La cuarta parte presenta una forma muy usada de organizar un lakehouse: por capas de calidad.")
    g.concepto("Parte 4 · Medallón", "La arquitectura de medallón", "Bronce, plata y oro",
               "Una forma de organizar un lakehouse en tres capas, cada una con datos de mayor calidad que la anterior.",
               "Separa responsabilidades: guardar lo crudo, limpiarlo y resumirlo son tareas distintas, en lugares distintos.",
               "Guardar la capa bronce sin cambios es lo que permite volver a procesar todo si una regla de limpieza cambia.",
               ("pila", [("Oro", "agregados listos para el negocio: total por región y mes"),
                         ("Plata", "limpios, validados y sin duplicados"),
                         ("Bronce", "crudos, tal como llegan de la fuente")], {"resaltar": (2,)}),
               "La arquitectura de medallón organiza un lakehouse en tres capas. Bronce guarda los datos crudos, tal como llegan. "
               "Plata guarda datos limpios, validados y sin duplicados. Oro guarda datos agregados y listos para el negocio. "
               "La capa bronce es el seguro de toda la canalización: si cambia una regla, se reprocesa desde ahí. "
               "La guía A7 recorre una canalización de bronce a plata.",
               define=["medallón", "bronce", "plata", "oro", "reproceso"])
    g.diagrama("Parte 4 · Ejemplo resuelto", "Cada tarea tiene su capa", "Un caso con lecturas de sensores, como el ejercicio 2 del notebook",
               ("tabla", [["Tarea", "Capa", "Por qué"],
                          ["Guardar sin cambios los archivos de texto de los sensores", "Bronce", "Es el dato crudo"],
                          ["Conservar el archivo original para reprocesar", "Bronce", "Permite repetir la limpieza"],
                          ["Eliminar lecturas duplicadas y temperaturas imposibles", "Plata", "Es limpieza y validación"],
                          ["Convertir fechas de texto a fecha y homologar ciudades", "Plata", "Es limpieza de tipos y valores"],
                          ["Temperatura promedio por ciudad y día para un tablero", "Oro", "Es un agregado para el negocio"]],
                {"anchos": [6.4, 1.6, 3.83], "tam": 13, "alto_fila": 0.55}),
               "Regla práctica: si la tarea cambia el dato, no es bronce; si lo resume, es oro.",
               "Este ejemplo resuelto usa las mismas tareas que el ejercicio 2 del notebook 02, para que compruebes tu respuesta. "
               "La regla práctica es útil: bronce no cambia nada; plata limpia y valida sin resumir; oro resume para quien toma decisiones.")

    g.parte(5, "Qué tan rápido", "Lote, flujo continuo y el acuerdo que decide entre ellos.",
            "La última parte trata del tiempo: cuánto puede esperar quien usa el resultado.")
    g.concepto("Parte 5 · Lote y flujo", "Procesamiento por lotes y en flujo continuo", "Todo de una vez, o conforme llega",
               "Por lotes: un conjunto completo y acotado de datos se procesa de una sola vez. En flujo continuo: los datos se procesan conforme llegan, en porciones pequeñas.",
               "La elección depende de cuánto puede esperar quien usa el resultado. Este curso se centra en el procesamiento por lotes.",
               "Flujo continuo no es «mejor»: es más complejo de operar y solo se justifica si el resultado se necesita en segundos.",
               ("dos", ("Por lotes", ["Las ventas del día anterior", "Cada madrugada, de una vez", "Datos acotados"]),
                       ("En flujo continuo", ["Lecturas de sensores", "Cada segundo, en porciones", "Datos sin final"])),
               "En el procesamiento por lotes se toma un conjunto de datos completo y acotado y se procesa de una sola vez, por "
               "ejemplo todas las ventas del día anterior cada madrugada. En flujo continuo los datos se procesan conforme llegan, "
               "por ejemplo las lecturas de sensores cada segundo. La pregunta que decide es cuánto puede esperar quien usa el resultado.",
               define=["lote", "flujo continuo"])
    g.concepto("Parte 5 · SLA", "El acuerdo de nivel de servicio (SLA)", "Un compromiso medible que guía la arquitectura",
               "Un compromiso medible sobre un servicio. En datos se expresa como frescura («el reporte está listo antes de las 7:00») o como disponibilidad («la tabla responde el 99.9 % del tiempo»).",
               "Convierte «lo antes posible» en un número: con él se decide entre lote y flujo continuo.",
               "Un SLA sin medición no sirve: hay que poder comprobar cada día si se cumplió.",
               ("flujo", [("SLA", "¿para cuándo?"), ("Cada día", "basta un lote"), ("En segundos", "flujo continuo")], {"resaltar": (0,)}),
               "Un acuerdo de nivel de servicio, SLA por sus siglas en inglés, es un compromiso medible. En datos suele hablar de "
               "frescura o de disponibilidad. El SLA guía la arquitectura: si el reporte debe actualizarse cada día, basta un "
               "proceso por lotes; si debe reflejar cambios en segundos, hace falta flujo continuo.",
               define=["SLA"])
    g.concepto("Parte 5 · Dónde encaja Spark", "Dónde encaja Apache Spark", "Un motor de cómputo distribuido, no un lugar para guardar",
               "Un motor de cómputo distribuido para procesar grandes volúmenes de datos en un clúster. Usa la memoria cuando los datos caben y el disco cuando no.",
               "Es el paso «transformar» de muchas canalizaciones: sirve para ETL y para ELT, por lotes o en flujo continuo.",
               "Spark no almacena datos: lee y escribe en sistemas de archivos, almacenamiento de objetos o bases de datos.",
               ("flujo", [("Lago de datos", "archivos"), ("Apache Spark", "transforma en el clúster"), ("Capas", "bronce, plata, oro")],
                {"resaltar": (1,)}),
               "Apache Spark es un motor de cómputo distribuido: reparte el trabajo en un clúster y aprovecha la memoria. "
               "No guarda datos por su cuenta: los lee de donde estén y escribe el resultado en otro lugar. Por eso encaja como el "
               "paso «transformar» de una canalización, antes de cargar (ETL) o dentro del lago (ELT). La guía A2 explica cómo trabaja por dentro.",
               define=["Spark"])
    g.errores("Cuatro confusiones frecuentes", [
        ("Lago y almacén", "pensar que un lago de datos garantiza la calidad.", "recordar que el lago acepta todo: la calidad la ponen las capas y sus reglas."),
        ("ETL y ELT", "elegir por moda.", "preguntar dónde vive el dato crudo y dónde se valida el esquema."),
        ("Bronce", "limpiar «un poco» los datos al guardarlos en bronce.", "guardar bronce sin cambios; limpiar en plata."),
        ("Flujo continuo", "usarlo siempre porque suena más moderno.", "partir del SLA: si basta cada día, un lote es más simple."),
    ], "Cuatro errores que aparecen al empezar. El más costoso es limpiar en bronce: si la regla de limpieza estaba mal, ya no "
       "queda el dato original para repetir el proceso.")
    g.repaso("Lo que conviene llevarse", [
        "Big Data aparece cuando el volumen, la velocidad, la variedad o la veracidad superan a un solo equipo; la respuesta es un clúster.",
        "El almacén valida el esquema en escritura; el lago lo aplica en lectura; el lakehouse une ambos con una capa de tablas.",
        "Una canalización extrae, transforma y carga; ETL transforma antes de cargar y ELT después.",
        "El medallón ordena los datos en bronce (crudo), plata (limpio) y oro (agregado); bronce permite reprocesar.",
        "El SLA decide entre lote y flujo continuo; Spark es el motor que transforma, no un lugar para guardar.",
    ], "Cinco ideas para llevarse. Si alguna no te queda clara, vuelve a la parte correspondiente antes de pasar al notebook.")
    g.resumen("Cada concepto y la pregunta que responde", [
        ["Concepto", "Qué responde", "Ejemplo"],
        ["Big Data y cuatro V", "¿Por qué no basta un equipo?", "Lecturas cada segundo de miles de sensores"],
        ["Clúster", "¿Cómo se reparte el trabajo?", "Varias computadoras procesan una parte cada una"],
        ["Almacén de datos", "¿Dónde están los datos limpios para reportes?", "Tablas de ventas validadas"],
        ["Esquema en escritura / lectura", "¿Cuándo se revisa la estructura?", "Al guardar / al consultar"],
        ["Lago de datos", "¿Dónde guardo todo, barato?", "Archivos en su formato original"],
        ["Lakehouse", "¿Cómo tener garantías sobre archivos abiertos?", "Capa de tablas sobre el lago"],
        ["ETL / ELT", "¿Transformo antes o después de cargar?", "Motor intermedio / en el destino"],
        ["Medallón", "¿En qué capa va cada tarea?", "Bronce, plata y oro"],
        ["Lote / flujo continuo", "¿Todo de una vez o conforme llega?", "Cada madrugada / cada segundo"],
        ["SLA", "¿Para cuándo se necesita?", "Listo antes de las 7:00"],
    ], "Tabla para llevarse: cada concepto de la guía con la pregunta que responde y un ejemplo.", anchos=[3.2, 4.4, 4.23])
    g.explicalo([
        "¿Por qué un lago de datos necesita reglas para no volverse inútil?",
        "¿Qué gana una canalización al guardar la capa bronce sin cambios?",
        "¿En qué se diferencian ETL y ELT, y dónde se valida el esquema en cada uno?",
        "Si un tablero debe actualizarse cada hora, ¿qué preguntas harías antes de elegir lote o flujo continuo?",
    ], [
        "puedes decir en qué capa del medallón va una tarea y por qué;",
        "relacionas esquema en escritura con el almacén y esquema en lectura con el lago;",
        "eliges entre lote y flujo continuo a partir de un SLA, no por costumbre;",
        "explicas por qué Spark no es un lugar para guardar datos.",
    ], "Antes de pasar al notebook, comprueba lo que entendiste. A la izquierda hay preguntas para responder en voz alta o por "
       "escrito, sin mirar la guía. A la derecha, señales de que el tema quedó claro.")
    g.practica([
        "Big Data, cuatro V y clúster.",
        "Almacén, lago y lakehouse; esquema en escritura y en lectura.",
        "ETL y ELT; capas del medallón; lote, flujo continuo y SLA.",
        "Para otros proyectos: dibuja las capas y el SLA antes de elegir herramientas.",
    ], NB, "Siguiente guía: A2 · Cómo trabaja Spark por dentro.",
        "Resumen: una arquitectura de datos responde dónde se guardan los datos, cómo viajan y qué tan rápido deben llegar. "
        "Practica con los dos ejercicios del notebook 02: clasificar casos en lote o flujo continuo y en ETL o ELT, y asignar "
        "tareas a las capas del medallón. La liga apunta a la rama principal del repositorio del curso.")
    return g
