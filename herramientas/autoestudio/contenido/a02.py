"""A2 · Cómo trabaja Spark por dentro (notebooks 02, 03 y 04)."""
from auto import Guia

NB = [("02", "02_arquitectura_de_spark.ipynb", "las piezas de una aplicación en tu equipo"),
      ("03", "03_sparksession_y_ui.ipynb", "ficha de la aplicación y conteo de trabajos"),
      ("04", "04_rdd_esencial.ipynb", "transformaciones, acciones, shuffle y linaje")]


def construir():
    g = Guia(2, "Cómo trabaja Spark por dentro", "py601_A02_como_trabaja_spark_por_dentro_v1.pptx")
    g.portada("Cómo trabaja Spark por dentro",
              "Guía para estudiar por tu cuenta: quién coordina, quién calcula y cuándo se ejecuta de verdad un cálculo",
              "Esta guía explica el modelo de ejecución de Spark: las piezas de una aplicación, cómo se reparten los datos y "
              "cuándo se ejecuta un cálculo. Acompaña a los notebooks 02, 03 y 04.")
    g.introduccion(
        "¿Qué pasa entre tu código y el resultado?",
        "las piezas de una aplicación Spark, cómo se reparten los datos en particiones y cómo un cálculo se convierte en trabajos, etapas y tareas.",
        "casi todo lo que hace lento o rápido a un programa de Spark se explica con este modelo: cuántas tareas hay y cuántos datos viajan por la red.",
        "explicar qué hace el driver y qué hacen los executors, distinguir transformación de acción, contar tareas y reconocer un shuffle.",
        ("pila", [("Tu programa", "describe el cálculo"), ("Driver", "lo planea y lo reparte"),
                  ("Executors", "calculan cada parte"), ("Resultado", "vuelve a tu programa")], {"flechas": True, "resaltar": (1,)}),
        "El diagrama resume la guía: tu programa describe un cálculo, una pieza llamada driver lo planea y lo reparte, otras "
        "piezas llamadas executors lo calculan por partes y el resultado vuelve a tu programa. Cada parte de la guía explica uno "
        "de esos pasos.",
        prerreq="Prerrequisito: guía A1 · Arquitectura de datos (clúster y Spark).")
    g.necesitas("Tres ideas de la guía A1 y del curso py301", [
        ("A1 · Clúster", "Varias computadoras que se reparten el trabajo; mover datos por la red entre ellas es lento."),
        ("A1 · Spark", "Un motor de cómputo distribuido: transforma datos, no los guarda."),
        ("py301 · Funciones", "Pasar una función como argumento, por ejemplo una función lambda que se aplica a cada elemento."),
    ], "Esta guía usa tres ideas previas. De la guía A1: qué es un clúster y qué es Spark. Del curso py301: que una función se "
       "puede pasar como argumento a otra, como cuando se aplica una función lambda a cada elemento de una colección.")
    g.temas("Cinco partes, de las piezas al linaje", [
        ("Las piezas de una aplicación", "driver, gestor del clúster, executors y modo local"),
        ("El punto de entrada", "SparkSession y SparkContext"),
        ("Los datos repartidos", "partición y RDD"),
        ("Cuándo se calcula", "transformación, acción, evaluación perezosa; trabajo, etapa y tarea"),
        ("Cuando los datos viajan", "shuffle y linaje"),
    ], "La guía tiene cinco partes y un repaso. Van de las piezas físicas de una aplicación a la forma en que Spark recuerda "
       "cómo se calculó cada dato.")

    g.parte(1, "Las piezas de una aplicación", "Quién coordina, quién reparte recursos y quién calcula.",
            "La primera parte presenta las piezas de una aplicación Spark.")
    g.concepto("Parte 1 · Aplicación y driver", "Una aplicación Spark y su driver", "El proceso que coordina",
               "Una aplicación Spark es un programa que usa Spark, como cada notebook del curso. Su driver es el proceso que ejecuta el programa principal, lo divide en partes pequeñas y coordina su ejecución.",
               "El driver decide cómo se reparte el cálculo: si algo sale mal en la coordinación, todo el trabajo se detiene.",
               "El driver no debe recibir datos grandes: traer todo a tu programa puede agotar su memoria.",
               ("pila", [("Tu programa", "un notebook"), ("Driver", "lo ejecuta y lo divide"),
                         ("Partes pequeñas del trabajo", "que otras piezas calculan")], {"resaltar": (1,), "flechas": True}),
               "Una aplicación Spark es cualquier programa que usa Spark. El driver, o controlador, es el proceso que ejecuta el "
               "programa principal: divide el trabajo en partes pequeñas y coordina su ejecución. Spark está escrito en Scala y se "
               "ejecuta en la máquina virtual de Java, por eso tu programa de Python se comunica con él a través de un puente.",
               define=["aplicación Spark", "driver"])
    g.concepto("Parte 1 · Gestor y executors", "Gestor del clúster, nodos trabajadores y executors", "Quién reparte recursos y quién calcula",
               "El gestor del clúster asigna memoria y CPU. Un nodo trabajador es cada computadora que aporta recursos. Un executor es un proceso en un nodo trabajador que calcula y guarda datos en memoria.",
               "Separar coordinación y cálculo permite agregar nodos trabajadores sin cambiar el programa.",
               "En Spark 4 los gestores disponibles son el independiente (standalone), YARN y Kubernetes; el curso no usa ninguno de ellos.",
               ("flujo", [("Driver", "pide recursos"), ("Gestor", "arranca executors"), ("Executors", "reciben el trabajo")], {"resaltar": (2,)}),
               "La secuencia es: el driver pide recursos al gestor del clúster, el gestor arranca executors en los nodos trabajadores "
               "y el driver les envía el trabajo directamente. Un executor también puede guardar datos en memoria, lo que se llama "
               "caché. En Spark 4 los gestores disponibles son el independiente, YARN y Kubernetes.",
               define=["gestor del clúster", "nodo trabajador", "executor"])
    g.concepto("Parte 1 · Modo local", "El modo local: un clúster dentro de tu equipo", "Así corre el curso",
               "Un modo en el que el driver y los executors son hilos de un mismo proceso en tu equipo. Cada núcleo de CPU calcula una parte a la vez.",
               "Permite aprender y probar el mismo modelo de ejecución sin un clúster real: el código es el mismo.",
               "En modo local no hay red entre nodos, así que algunos costos, como mover datos, se ven mucho más pequeños que en un clúster.",
               ("rejilla", [("Un proceso", "en tu equipo"), ("Driver", "un hilo"), ("Núcleo 1", "una parte a la vez"),
                            ("Núcleo 2", "una parte a la vez")], {"resaltar": (0,)}),
               "En el curso se usa el modo local. El gestor del clúster aparece con el valor local con asterisco, que significa tantos "
               "hilos como núcleos tenga el equipo. En la interfaz web, la pestaña de executors muestra uno solo: el driver.",
               define=["modo local"])

    g.parte(2, "El punto de entrada", "La SparkSession y el SparkContext.",
            "La segunda parte presenta el objeto con el que tu programa habla con Spark.")
    g.concepto("Parte 2 · SparkSession", "La SparkSession: el punto de entrada", "Con ella se leen datos, se ejecuta SQL y se configura el motor",
               "El objeto con el que una aplicación usa Spark: lee datos, ejecuta consultas en SQL (el lenguaje estándar para consultar tablas, guía A6) y configura el motor.",
               "Vive en el driver y envuelve al SparkContext, la conexión con el gestor del clúster. Crearla arranca la aplicación y detenerla libera sus recursos.",
               "Pedirla otra vez devuelve la misma SparkSession. Puede haber varias SparkSession con su propia configuración, pero un solo SparkContext.",
               ("pila", [("SparkSession", "leer, SQL, configuración"), ("SparkContext", "conexión con el gestor del clúster"),
                         ("Driver", "donde viven ambos")], {"resaltar": (0,)}),
               "La SparkSession es el punto de entrada: con ella se leen datos, se ejecuta SQL y se configura el motor. Por convención "
               "se guarda en la variable spark. Vive en el driver y envuelve al SparkContext. Una aplicación tiene un solo "
               "SparkContext, pero puede crear varias SparkSession que lo comparten y tienen su propia configuración de SQL.",
               define=["SparkSession", "SparkContext", "SQL"])

    g.parte(3, "Los datos repartidos", "Particiones y la colección más básica de Spark.",
            "La tercera parte explica cómo se reparten los datos para que varias piezas los procesen a la vez.")
    g.concepto("Parte 3 · Partición", "Una partición: una porción de los datos", "La unidad que se reparte",
               "Una porción de los datos de una colección. Cada partición se procesa por separado y puede estar en un nodo distinto.",
               "Más particiones permiten más trabajo en paralelo, hasta el número de núcleos disponibles.",
               "La palabra partición tiene otros dos usos en el curso (guías A3 y A5); aquí siempre es una porción de datos en memoria.",
               ("rejilla", [("Partición 0", "1, 2, 3"), ("Partición 1", "4, 5, 6"), ("Partición 2", "7, 8, 9"),
                            ("Partición 3", "10, 11, 12")], {"cols": 2}),
               "Una partición es una porción de los datos. Cuando no se le pide otra cosa, Spark usa un paralelismo por omisión que "
               "en modo local es igual al número de núcleos. La palabra partición se usará con otros dos significados en el curso, "
               "en las guías A3 y A5. Conviene no confundirlos.",
               define=["partición"])
    g.concepto("Parte 3 · RDD", "El RDD: la colección distribuida más básica", "Resilient Distributed Dataset",
               "Una colección de elementos repartida en particiones, inmutable y sin columnas ni tipos.",
               "Los DataFrames, la herramienta principal del curso, se ejecutan sobre el mismo modelo de particiones: entender el RDD explica lo que pasa por debajo.",
               "Casi siempre se prefieren los DataFrames: Spark conoce sus columnas y tipos y puede optimizar el cálculo, lo que un RDD no permite.",
               ("rejilla", [("Distribuido", "repartido en particiones"), ("Resiliente", "se reconstruye si se pierde"),
                            ("Inmutable", "cada operación crea uno nuevo"), ("Sin esquema", "cualquier objeto de Python")]),
               "Un RDD es la colección de datos más básica de Spark. Es distribuido, porque se reparte en particiones; resiliente, "
               "porque se puede reconstruir si se pierde una partición; inmutable, porque nunca se modifica; y sin esquema, porque "
               "Spark no conoce columnas ni tipos. Un DataFrame, en cambio, es una tabla distribuida con columnas y tipos; se estudia "
               "a partir del notebook 05.",
               define=["RDD", "DataFrame"])

    g.parte(4, "Cuándo se calcula", "Describir no es ejecutar.",
            "La cuarta parte explica la diferencia entre describir un cálculo y ejecutarlo, y cómo se divide el trabajo.")
    g.concepto("Parte 4 · Transformación y acción", "Transformaciones y acciones", "Describir un cálculo o pedir su resultado",
               "Una transformación describe un cálculo y devuelve una colección nueva, sin ejecutarlo (filtrar, aplicar una función). Una acción calcula un resultado y lo entrega a tu programa (contar, tomar los primeros).",
               "Solo las acciones ponen a trabajar al clúster: saber cuál es cuál dice cuándo se gasta tiempo.",
               "Traer todos los elementos al programa es una acción peligrosa con datos grandes: todo llega a la memoria del driver.",
               ("dos", ("Transformación", ["Describe un cálculo", "Devuelve una colección nueva", "No ejecuta nada"]),
                       ("Acción", ["Pide un resultado", "Lo entrega a Python", "Dispara el trabajo"])),
               "Una transformación describe un cálculo: filtrar, aplicar una función a cada elemento, quitar repetidos. Devuelve una "
               "colección nueva sin calcular nada. Una acción pide un resultado: contar, tomar el primero, tomar los primeros n o "
               "traerlos todos. Las acciones son las que disparan el trabajo.",
               define=["transformación", "acción"])
    g.concepto("Parte 4 · Evaluación perezosa", "Spark es perezoso", "Las transformaciones esperan a una acción",
               "Las transformaciones no se ejecutan hasta que una acción necesita su resultado. A esto se le llama evaluación perezosa.",
               "Spark conoce todas las operaciones antes de ejecutarlas y puede planear el trabajo completo.",
               "Un error dentro de una transformación no aparece al escribirla, sino en la acción: el aviso llega tarde y lejos de su causa.",
               ("flujo", [("Filtrar", "se anota"), ("Multiplicar", "se anota"), ("Contar", "acción: ahora sí")], {"resaltar": (2,)}),
               "La evaluación perezosa tiene una ventaja y una consecuencia. La ventaja: Spark ve todo el cálculo antes de hacerlo y lo "
               "puede planear. La consecuencia: un error de una transformación, como una división entre cero, aparece hasta que una "
               "acción obliga a calcular. En el notebook 04 la traza dice que el trabajo se abortó y el error original aparece más abajo. "
               "Hay una excepción: ordenar necesita muestrear los datos y lanza trabajos pequeños antes de la acción.",
               define=["evaluación perezosa"])
    g.concepto("Parte 4 · Trabajo, etapa y tarea", "Trabajo, etapa y tarea", "Cómo se divide un cálculo",
               "Cada acción crea un trabajo (job). Cada trabajo se divide en etapas (stages) y cada etapa en tareas (tasks), una por partición.",
               "La tarea es la unidad que ejecuta un núcleo: contar tareas dice cuánto paralelismo hay.",
               "Pocas particiones dejan núcleos sin trabajo; demasiadas particiones diminutas desperdician tiempo en coordinar.",
               ("pila", [("Trabajo", "uno por acción"), ("Etapas", "partes del trabajo"), ("Tareas", "una por partición en cada etapa")],
                {"flechas": True, "resaltar": (2,)}),
               "Cuando una acción pide un resultado, Spark crea un trabajo. El trabajo se divide en etapas y cada etapa en tareas, una "
               "por cada partición de los datos. La interfaz web, en el puerto 4040, muestra los trabajos en la pestaña Jobs y las "
               "etapas con sus tareas en la pestaña Stages.",
               define=["trabajo", "etapa", "tarea"])
    g.formula("Parte 4 · Fórmula", "¿Cuántas tareas tiene una etapa?", "Una tarea por partición",
              "tareas de una etapa = particiones",
              [("tareas de una etapa", "cuántas unidades de trabajo lanza Spark en esa etapa; cada una la ejecuta un núcleo."),
               ("particiones", "en cuántas porciones están repartidos los datos que procesa esa etapa.")],
              ["En el notebook 03 se cuentan 1 000 000 de números repartidos en 4 particiones.",
               "Particiones = 4.",
               "Tareas de la etapa = 4.",
               "La pestaña Stages de la interfaz web muestra esa etapa con 4 tareas."],
              "Si hay más tareas que núcleos, las tareas esperan turno: en modo local cada núcleo ejecuta una tarea a la vez.",
              "La fórmula es la más simple del curso y la más útil: cada etapa lanza una tarea por partición. En el notebook 03 se "
              "reparten un millón de números en 4 particiones y la etapa que lee las 4 particiones tiene 4 tareas. Después de mover los datos entre particiones, la etapa siguiente tiene sus propias particiones. Si el equipo tiene 8 núcleos, 4 "
              "quedan sin trabajo; si tuviera 2, cada núcleo ejecutaría 2 tareas, una después de otra.")

    g.parte(5, "Cuando los datos viajan", "El shuffle y el linaje.",
            "La última parte trata la operación más costosa de Spark y la receta que le permite recuperarse de fallos.")
    g.concepto("Parte 5 · Shuffle", "El shuffle: juntar los datos que comparten una clave", "La operación más costosa de Spark",
               "Algunas transformaciones trabajan cada partición por separado. Otras necesitan juntar en la misma partición los datos con la misma clave y los envían por la red: eso es un shuffle.",
               "Mover datos es lo más caro en un clúster: reducir los shuffle es la forma más directa de acelerar un programa.",
               "Sumar por grupo, ordenar y unir tablas suelen provocar un shuffle aunque el código no lo diga.",
               ("flujo", [("2 particiones", "té 3, café 5 | té 2, pan 4, café 1"), ("Shuffle", "junta cada producto"), ("Totales", "té 5 · café 6 · pan 4")],
                {"resaltar": (1,)}),
               "Filtrar o aplicar una función a cada elemento se hace en cada partición por separado. Sumar por producto, en cambio, "
               "necesita que todas las filas de un mismo producto queden juntas, así que Spark las envía por la red entre los nodos. "
               "Ese movimiento es el shuffle. En el notebook 04, cinco ventas de té, café y pan en 2 particiones se suman por producto: "
               "té 5, café 6 y pan 4. El shuffle también marca dónde termina una etapa y empieza la siguiente: con el rastreador de estado, el notebook 04 "
               "cuenta 1 etapa en el trabajo que recoge las ventas sin shuffle y 2 etapas en el que recoge el resultado de sumar por producto.",
               define=["shuffle"], ejemplo="Cinco ventas en 2 particiones; sumar por producto obliga a juntar las de té, café y pan.")
    g.concepto("Parte 5 · Linaje", "El linaje: la receta de cada colección", "Cómo se recupera Spark de un fallo",
               "La lista de transformaciones que produjo una colección. Spark la usa para reconstruir solo las particiones perdidas.",
               "Es lo que hace resiliente a un RDD: si un proceso falla, Spark recalcula la parte perdida sin repetir todo.",
               "Un linaje muy largo hace costosa la reconstrucción; en el linaje impreso, la sangría marca dónde hubo un shuffle.",
               ("pila", [("Líneas de texto", "origen"), ("Separar en palabras", "transformación"), ("Sumar por palabra", "shuffle"),
                         ("Ordenar por conteo", "transformación")], {"flechas": True, "resaltar": (2,)}),
               "El linaje es la receta de una colección: de dónde salió y qué transformaciones se le aplicaron. El conteo de palabras "
               "del notebook 04 tiene un linaje con separar en palabras, contar uno por palabra, sumar por palabra y ordenar. Al "
               "imprimirlo, la sangría marca el punto donde hubo un shuffle.",
               define=["linaje"])
    g.errores("Cuatro confusiones frecuentes", [
        ("Transformación", "pensar que una línea que filtra ya calculó algo.", "recordar que nada se calcula hasta una acción."),
        ("Errores tardíos", "buscar el error en la acción que falló.", "revisar las transformaciones anteriores: ahí suele estar la causa."),
        ("Particiones", "confundir particiones en memoria con carpetas en disco.", "llamar a cada cosa por su nombre: partición en memoria o carpeta en disco."),
        ("Traer todo", "pedir todos los elementos de una colección grande.", "pedir pocos elementos o un resultado agregado."),
    ], "Cuatro errores comunes al empezar con Spark. El segundo es el más desconcertante: la línea que falla no es la que tiene el "
       "error, sino la acción que obligó a calcular.")
    g.repaso("Lo que conviene llevarse", [
        "El driver coordina, el gestor del clúster asigna recursos y los executors calculan; en el curso todo corre en modo local.",
        "La SparkSession es el punto de entrada; vive en el driver y envuelve al SparkContext.",
        "Los datos se reparten en particiones; un RDD es la colección más básica, sin columnas ni tipos.",
        "Las transformaciones describen y las acciones ejecutan; cada acción crea un trabajo con etapas y una tarea por partición.",
        "El shuffle mueve datos por la red y es lo más caro; el linaje permite reconstruir lo perdido.",
    ], "Cinco ideas para llevarse. La cuarta es la base de todo lo que sigue en el curso.")
    g.resumen("Cada pieza y lo que hace", [
        ["Concepto", "Qué es", "Dónde lo ves"],
        ["Driver", "Proceso que coordina y reparte el trabajo", "Notebook 02; vive la SparkSession"],
        ["Gestor del clúster", "Asigna memoria y CPU", "Valor local con asterisco en modo local"],
        ["Executor", "Proceso que calcula y guarda caché", "Pestaña Executors de la interfaz web"],
        ["SparkSession", "Punto de entrada de la aplicación", "Variable spark en cada notebook"],
        ["Partición", "Porción de los datos", "Número de particiones de un RDD"],
        ["Transformación / acción", "Describe / pide un resultado", "Filtrar / contar"],
        ["Trabajo, etapa, tarea", "Acción → etapas → una tarea por partición", "Pestañas Jobs y Stages"],
        ["Shuffle", "Envío de datos por clave entre particiones", "Sumar por clave en el notebook 04"],
        ["Linaje", "Receta de transformaciones", "Linaje impreso del conteo de palabras"],
    ], "Tabla para llevarse con cada pieza del modelo de ejecución y dónde se observa en los notebooks.", anchos=[3.0, 4.6, 4.23])
    g.explicalo([
        "¿Por qué un error de una transformación aparece hasta la acción?",
        "Si los datos están en 6 particiones, ¿cuántas tareas tiene la etapa que los procesa?",
        "¿Por qué sumar por clave provoca un shuffle y filtrar no?",
        "¿Qué diferencia hay entre una SparkSession y el SparkContext?",
    ], [
        "puedes dibujar el driver, el gestor y los executors y decir qué hace cada uno;",
        "clasificas una operación como transformación o acción sin dudar;",
        "calculas las tareas de una etapa a partir de sus particiones;",
        "señalas en un cálculo dónde ocurre el shuffle.",
    ], "Comprueba lo que entendiste antes de pasar a los notebooks. Responde las preguntas de la izquierda sin mirar la guía.")
    g.practica([
        "Driver, gestor del clúster, executors y modo local.",
        "SparkSession y SparkContext.",
        "Particiones, transformaciones, acciones y evaluación perezosa.",
        "Trabajo, etapa y tarea; shuffle y linaje.",
    ], NB, "Siguiente guía: A3 · Formatos de archivo y almacenamiento.",
        "Resumen: el driver planea, los executors calculan, cada acción crea un trabajo y cada etapa lanza una tarea por "
        "partición. Practica con los ejercicios de los notebooks 02, 03 y 04: la ficha de la aplicación, el conteo de trabajos "
        "y el conteo de palabras.")
    return g
