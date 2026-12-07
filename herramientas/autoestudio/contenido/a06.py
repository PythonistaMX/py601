"""A6 · De la consulta al plan de ejecución (notebooks 11, 12, 15 y 16; planes del 09)."""
from auto import Guia

NB = [("11", "11_sparksql_vistas_y_catalogo.ipynb", "vistas temporales, mismo plan, catálogo"),
      ("12", "12_sql_consultas_tipos_y_ansi.ipynb", "orden lógico, conversiones seguras"),
      ("15", "15_tablas_y_bases_de_datos.ipynb", "tablas, CTAS, INSERT OVERWRITE, vistas"),
      ("16", "16_ventanas_pivot_y_distribucion.ipynb", "ventanas, PIVOT y distribución")]


def construir():
    g = Guia(6, "De la consulta al plan de ejecución", "py601_A06_de_la_consulta_al_plan_de_ejecucion_v1.pptx")
    g.portada("De la consulta al plan de ejecución",
              "Guía para estudiar por tu cuenta: qué pasa entre escribir una consulta SQL y obtener el resultado",
              "Esta guía explica el camino de una consulta SQL: cómo se registra lo que se consulta, en qué orden se evalúa, "
              "cómo se convierte en un plan y qué objetos se guardan. Acompaña a los notebooks 11, 12, 15 y 16, y retoma los "
              "planes del notebook 09.")
    g.introduccion(
        "¿Qué hace Spark con tu consulta SQL?",
        "Spark SQL, las vistas y el catálogo, el plan de ejecución, el orden lógico de una consulta, el modo ANSI, las tablas y vistas de una base de datos, el giro de tablas y la distribución de filas.",
        "dos consultas que piden lo mismo cuestan lo mismo: entender el plan permite escribir la que sea más clara sin miedo al rendimiento.",
        "registrar datos para SQL, leer el orden lógico de una consulta, distinguir una vista de una tabla, explicar un error del modo ANSI y elegir cómo repartir filas.",
        ("pila", [("Consulta SQL o cadena de métodos", "qué se quiere"), ("Plan lógico", "qué se pide"),
                  ("Plan físico", "cómo se ejecuta"), ("Resultado", "un DataFrame")], {"flechas": True, "resaltar": (2,)}),
        "El diagrama es el hilo de la guía: una consulta, escrita en SQL o con métodos, se convierte en un plan lógico, el "
        "optimizador lo convierte en un plan físico y el resultado es un DataFrame. La parte 2 define ambos planes.",
        prerreq="Prerrequisito: guías A2 a A5 (partición, shuffle, contrato, agregación, unión, broadcast).")
    g.necesitas("Cuatro ideas de las guías anteriores", [
        ("A2 · Perezoso", "Las transformaciones no se ejecutan hasta una acción; Spark planea el cálculo completo."),
        ("A3 · Parquet", "Archivos columnares que no se modifican; overwrite reemplaza y append agrega."),
        ("A5 · Agregar y unir", "Filtrar antes y después de agrupar; ventanas; broadcast frente a shuffle."),
        ("A5 · SQL", "Un lenguaje para consultar tablas; las uniones del notebook 13 ya lo usaron."),
    ], "Esta guía se apoya en cuatro ideas. La más importante es la evaluación perezosa: como Spark ve todo el cálculo antes de "
       "ejecutarlo, puede convertirlo en un plan y optimizarlo.")
    g.temas("Cuatro partes, de la consulta a los objetos", [
        ("Spark SQL", "SQL declarativo, vistas temporales y catálogo"),
        ("Del texto al plan", "plan lógico y físico, ejecución adaptativa, orden lógico, modo ANSI"),
        ("Bases de datos, tablas y vistas", "DDL y DML, crear tablas, reemplazar su contenido"),
        ("Dar forma y repartir", "ventanas en SQL, PIVOT, UNPIVOT y distribución de filas"),
    ], "La guía tiene cuatro partes y un repaso.")

    g.parte(1, "Spark SQL", "Dos interfaces para el mismo motor.",
            "La primera parte presenta SQL dentro de Spark y lo que hace falta para consultar un DataFrame con él.")
    g.concepto("Parte 1 · SQL declarativo", "SQL describe qué, no cómo", "Spark SQL y la API de DataFrame comparten motor",
               "SQL es un lenguaje declarativo para consultar tablas: se describe qué resultado se quiere y no cómo calcularlo. Spark SQL es el módulo de Spark que lo ejecuta.",
               "SQL y la API de DataFrame pasan por el mismo optimizador: se pueden mezclar y elegir en cada paso la más clara.",
               "Que sean equivalentes no quiere decir que todo exista en ambas: algunas funciones tienen nombre distinto en cada interfaz.",
               ("dos", ("API de DataFrame", ["Métodos encadenados", "Guías A2 a A5"]), ("SQL", ["Texto declarativo", "Mismo plan, mismo motor"])),
               "SQL es declarativo: dice qué se quiere. Spark SQL ejecuta consultas SQL sobre los mismos datos que la API de "
               "DataFrame. En el notebook 11 una consulta SQL y una cadena de métodos que piden lo mismo producen el mismo plan.",
               define=["SQL", "declarativo", "Spark SQL"])
    g.concepto("Parte 1 · Vista temporal", "Una vista temporal da nombre a un DataFrame", "Para poder usarlo en SQL",
               "Un nombre para el plan de un DataFrame, registrado en la SparkSession. No guarda datos: cada consulta vuelve a calcular el plan.",
               "SQL consulta nombres, no variables de Python: la vista es el puente entre ambos mundos.",
               "Crear una vista con un nombre que ya existe produce un error; la variante «crear o reemplazar» lo sobrescribe.",
               ("flujo", [("DataFrame", "lecturas de sensores"), ("Vista temporal", "un nombre"), ("Consulta SQL", "devuelve un DataFrame")],
                {"resaltar": (1,)}),
               "Una vista temporal pertenece a la SparkSession: existe mientras la SparkSession está activa. El método sql ejecuta una "
               "consulta y devuelve un DataFrame, así que el resultado puede seguir con métodos o registrarse como otra vista para un "
               "paso intermedio. El notebook 11 usa lecturas sintéticas de sensores.",
               define=["vista temporal"])
    g.concepto("Parte 1 · Catálogo", "El catálogo: lo que conoce la SparkSession", "El registro de bases de datos, tablas y vistas",
               "El registro de los objetos que conoce Spark, con sus metadatos: los datos que describen a otros datos (nombres, columnas, tipos, ubicación).",
               "Permite saber qué existe antes de consultarlo: listar tablas, comprobar si una existe, eliminar una vista.",
               "En este curso el catálogo vive en memoria: al detener la SparkSession se pierde el registro, aunque los archivos sigan en disco.",
               ("pila", [("Catálogo", "registro con metadatos"), ("Base de datos", "agrupa tablas y vistas"),
                         ("Tablas y vistas", "nombres que se consultan")], {"resaltar": (0,)}),
               "El catálogo registra bases de datos, tablas y vistas con sus metadatos. Consultar una vista que no existe produce un "
               "error de tabla o vista no encontrada. Un catálogo persistente, que recuerde los objetos entre ejecuciones, queda "
               "fuera del curso.",
               define=["catálogo", "metadatos"])

    g.parte(2, "Del texto al plan", "Qué se pide, cómo se ejecuta y en qué orden se evalúa.",
            "La segunda parte sigue a una consulta desde su texto hasta su ejecución.")
    g.concepto("Parte 2 · Planes", "Plan lógico y plan físico", "Qué se pide y cómo se ejecuta",
               "El plan lógico describe qué se pide sin decir cómo. El optimizador lo convierte en un plan físico: las operaciones concretas, como qué se lee, con qué estrategia se une y cuándo se mueven datos.",
               "En el plan físico se ven los costos: un intercambio de datos es un shuffle y la estrategia de unión aparece por su nombre.",
               "El plan que se imprime antes de ejecutar es provisional (siguiente diapositiva).",
               ("flujo", [("Plan lógico", "qué"), ("Optimizador", "reordena y elige"), ("Plan físico", "cómo")], {"resaltar": (2,)}),
               "Gracias a la evaluación perezosa, Spark ve todo el cálculo antes de ejecutarlo. Arma un plan lógico, lo optimiza y "
               "obtiene un plan físico. El método explain lo muestra. En el notebook 09 se buscan en él la unión con broadcast, la "
               "unión con shuffle y los intercambios.",
               define=["plan lógico", "plan físico", "optimizador"])
    g.concepto("Parte 2 · Ejecución adaptativa", "El plan impreso es provisional", "Ejecución adaptativa (AQE)",
               "Una función de Spark, activa por omisión desde la versión 3.2, que ajusta el plan físico mientras ejecuta, con lo que mide de los datos reales.",
               "Junta particiones pequeñas después de un shuffle, cambia a broadcast si un lado resulta pequeño y divide las particiones sesgadas.",
               "El plan que se ejecutó puede ser distinto del que se imprimió: el impreso aparece marcado como no final.",
               ("rejilla", [("Junta particiones", "pequeñas, tras un shuffle"), ("Cambia a broadcast", "si un lado es pequeño"),
                            ("Divide particiones", "sesgadas: con muchas más filas")], {"cols": 3}),
               "La ejecución adaptativa ajusta el plan con datos reales. Una partición sesgada es la que tiene muchas más filas que las "
               "demás. Por eso el notebook 16 desactiva un momento la unión de particiones: con datos tan pequeños, Spark juntaría "
               "todo en una sola partición y no se vería el reparto.",
               define=["ejecución adaptativa", "sesgada"])
    g.concepto("Parte 2 · Orden lógico", "El orden lógico de una consulta", "Se escribe en un orden y se evalúa en otro",
               "Una consulta se escribe con SELECT primero, pero se evalúa así: tomar las filas, descartar filas, formar grupos, descartar grupos, calcular columnas, ordenar y recortar.",
               "De este orden se deduce qué se puede usar y dónde: ordenar puede usar los alias porque va después de calcular las columnas.",
               "Una agregación no puede ir en WHERE, porque WHERE va antes de agrupar: el error dice que la condición no es válida.",
               ("tabla", [["Paso", "Cláusula", "Qué hace"], ["1", "FROM", "Toma las filas"], ["2", "WHERE", "Descarta filas"],
                          ["3", "GROUP BY", "Forma grupos"], ["4", "HAVING", "Descarta grupos"], ["5", "SELECT", "Calcula columnas"],
                          ["6", "ORDER BY", "Ordena"], ["7", "LIMIT, OFFSET", "Recortan"]],
                {"anchos": [0.8, 1.9, 2.75], "tam": 12, "alto_fila": 0.5}),
               "El orden lógico explica muchos errores. Filtrar por una suma con WHERE falla porque la suma aún no existe en el paso 2; "
               "se usa HAVING, que va después de agrupar. Es la misma diferencia de la guía A5 entre filtrar antes y después de agrupar.",
               define=["orden lógico"])
    g.concepto("Parte 2 · Modo ANSI", "El modo ANSI: un error en lugar de un nulo", "Activo por omisión desde Spark 4.0",
               "Con el modo ANSI activo, Spark sigue con rigor el estándar SQL: una conversión inválida, un desbordamiento o una división entre cero producen un error en lugar de un nulo.",
               "Un error temprano es mejor que un nulo silencioso que llega al reporte.",
               "Cuando un nulo es la respuesta deseada, cada operación tiene una versión tolerante: convertir, dividir, sumar, restar o multiplicar con «try».",
               ("dos", ("Conversión estricta", ["«abc» a entero", "Error de entrada inválida"]),
                       ("Conversión tolerante", ["«abc» a entero", "NULL, y la consulta sigue"])),
               "ANSI SQL es el estándar del lenguaje. Desde Spark 4.0 el modo ANSI está activo por omisión. En el notebook 12, convertir "
               "el texto «abc» a entero produce un error de entrada inválida; la versión tolerante devuelve NULL. Es la misma conversión "
               "tolerante de la guía A4.",
               define=["modo ANSI"])

    g.parte(3, "Bases de datos, tablas y vistas", "Objetos con nombre en el catálogo.",
            "La tercera parte crea objetos con nombre en el catálogo y explica qué se guarda en disco.")
    g.diagrama("Parte 3 · Objetos", "Cuatro objetos del catálogo", "Qué es cada uno y qué guarda en disco",
               ("tabla", [["Objeto", "Qué es", "Qué guarda en disco"],
                          ["Base de datos", "Un espacio de nombres que agrupa tablas y vistas", "Una carpeta en el almacén del curso"],
                          ["Tabla", "Un nombre asociado a un esquema, un formato y una carpeta con datos", "Los archivos de datos (Parquet)"],
                          ["Vista", "Un nombre para una consulta; cada uso la vuelve a ejecutar", "Nada"],
                          ["Vista temporal", "Una vista de la SparkSession, no de una base de datos", "Nada"]],
                {"anchos": [2.2, 5.6, 4.03], "tam": 14, "alto_fila": 0.7}),
               "Una vista guarda la consulta, no los datos: refleja las filas nuevas de su tabla.",
               "El catálogo registra estos cuatro objetos. Solo las bases de datos y las tablas dejan algo en disco: carpetas y archivos "
               "dentro del almacén del curso. Una vista no guarda nada; por eso, si su tabla recibe una fila nueva, la vista la "
               "muestra la siguiente vez. En el notebook 15, una vista sobre estaciones pasa de 4 a 5 filas al insertar la estación E5.",
               define=["base de datos", "tabla", "vista"])
    g.concepto("Parte 3 · DDL y DML", "DDL define objetos; DML cambia filas", "Dos familias de instrucciones",
               "El DDL crea, cambia, describe o elimina objetos: crear, alterar, eliminar, describir, mostrar, usar. El DML inserta o cambia filas.",
               "Separar ambas familias ayuda a leer un script: primero se define la forma, después se cargan los datos.",
               "Insertar con el número o el tipo de columnas equivocado falla: la tabla valida cada fila, como el esquema en escritura de la guía A1.",
               ("dos", ("DDL", ["Crear base de datos o tabla", "Describir y mostrar", "Eliminar"]), ("DML", ["Insertar filas", "Reemplazar el contenido"])),
               "DDL significa lenguaje de definición de datos y DML, lenguaje de manipulación de datos. En el notebook 15 se crea la base "
               "sensores_db, una tabla de estaciones en Parquet con su esquema, y se insertan filas. Insertar una columna de más, o el "
               "texto «alta» en una columna numérica, produce un error.",
               define=["DDL", "DML"])
    g.concepto("Parte 3 · Crear y reemplazar", "Tres formas de crear una tabla", "Con esquema, desde una consulta o copiando el esquema",
               "Con esquema: se escriben las columnas y el formato. Desde una consulta (CTAS): la tabla toma el esquema y las filas del resultado. Con LIKE: copia solo el esquema, sin filas.",
               "Reemplazar el contenido con INSERT OVERWRITE es idempotente: repetirlo deja el mismo resultado, como overwrite en la guía A3.",
               "Una tabla de archivos Parquet no cambia filas en su lugar: UPDATE y DELETE necesitan un formato de tabla transaccional, que el curso no usa.",
               ("pila", [("Con esquema", "columnas y formato"), ("CTAS", "Create Table As Select"), ("LIKE", "solo el esquema")]),
               "CTAS significa crear una tabla a partir de una consulta. Una tabla Parquet es una carpeta de archivos que no se "
               "modifican: se pueden agregar archivos o reemplazarlos todos, pero no cambiar una fila. Por eso UPDATE produce un error de "
               "operación no soportada. El curso py611 estudia los formatos transaccionales.",
               define=["CTAS", "INSERT OVERWRITE"])

    g.parte(4, "Dar forma y repartir", "Girar tablas y decidir dónde queda cada fila.",
            "La última parte da forma a los resultados y controla cómo se reparten las filas al final de una consulta.")
    g.concepto("Parte 4 · PIVOT", "Girar filas en columnas", "Una tabla dinámica, como en una hoja de cálculo",
               "Girar (PIVOT) convierte los valores de una columna en columnas nuevas, con una agregación en cada celda. UNPIVOT hace lo contrario: junta varias columnas en dos, nombre y valor.",
               "Pasa de un formato largo, cómodo para agrupar, a uno ancho, cómodo para leer; y de vuelta.",
               "Las columnas que PIVOT no nombra también agrupan: una columna olvidada multiplica las filas y llena de NULL las celdas. UNPIVOT descarta los NULL.",
               ("flujo", [("Una fila por recorrido", "región, conejos"), ("PIVOT", "suma por región"), ("Una fila", "Norte, Sur, Este, Oeste")],
                {"resaltar": (1,)}),
               "En el notebook 16, un censo de conejos por recorrido se gira para tener una columna por región. Si la vista también "
               "trae liebres y no se nombran en el giro, agrupan: hay una fila por cada valor distinto de liebres y casi todas las "
               "celdas quedan en NULL. Se corrige eligiendo antes las columnas con WITH o agregando la otra columna dentro del giro.",
               define=["PIVOT", "UNPIVOT", "girar"])
    g.concepto("Parte 4 · Distribución", "Decidir en qué partición queda cada fila", "DISTRIBUTE BY, SORT BY y CLUSTER BY",
               "DISTRIBUTE BY reparte con un shuffle para que las filas con el mismo valor queden en la misma partición. SORT BY ordena dentro de cada partición. CLUSTER BY hace ambas cosas.",
               "Antes de escribir archivos particionados, reunir cada valor en una partición reduce los archivos pequeños (guía A3).",
               "La misma partición no es una partición exclusiva: dos valores pueden compartirla. ORDER BY da un orden global, que es más caro.",
               ("tabla", [["Especie", "Partición"], ["setosa", "0"], ["virginica", "0"], ["versicolor", "3"]],
                {"anchos": [2.8, 2.65], "tam": 14, "alto_fila": 0.65}),
               "En el notebook 16, con 4 particiones de shuffle, DISTRIBUTE BY especie deja todas las flores de cada especie juntas: "
               "setosa y virginica comparten la partición 0 y versicolor queda en la 3. En el plan, CLUSTER BY aparece como un "
               "reparto por hash de la especie en 4 particiones con orden local; ORDER BY, como un reparto por rangos con orden global.",
               define=["DISTRIBUTE BY", "SORT BY", "CLUSTER BY"],
               ejemplo="Iris con 4 particiones: setosa y virginica en la 0, versicolor en la 3.")
    g.errores("Cuatro errores comunes", [
        ("Agregación en WHERE", "filtrar por una suma con WHERE.", "usar HAVING, que va después de agrupar."),
        ("Vista como copia", "creer que una vista guarda los datos.", "recordar que guarda la consulta y refleja las filas nuevas."),
        ("UPDATE en Parquet", "intentar cambiar una fila de una tabla de archivos.", "reemplazar el contenido con INSERT OVERWRITE."),
        ("PIVOT con columnas de más", "girar una vista con columnas que no se nombran.", "elegir antes las columnas con WITH."),
    ], "Cuatro errores frecuentes al pasar a SQL. El primero se explica con el orden lógico de la consulta.")
    g.repaso("Lo que conviene llevarse", [
        "SQL es declarativo; Spark SQL y la API de DataFrame producen el mismo plan. Una vista temporal da nombre a un DataFrame.",
        "El catálogo registra bases de datos, tablas y vistas con sus metadatos; en el curso vive en memoria.",
        "Plan lógico: qué se pide; plan físico: cómo se ejecuta. La ejecución adaptativa lo ajusta mientras ejecuta.",
        "El orden lógico (FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT) dice qué se puede usar en cada cláusula; el modo ANSI falla ante lo inválido.",
        "Una tabla guarda archivos y una vista solo la consulta; PIVOT gira; DISTRIBUTE BY decide la partición de cada fila.",
    ], "Cinco ideas para llevarse de esta guía.")
    g.resumen("Cada pieza y lo que guarda o decide", [
        ["Pieza", "Qué es", "Qué guarda o decide"],
        ["Vista temporal", "Nombre para el plan de un DataFrame", "Nada; vive en la SparkSession"],
        ["Catálogo", "Registro con metadatos", "Qué objetos existen"],
        ["Plan lógico / físico", "Qué se pide / cómo se ejecuta", "Estrategias e intercambios"],
        ["Ejecución adaptativa", "Ajuste del plan al ejecutar", "Junta, cambia a broadcast, divide"],
        ["Orden lógico", "Orden de evaluación de las cláusulas", "Qué se puede usar en cada una"],
        ["Modo ANSI", "Rigor del estándar SQL", "Error en lugar de nulo"],
        ["Tabla", "Nombre, esquema, formato y carpeta", "Archivos de datos"],
        ["Vista", "Nombre para una consulta", "Nada; refleja su tabla"],
        ["PIVOT / UNPIVOT", "Girar filas y columnas", "Forma larga o ancha"],
        ["DISTRIBUTE BY", "Reparto por valor", "Partición de cada fila"],
    ], "Tabla para llevarse con cada pieza de la guía.", anchos=[3.0, 4.6, 4.23])
    g.explicalo([
        "¿Por qué una consulta SQL y una cadena de métodos pueden costar lo mismo?",
        "¿Por qué ORDER BY puede usar un alias y WHERE no puede usar una suma?",
        "¿Qué diferencia hay entre una tabla, una vista y una vista temporal?",
        "¿Por qué el plan impreso puede no ser el que se ejecutó?",
    ], [
        "registras un DataFrame como vista y lo consultas con SQL;",
        "corriges un error de agregación en WHERE con el orden lógico;",
        "eliges entre crear una tabla, una vista o una vista temporal;",
        "explicas qué hace DISTRIBUTE BY y qué no hace.",
    ], "Comprueba lo que entendiste antes de pasar a los notebooks 11, 12, 15 y 16.")
    g.practica([
        "SQL declarativo, vistas temporales y catálogo.",
        "Planes, ejecución adaptativa, orden lógico y modo ANSI.",
        "Bases de datos, tablas, vistas, CTAS e INSERT OVERWRITE.",
        "Ventanas en SQL, PIVOT, UNPIVOT y distribución.",
    ], NB, "Siguiente guía: A7 · Una canalización por capas de punta a punta.",
        "Resumen: una consulta se registra con nombres del catálogo, se evalúa en un orden lógico y se convierte en un plan "
        "físico. Practica con los ejercicios de los notebooks 11, 12, 15 y 16.")
    return g
