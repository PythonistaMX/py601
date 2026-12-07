"""A5 · Agregar y combinar sin perder filas (notebooks 08, 09, 13 y 14)."""
from auto import Guia

NB = [("08", "08_agregaciones_y_ventanas.ipynb", "productos con mayor venta, ranking por región"),
      ("09", "09_uniones_de_dataframes.ipynb", "ventas con nombre, catálogo con llaves repetidas"),
      ("13", "13_joins_en_sql.ipynb", "las mismas uniones en SQL; ON frente a WHERE"),
      ("14", "14_cte_valores_y_conjuntos.ipynb", "conciliar dos periodos con conjuntos")]


def construir():
    g = Guia(5, "Agregar y combinar sin perder filas", "py601_A05_agregar_y_combinar_sin_perder_filas_v1.pptx")
    g.portada("Agregar y combinar sin perder filas",
              "Guía para estudiar por tu cuenta: resumir, ordenar dentro de grupos y unir tablas sin inflar ni perder datos",
              "Esta guía explica cómo resumir datos, cómo calcular por grupo sin perder filas y cómo combinar tablas sin que las "
              "cuentas cambien sin aviso. Acompaña a los notebooks 08, 09, 13 y 14.")
    g.introduccion(
        "¿Cuántas filas debería tener el resultado?",
        "agregaciones y granularidad, funciones de ventana, uniones entre hechos y dimensiones, el costo de unir y las operaciones de conjuntos.",
        "resumir y unir son las operaciones que más cambian el número de filas: si no sabes cuántas esperar, no puedes detectar un error.",
        "elegir la granularidad de un resumen, usar una ventana en lugar de agrupar y unir, predecir las filas de una unión y explicar shuffle frente a broadcast.",
        ("rejilla", [("Agregar", "menos filas: una por grupo"), ("Ventana", "las mismas filas, con un valor más"),
                     ("Unir", "depende de las llaves"), ("Conjuntos", "filas de dos consultas")], {"resaltar": (2,)}),
        "La pregunta de la guía es cuántas filas debería tener el resultado. Agregar reduce las filas a una por grupo. Una "
        "ventana conserva las filas y les agrega un valor. Unir puede conservar, perder o multiplicar filas según las llaves. "
        "Las operaciones de conjuntos combinan las filas de dos consultas.",
        prerreq="Prerrequisito: guías A2 a A4 (shuffle, DataFrame, NULL, duplicados).")
    g.necesitas("Tres ideas de las guías anteriores", [
        ("A2 · Shuffle", "Juntar por la red las filas que comparten una clave; es lo más caro de Spark."),
        ("A4 · NULL", "Un valor ausente; una comparación con NULL es desconocida, no verdadera ni falsa."),
        ("A4 · Duplicados", "Al eliminar duplicados por clave, Spark conserva una fila cualquiera."),
    ], "Esta guía se apoya en tres ideas de las guías A2 y A4. El shuffle reaparece al agrupar y al unir; NULL reaparece en "
       "las uniones; y los duplicados por clave se resuelven aquí con funciones de ventana.")
    g.temas("Cuatro partes, del resumen a la combinación", [
        ("Agregar", "agrupar, filtrar antes y después, granularidad"),
        ("Funciones de ventana", "un valor por fila sin colapsar el grupo"),
        ("Unir tablas", "hechos y dimensiones, tipos de unión, cardinalidad, producto cartesiano"),
        ("Costo y conjuntos", "shuffle frente a broadcast; unión, intersección y diferencia"),
    ], "La guía tiene cuatro partes y un repaso. Cada parte termina con una pregunta: cuántas filas debería tener el resultado.")

    g.parte(1, "Agregar", "Resumir muchas filas en una por grupo.",
            "La primera parte trata el resumen de datos: agrupar y calcular.")
    g.concepto("Parte 1 · Agregación", "Agregar: una fila por grupo", "Agrupar y calcular",
               "Una agregación resume muchas filas en un valor: suma, promedio, conteo, máximo. Al agrupar por una columna se obtiene una fila por cada valor de esa columna.",
               "Es la forma de pasar de eventos sueltos a respuestas: el total por región, el promedio por producto.",
               "Agrupar provoca un shuffle: las filas de cada grupo deben quedar juntas.",
               ("flujo", [("10 ventas", "con región"), ("Agrupar por región", "shuffle"), ("3 filas", "una por región")], {"resaltar": (1,)}),
               "Una agregación resume. Sobre todo el DataFrame da una sola fila; al agrupar por una columna da una fila por grupo. "
               "Para juntar las filas de cada grupo, Spark hace un shuffle. En el notebook 08 se agrupan ventas ficticias por "
               "región y por producto.",
               define=["agregación"])
    g.concepto("Parte 1 · Antes y después", "Filtrar antes y después de agrupar", "Filtrar filas o filtrar grupos",
               "Filtrar antes de agrupar descarta filas; filtrar después descarta grupos según su resultado agregado.",
               "Son preguntas distintas: «ventas mayores de 100 por región» no es lo mismo que «regiones cuyo total supera 500».",
               "Una agregación condicional cuenta o suma solo las filas que cumplen una condición, dentro del mismo grupo, sin filtrar antes.",
               ("dos", ("Antes de agrupar", ["Descarta filas", "Cambia lo que se suma", "Equivale a WHERE en SQL"]),
                       ("Después de agrupar", ["Descarta grupos", "Usa el resultado agregado", "Equivale a HAVING en SQL"])),
               "La guía A6 retoma esta diferencia en SQL, donde se llaman WHERE y HAVING. Una agregación condicional resuelve las dos "
               "cosas a la vez: en el notebook 08, por producto, cuenta las ventas de 100 o más y suma solo las de la región Norte.")
    g.concepto("Parte 1 · Granularidad", "Granularidad: qué representa cada fila", "El error de promediar promedios",
               "La granularidad de un resultado es qué representa cada una de sus filas: una venta, una región, una región por mes.",
               "Cada pregunta tiene su granularidad: mezclarlas produce números que parecen correctos y no lo son.",
               "El promedio de los promedios por región no es el promedio de todas las ventas, porque las regiones tienen distinto número de ventas.",
               ("barras", [("Promedio de todas las ventas", 114.23), ("Promedio de promedios", 113.58)]),
               "Granularidad es la respuesta a «¿qué es una fila?». En el notebook 08, con las ventas que tienen importe, el promedio "
               "de todas es 114.23 y el promedio de los promedios por región es 113.58. La diferencia es pequeña aquí, pero puede ser "
               "enorme cuando un grupo tiene muchas más filas que otro.",
               define=["granularidad"], ejemplo="114.23 frente a 113.58: dos preguntas distintas, dos respuestas distintas.")

    g.parte(2, "Funciones de ventana", "Calcular por grupo sin perder las filas.",
            "La segunda parte resuelve un problema que agrupar no resuelve: ver cada fila junto con un dato de su grupo.")
    g.concepto("Parte 2 · Ventana", "Una función de ventana conserva las filas", "Un valor por fila, calculado sobre su grupo",
               "Una función que calcula un valor por cada fila usando las filas de su grupo. La ventana se define con particiones de ventana (grupos) y, si hace falta, un orden.",
               "Permite mostrar cada venta junto con el total de su región en un solo paso, sin agrupar y luego unir.",
               "Las particiones de ventana son grupos de filas, no las particiones de Spark de la guía A2.",
               ("dos", ("Agrupar", ["Una fila por región", "Se pierden las ventas"]),
                       ("Ventana", ["Cada venta conserva su fila", "Se agrega el total de su región"])),
               "Cualquier función de agregación se vuelve función de ventana al aplicarla sobre una ventana: entonces calcula un valor "
               "por fila en lugar de colapsar el grupo. La ventana divide las filas en grupos independientes y, si se le da un orden, "
               "lo usa para posiciones y acumulados.",
               define=["función de ventana", "partición de ventana"])
    g.formula("Parte 2 · Fórmula", "Porcentaje de cada venta en su región", "Una ventana da el total del grupo en cada fila",
              "porcentaje = (importe ÷ total de la región) × 100",
              [("porcentaje", "qué parte del total de su región representa la venta."),
               ("importe", "el importe de esa venta."),
               ("total de la región", "la suma de los importes de todas las ventas de la misma región; la calcula la ventana."),
               ("× 100", "convierte la proporción en porcentaje.")],
              ["Notebook 08, venta 11 de la región Este:",
               "importe = 150",
               "total de la región Este = 370",
               "150 ÷ 370 × 100 = 40.54… ≈ 40.5 %",
               "Las otras ventas de Este: 27.0, 27.0 y 5.4."],
              "Los porcentajes de una región suman 100, o casi (aquí 99.9, por redondeo): es una buena comprobación.",
              "La ventana pone en cada fila el total de su región; después basta dividir. En el notebook 08, la venta 11 de la región "
              "Este tiene importe 150, el total de Este es 370 y su porcentaje es 40.5. Las cuatro ventas de Este suman 100, o casi (aquí 99.9, por redondeo).")
    g.concepto("Parte 2 · Posiciones", "Posiciones con empates", "Tres formas de numerar",
               "Con una ventana ordenada se numeran las filas de cada grupo. Las tres funciones difieren en cómo tratan los empates.",
               "Elegir la más reciente de cada clave, o los dos mejores de cada región, es numerar y filtrar: así se resuelven los duplicados por clave de la guía A4.",
               "Con empates, una numeración consecutiva rompe el empate de forma arbitraria si el orden no lo decide.",
               ("tabla", [["Importe", "Consecutiva", "Con saltos", "Sin saltos"], ["150", "1", "1", "1"], ["100", "2", "2", "2"],
                          ["100", "3", "2", "2"], ["20", "4", "4", "3"]], {"anchos": [1.3, 1.4, 1.35, 1.4], "tam": 13, "alto_fila": 0.65}),
               "En el notebook 08, las ventas de la región Este ordenadas por importe tienen un empate en 100. La numeración "
               "consecutiva (row_number) da 2 y 3; la de saltos (rank) da 2 y 2 y salta al 4; la sin saltos (dense_rank) da 2, 2 y 3. "
               "Con una ventana ordenada también se toman valores anteriores o siguientes y se calculan acumulados.",
               ejemplo="Región Este: 150, 100, 100, 20.")

    g.parte(3, "Unir tablas", "Hechos, dimensiones y llaves.",
            "La tercera parte combina tablas: la operación que más fácilmente cambia el número de filas.")
    g.concepto("Parte 3 · Hechos y dimensiones", "Tablas de hechos y de dimensiones", "Eventos y entidades",
               "Una tabla de hechos registra eventos, uno por fila: una venta, una lectura. Una tabla de dimensiones describe las entidades que participan: productos, vendedores.",
               "Separar hechos y dimensiones evita repetir el nombre y el precio del producto en cada venta.",
               "Los hechos son largos y crecen; las dimensiones son cortas y cambian poco. Esa diferencia de tamaño importa al unir.",
               ("flujo", [("Ventas", "hechos: una por fila"), ("Llave", "id del producto"), ("Productos", "dimensión")], {"resaltar": (1,)}),
               "Cada hecho apunta a su dimensión con una llave: una columna que identifica a la entidad, como el identificador del "
               "producto. Una unión combina dos tablas emparejando las filas que tienen el mismo valor en la llave.",
               define=["hechos", "dimensiones", "llave", "unión"])
    g.concepto("Parte 3 · Tipos de unión", "Qué hace cada unión con las filas sin pareja", "Interna, izquierda, derecha, completa",
               "Los tipos de unión se distinguen por lo que hacen con las filas que no tienen pareja en el otro lado.",
               "Elegir el tipo es decidir qué filas pueden perderse: una unión interna descarta en silencio las ventas sin producto.",
               "NULL no empareja con NULL: una llave ausente nunca encuentra pareja.",
               ("tabla", [["Unión", "Resultado"], ["Interna", "Solo filas con pareja en ambos lados"],
                          ["Izquierda", "Todas las de la izquierda; NULL si no hay pareja"],
                          ["Derecha", "Todas las de la derecha; NULL si no hay pareja"], ["Completa", "Todas las filas de ambos lados"]],
                {"anchos": [1.5, 3.95], "tam": 13, "alto_fila": 0.65}),
               "La unión interna es la de omisión y solo conserva filas con pareja. Las uniones izquierda, derecha y completa conservan "
               "las filas sin pareja y rellenan con NULL las columnas del otro lado. El notebook 13 escribe las mismas uniones en SQL, "
               "un lenguaje para consultar tablas que la guía A6 estudia.")
    g.concepto("Parte 3 · Semi y anti", "Uniones que filtran: semi y anti", "Un control de calidad con uniones",
               "La unión semi conserva las filas de la izquierda que sí tienen pareja; la anti, las que no. Ninguna trae columnas de la derecha.",
               "La unión anti responde preguntas de calidad: ¿qué ventas apuntan a un producto que no existe en el catálogo?",
               "Una unión izquierda con filtro de NULL da lo mismo que una anti, pero es más larga de escribir y de leer.",
               ("dos", ("Semi", ["Filas con pareja", "Solo columnas de la izquierda"]), ("Anti", ["Filas sin pareja", "Solo columnas de la izquierda"])),
               "Las uniones semi y anti filtran por existencia. La anti es una herramienta de calidad: encuentra hechos huérfanos o "
               "dimensiones sin uso, como vendedores sin ventas. La guía A7 usa una unión izquierda para comprobar que cada producto "
               "está en el catálogo.",
               define=["semi", "anti"])
    g.concepto("Parte 3 · Cardinalidad", "Cardinalidad: cuando la unión multiplica", "Cuántas filas de un lado corresponden a cada fila del otro",
               "La cardinalidad de una unión dice cuántas filas de un lado corresponden a cada fila del otro: uno a uno, uno a muchos o muchos a muchos.",
               "De uno a muchos (un producto, muchas ventas) el número de ventas no cambia. Si la dimensión repite la llave, cada venta se empareja con cada copia.",
               "Las filas se multiplican e inflan los totales sin ningún aviso.",
               ("flujo", [("10 ventas", "4 del producto 1"), ("Catálogo", "producto 1 repetido"), ("14 filas", "4 ventas de más")],
                {"resaltar": (2,)}),
               "El notebook 09 define la cardinalidad y muestra el caso: una unión de uno a muchos y una "
               "dimensión con la llave repetida. Al repetir el producto 1 en el catálogo, las 10 ventas se vuelven 14 filas. Se "
               "detecta contando filas por llave en la dimensión y se corrige quitando los repetidos antes de unir.",
               define=["cardinalidad"], ejemplo="El producto 1 aparece dos veces en el catálogo: 10 ventas se vuelven 14 filas.")
    g.formula("Parte 3 · Fórmula", "Filas de un producto cartesiano", "Todas las combinaciones, sin llave",
              "filas = filas del lado izquierdo × filas del lado derecho",
              [("filas", "el número de filas del resultado del producto cartesiano."),
               ("filas del lado izquierdo", "el número de filas de la primera tabla."),
               ("filas del lado derecho", "el número de filas de la segunda tabla."),
               ("×", "cada fila de un lado se combina con todas las del otro.")],
              ["Notebook 09: todas las combinaciones de producto y región.",
               "Productos = 4.",
               "Regiones = 3.",
               "4 × 3 = 12 combinaciones."],
              "Con tablas grandes el resultado explota: 1 000 000 × 1 000 son mil millones de filas.",
              "Un producto cartesiano combina cada fila de un lado con todas las del otro y no usa llave. Es útil con tablas pequeñas, "
              "por ejemplo para armar todas las combinaciones de producto y región, y peligroso con tablas grandes. El ejemplo de mil "
              "millones es ilustrativo.",
              define=["producto cartesiano"])

    g.parte(4, "Costo y conjuntos", "Cómo une Spark, y cómo combinar las filas de dos consultas.",
            "La última parte explica el costo de una unión y presenta otra forma de combinar: por filas completas.")
    g.concepto("Parte 4 · Shuffle y broadcast", "Dos estrategias para unir", "Mover ambos lados o copiar el pequeño",
               "Unir con shuffle reparte ambos lados por la llave a través de la red. Unir con broadcast envía una copia completa del lado pequeño a cada executor; el grande no se mueve.",
               "El broadcast es mucho más barato cuando una dimensión es pequeña, que es el caso más común.",
               "El lado pequeño debe caber en la memoria de cada executor. Spark lo elige solo si estima que mide menos de 10 MB.",
               ("dos", ("Con shuffle", ["Mueve ambos lados", "Funciona con cualquier tamaño", "Caro"]),
                       ("Con broadcast", ["Copia el lado pequeño", "El grande no se mueve", "Barato si cabe en memoria"])),
               "Para unir, las filas con la misma llave deben encontrarse en la misma máquina. Con shuffle se mueven los dos lados; con "
               "broadcast se copia el pequeño a cada executor. El umbral por omisión es 10 MB. Un DataFrame creado desde una lista de "
               "Python no tiene tamaño estimado, por eso el notebook 09 escribe los datos en Parquet antes de comparar. También se "
               "puede pedir broadcast de forma explícita, en la API o con una pista en SQL.",
               define=["broadcast"])
    g.concepto("Parte 4 · Conjuntos", "Operaciones de conjuntos", "Combinar las filas completas de dos consultas",
               "Unión (todas las filas), intersección (las que están en ambas) y diferencia (las de la primera que no están en la segunda), comparando filas completas.",
               "Sirven para conciliar: ¿qué clientes compraron en un periodo y no en el otro?",
               "Las columnas se emparejan por posición, no por nombre; y aquí NULL sí se considera igual a NULL, a diferencia de una unión por llave.",
               ("tabla", [["Operación", "Resultado"], ["UNION ALL", "Todas las filas, con repeticiones"], ["UNION", "Sin repeticiones"],
                          ["INTERSECT", "En ambas, sin repeticiones"], ["EXCEPT", "En la primera y no en la segunda"]],
                {"anchos": [1.8, 3.65], "tam": 13, "alto_fila": 0.65}),
               "Las operaciones de conjuntos combinan los resultados de dos consultas fila a fila. Las dos deben tener el mismo número "
               "de columnas, de tipos compatibles. Con la palabra ALL se conservan las repeticiones: si un periodo tiene dos veces la misma "
               "compra y el otro una, la diferencia con ALL deja una. Cuando se encadenan, la intersección se evalúa antes que la unión y "
               "la diferencia; los paréntesis dejan clara la intención.",
               define=["operaciones de conjuntos"])
    g.errores("Cuatro errores comunes", [
        ("Promedios", "promediar promedios de grupos con distinto tamaño.", "calcular el promedio a la granularidad de la pregunta."),
        ("Agrupar y unir", "agrupar y volver a unir para ver cada fila con su total.", "usar una función de ventana."),
        ("Llaves repetidas", "unir con una dimensión que repite la llave.", "contar filas por llave antes de unir; quitar repetidos."),
        ("Unión interna", "perder en silencio los hechos sin pareja.", "contar filas antes y después; usar anti para ver los huérfanos."),
    ], "Cuatro errores frecuentes. Todos se detectan con la misma costumbre: contar filas antes y después de cada paso.")
    g.repaso("Lo que conviene llevarse", [
        "Agregar da una fila por grupo; filtrar antes descarta filas y filtrar después descarta grupos.",
        "Cada pregunta tiene su granularidad: el promedio de promedios no es el promedio global.",
        "Una función de ventana calcula un valor por fila sobre su grupo, sin perder filas.",
        "Una unión empareja por llave; su tipo decide qué filas sin pareja se conservan; una llave repetida multiplica las filas.",
        "Broadcast copia el lado pequeño y evita el shuffle; las operaciones de conjuntos comparan filas completas.",
    ], "Cinco ideas para llevarse de esta guía.")
    g.resumen("Cuántas filas esperar de cada operación", [
        ["Operación", "Filas del resultado", "Ejemplo del curso"],
        ["Agregar por grupo", "Una por grupo", "Total por región"],
        ["Función de ventana", "Las mismas filas", "Cada venta con el total de su región"],
        ["Unión interna", "Solo las que tienen pareja", "Ventas con producto conocido"],
        ["Unión izquierda", "Todas las de la izquierda (si la llave no se repite)", "Todas las ventas"],
        ["Semi / anti", "Filas de la izquierda con / sin pareja", "Vendedores sin ventas"],
        ["Dimensión con llave repetida", "Se multiplican", "10 ventas → 14 filas"],
        ["Producto cartesiano", "Izquierda × derecha", "4 × 3 = 12"],
        ["Conjuntos", "Según la operación", "Clientes de un periodo y no del otro"],
    ], "Tabla para llevarse: cuántas filas esperar de cada operación. Es la comprobación más rápida de una agregación o una unión.",
        anchos=[3.2, 4.6, 4.03])
    g.explicalo([
        "¿Por qué el promedio de los promedios puede engañar?",
        "¿Cuándo conviene una función de ventana en lugar de agrupar?",
        "¿Por qué una dimensión con la llave repetida infla los totales?",
        "¿Por qué el broadcast evita mover la tabla grande?",
    ], [
        "predices cuántas filas tendrá el resultado antes de ejecutar;",
        "calculas un porcentaje por grupo con una ventana;",
        "detectas y corriges una llave repetida antes de unir;",
        "eliges el tipo de unión según qué filas pueden perderse.",
    ], "Comprueba lo que entendiste antes de pasar a los notebooks 08, 09, 13 y 14.")
    g.practica([
        "Agregar, filtrar antes y después, granularidad.",
        "Funciones de ventana: totales, posiciones y acumulados.",
        "Hechos, dimensiones, tipos de unión y cardinalidad.",
        "Shuffle frente a broadcast; operaciones de conjuntos.",
    ], NB, "Siguiente guía: A6 · De la consulta al plan de ejecución.",
        "Resumen: antes de agregar o unir, pregunta cuántas filas debería tener el resultado. Practica con los ejercicios de los "
        "notebooks 08, 09, 13 y 14.")
    return g
