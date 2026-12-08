"""A4 · Esquemas, contratos y calidad de datos (notebooks 05, 07 y 10)."""
from auto import Guia

NB = [("05", "05_dataframes_y_esquemas.ipynb", "contrato de lecturas de una red de agua, catálogo de medidores"),
      ("07", "07_transformaciones_y_calidad_de_datos.ipynb", "reglas de calidad y cuarentena de registros de medidores"),
      ("10", "10_tipos_complejos_y_json.ipynb", "aplanar y agregar datos anidados")]


def construir():
    g = Guia(4, "Esquemas, contratos y calidad de datos", "py601_A04_esquemas_contratos_y_calidad_de_datos_v1.pptx")
    g.portada("Esquemas, contratos y calidad de datos",
              "Guía para estudiar por tu cuenta: acordar la forma de los datos, revisar que se cumpla y no perder ni una fila",
              "Esta guía explica cómo se acuerda la forma de los datos, cómo se revisa su calidad y cómo se rinde cuentas de cada "
              "fila. Acompaña a los notebooks 05, 07 y 10.")
    g.introduccion(
        "¿Cómo sabes que tus datos son confiables?",
        "el esquema como contrato de datos, los valores ausentes, las reglas de calidad, la cuarentena, la conciliación y los datos anidados.",
        "un reporte es tan confiable como su dato más débil: una fila rota que pasa sin aviso contamina todo lo que sigue.",
        "escribir un contrato, explicar por qué una condición con nulos no suma todas las filas, separar filas válidas e inválidas con su motivo y conciliar las cuentas.",
        ("flujo", [("Crudo", "todo como texto"), ("Convertir", "nulo si falla"), ("Reglas", "válida o no"), ("Conciliar", "cada fila cuenta")],
         {"resaltar": (2,)}),
        "El diagrama es el hilo de la segunda parte: leer todo como texto, convertir de forma controlada, aplicar reglas explícitas "
        "y comprobar que cada fila de entrada terminó en algún lugar.",
        prerreq="Prerrequisito: guías A1 a A3 (esquema, DataFrame, Parquet, filas malformadas).")
    g.necesitas("Tres ideas de las guías anteriores", [
        ("A1 · Esquema", "Qué columnas hay y de qué tipo es cada una; puede validarse al escribir o al leer."),
        ("A2 · DataFrame", "Una tabla distribuida en particiones, con columnas que tienen nombre y tipo."),
        ("A3 · Filas malformadas", "Un valor que no cabe en el tipo del esquema; el modo por omisión deja un nulo sin avisar."),
    ], "Esta guía se apoya en tres ideas de las guías A1 a A3. La tercera es el punto de partida: leer con un esquema puede "
       "esconder un dato roto detrás de un nulo.")
    g.temas("Tres partes, del contrato a los datos anidados", [
        ("El esquema como contrato", "tipos, inferencia, contrato de datos y su verificación"),
        ("Calidad de datos", "nulos y lógica de tres valores, duplicados, reglas, cuarentena y conciliación"),
        ("Datos anidados", "arreglos, estructuras, mapas, JSON y aplanar"),
    ], "La guía tiene tres partes y un repaso. La segunda es la más larga: es el corazón de una canalización de calidad.")

    g.parte(1, "El esquema como contrato", "Acordar la forma de los datos y hacerla cumplir.",
            "La primera parte convierte el esquema en un acuerdo explícito.")
    g.concepto("Parte 1 · Esquema y tipos", "El esquema de un DataFrame", "Nombre, tipo y si acepta valores ausentes",
               "La lista de columnas de un DataFrame con su nombre, su tipo de dato y su nulificabilidad: si la columna acepta valores ausentes.",
               "Con el esquema, Spark puede validar los datos y optimizar el cálculo, algo que no puede hacer con un RDD.",
               "Si no se indica un esquema, Spark lo infiere: un entero de Python se vuelve entero largo y un decimal se vuelve decimal de 38 dígitos con 18 decimales.",
               ("tabla", [["Tipo de Python", "Tipo inferido por Spark"], ["int", "entero largo (bigint)"], ["float", "doble (double)"],
                          ["str", "texto (string)"], ["date", "fecha (date)"], ["Decimal", "decimal(38, 18)"]],
                {"anchos": [2.4, 3.05], "tam": 13, "alto_fila": 0.6}),
               "El esquema describe cada columna: nombre, tipo y nulificabilidad. Cuando no se indica, Spark lo infiere de los datos con "
               "equivalencias fijas. La inferencia funciona, pero el resultado depende de los datos del día, y eso es justo lo que un "
               "contrato quiere evitar.",
               define=["nulificabilidad", "inferir"])
    g.concepto("Parte 1 · Contrato de datos", "El esquema como contrato de datos", "Un acuerdo explícito sobre la forma de una tabla",
               "El acuerdo explícito sobre qué columnas tiene una tabla, de qué tipo es cada una y cuáles pueden estar ausentes.",
               "Da un resultado predecible, detecta al entrar los datos que no cumplen y sirve como documentación de la tabla.",
               "Un contrato que nadie verifica es solo un comentario: hay que comprobarlo en cada etapa.",
               ("rejilla", [("Predecible", "el mismo esquema siempre"), ("Detecta al entrar", "no al final"),
                            ("Documenta", "dice qué es cada columna"), ("Se verifica", "en cada etapa")], {"resaltar": (3,)}),
               "Un contrato de datos es un esquema escrito a mano, con tipos precisos y las columnas obligatorias marcadas como no "
               "nulificables. En el notebook 05, el contrato de lecturas de agua define número, sector, volumen decimal, fecha, revisada y "
               "fecha de registro; solo revisada admite ausentes.",
               define=["contrato de datos"])
    g.concepto("Parte 1 · El contrato se cumple", "Spark rechaza lo que no cumple el contrato", "Al crear un DataFrame con un esquema",
               "Al crear un DataFrame con un esquema, Spark valida cada fila y rechaza con un error las que no cumplen.",
               "Es el esquema en escritura de la guía A1 en pequeño: el error aparece al entrar, cerca de su causa.",
               "Comparar dos esquemas completos solo dice sí o no, y depende del orden de las columnas; para saber qué difiere hay que revisar campo por campo.",
               ("pila", [("Tipo equivocado", "texto en una columna entera: error"), ("Ausente en columna obligatoria", "error"),
                         ("Fila que cumple", "entra al DataFrame")], {"resaltar": (2,)}),
               "El notebook 05 provoca a propósito los errores: un número de lectura escrito como texto, o un valor ausente en una "
               "columna obligatoria. También define una función que compara un esquema con el esperado y devuelve la lista de "
               "diferencias; una lista vacía significa que el contrato se cumple.")

    g.parte(2, "Calidad de datos", "Revisar, separar y rendir cuentas.",
            "La segunda parte trabaja con datos crudos llenos de problemas, como los que llegan en la vida real.")
    g.concepto("Parte 2 · Datos crudos", "Leer con contrato pierde información", "Por qué una canalización de calidad lee todo como texto",
               "Datos crudos: los que llegan de la fuente sin revisar. En el notebook 07 traen ausentes, negativos, texto donde va un número, fechas imposibles, espacios y duplicados.",
               "Si se leen con contrato, el valor original desaparece detrás de un nulo y la causa queda oculta.",
               None,
               ("flujo", [("Leer como texto", "no se pierde nada"), ("Convertir", "nulo donde falla"), ("Validar", "reglas; rechazos aparte")],
                {"resaltar": (0,)}),
               "El camino de una canalización de calidad tiene tres pasos: leer todo como texto, sin perder nada; convertir a los tipos "
               "finales de forma controlada, con una conversión tolerante que deja nulo si el valor no se puede convertir; y validar con "
               "reglas explícitas, mandando las filas inválidas a un lugar aparte, la cuarentena, con su motivo.",
               define=["datos crudos", "conversión tolerante", "cuarentena"])
    g.concepto("Parte 2 · Nulos", "Valores ausentes y lógica de tres valores", "Verdadero, falso o desconocido",
               "Un valor ausente se representa con NULL. Una comparación con NULL no es verdadera ni falsa: es desconocida.",
               "Un filtro conserva solo las filas donde la condición es verdadera: las filas con NULL quedan fuera de la condición y también de su negación.",
               "«Mayor que 0» y «no mayor que 0» no suman todas las filas si hay ausentes.",
               ("rejilla", [("Verdadero", "la fila pasa el filtro"), ("Falso", "la fila no pasa"), ("Desconocido (NULL)", "tampoco pasa")],
                {"cols": 3, "resaltar": (2,)}),
               "A esto se le llama lógica de tres valores. Para trabajar con ausentes hay condiciones para detectarlos, una función "
               "que devuelve el primer valor no ausente, y métodos para reemplazarlos o eliminar las filas que los tienen.",
               define=["NULL", "lógica de tres valores"])
    g.formula("Parte 2 · Fórmula", "Contar con tres valores", "Las filas se reparten en tres grupos, no en dos",
              "total = verdaderas + falsas + desconocidas",
              [("total", "el número de filas del DataFrame."),
               ("verdaderas", "filas donde la condición se cumple; en el ejemplo, pulsos mayores que 0."),
               ("falsas", "filas donde la condición no se cumple; pulsos negativos o cero."),
               ("desconocidas", "filas donde la condición no se puede evaluar porque el valor es NULL.")],
              ["En el notebook 07, los pulsos convertidos de 12 registros crudos:",
               "verdaderas (pulsos > 0) = 10",
               "falsas (negativa o cero) = 1",
               "desconocidas (NULL) = 1",
               "10 + 1 + 1 = 12: ahora sí cuadra."],
              "Si solo cuentas la condición y su negación, te faltan las filas con NULL: 10 + 1 = 11, no 12.",
              "La fórmula hace visible la lógica de tres valores. Con 12 registros, 10 tienen pulsos positivos, 1 tiene pulsos "
              "negativos y 1 no tiene pulsos. Si se cuenta la condición y su negación se obtienen 11, y la fila ausente desaparece "
              "de las cuentas.")
    g.concepto("Parte 2 · Duplicados", "Duplicados exactos y por clave", "Eliminar repetidos con un criterio",
               "Un duplicado exacto es una fila idéntica en todas sus columnas. Un duplicado por clave comparte la clave, pero puede diferir en otras columnas.",
               "Un registro contado dos veces infla los totales sin avisar.",
               "Al eliminar duplicados por clave, Spark conserva una fila cualquiera; para elegir con un criterio, como la más reciente, hace falta una herramienta que se estudia en la guía A5.",
               ("dos", ("Duplicado exacto", ["Todas las columnas iguales", "Se elimina sin dudar"]),
                       ("Duplicado por clave", ["Misma clave, otros valores", "Hay que decidir cuál conservar"])),
               "Eliminar duplicados exactos es seguro: las filas son idénticas. Con duplicados por clave hay que decidir cuál "
               "conservar. La guía A7 usa la regla «la fila del lote más reciente».",
               define=["duplicado"])
    g.concepto("Parte 2 · Reglas de calidad", "Una regla de calidad", "Una condición que toda fila válida cumple",
               "Una condición que una fila válida debe cumplir, escrita con un nombre: pulsos positivos, factor positivo, estado permitido, fecha válida, sector presente.",
               "Con nombre se pueden contar, aplicar y reportar por separado: se sabe qué regla falla y cuántas veces.",
               "Las reglas se evalúan después de limpiar (quitar espacios, normalizar mayúsculas, convertir tipos); si no, una fila correcta se rechaza por un espacio.",
               ("pila", [("Limpiar", "espacios, mayúsculas, tipos, duplicados exactos"), ("Reglas con nombre", "nombre → condición"),
                         ("Cada fila", "cumple todas o lleva un motivo")], {"flechas": True, "resaltar": (1,)}),
               "En el notebook 07 las reglas se guardan en un diccionario de nombre a condición. Primero se limpia el DataFrame y "
               "después se evalúa cada regla. Una fila es válida si cumple todas.",
               define=["regla de calidad"])
    g.concepto("Parte 2 · Cuarentena", "La cuarentena: nada se borra en silencio", "Las filas rechazadas, con su motivo",
               "El lugar donde se guardan las filas rechazadas junto con el motivo del rechazo: los nombres de las reglas que violaron.",
               "Permite revisar los errores y corregir el origen; sin ella, un dato rechazado desaparece sin explicación.",
               "La cuarentena se escribe aparte, con una escritura que se pueda repetir (guía A3), igual que las filas válidas.",
               ("flujo", [("Filas limpias", "con reglas"), ("Válidas", "siguen a la siguiente etapa"), ("Cuarentena", "motivo: reglas violadas")],
                {"resaltar": (2,)}),
               "La cuarentena guarda las filas rechazadas con su motivo. En el notebook 07, una función separa las filas en válidas "
               "y de cuarentena, y construye el motivo uniendo los nombres de las reglas violadas. Las dos salidas se escriben en "
               "Parquet con overwrite para que la escritura se pueda repetir.",
               define=["cuarentena"])
    g.formula("Parte 2 · Fórmula", "La conciliación: cada fila cuenta", "Cada fila de entrada está en alguna parte",
              "leídas = válidas + cuarentena + duplicados",
              [("leídas", "las filas que llegaron en el archivo crudo."),
               ("válidas", "las filas que cumplen todas las reglas y siguen a la siguiente etapa."),
               ("cuarentena", "las filas rechazadas, guardadas con su motivo."),
               ("duplicados", "las filas eliminadas por ser duplicados exactos.")],
              ["En el notebook 07:",
               "leídas = 12",
               "válidas = 4, cuarentena = 6, duplicados = 2",
               "4 + 6 + 2 = 12: la cuenta cuadra.",
               "Si no cuadrara, alguna fila se perdió sin explicación."],
              "Si la suma no da el total, hay un paso que pierde filas en silencio: búscalo antes de publicar.",
              "Conciliar es comprobar que cada fila de entrada terminó en algún lugar. En el notebook 07 se leen 12 registros: 4 válidos, "
              "6 en cuarentena y 2 duplicados exactos eliminados. La comprobación se escribe como un assert, para que la canalización "
              "falle si las cuentas no cuadran. La guía A7 la aplica a dos lotes.",
              define=["conciliación"])

    g.parte(3, "Datos anidados", "Varios valores en una celda.",
            "La tercera parte trata datos que no caben en una tabla plana, como los documentos JSON.")
    g.concepto("Parte 3 · Tipos complejos", "Arreglos, estructuras y mapas", "Varios valores en una sola celda",
               "Un arreglo es una lista ordenada de valores del mismo tipo. Una estructura es un conjunto fijo de campos con nombre. Un mapa son pares clave-valor.",
               "Son la forma natural de representar datos semiestructurados, como un pedido con varios artículos.",
               "Agregar y unir trabaja con columnas simples: para resumir datos anidados hay que aplanarlos primero.",
               ("tabla", [["Tipo", "Qué guarda", "Ejemplo"], ["Arreglo", "Lista del mismo tipo", "Artículos de un pedido"],
                          ["Estructura", "Campos fijos con nombre", "Dirección: calle, ciudad"],
                          ["Mapa", "Pares clave-valor", "Etiquetas libres"]], {"anchos": [1.4, 2.1, 1.95], "tam": 13, "alto_fila": 0.7}),
               "Hasta ahora cada celda tenía un solo valor. Los tipos complejos guardan varios. Un objeto JSON se lee como una "
               "estructura o como un mapa, y una lista JSON como un arreglo. Si el JSON llega dentro de una columna de texto, una "
               "función lo convierte con un esquema; si el texto es inválido, todos los campos quedan nulos.",
               define=["arreglo", "estructura", "mapa", "tipos complejos"])
    g.concepto("Parte 3 · Aplanar", "Aplanar: una fila por elemento", "Y volver a juntar en un arreglo",
               "Aplanar (explode) genera una fila por cada elemento de un arreglo. La operación inversa reúne en un arreglo los valores de cada grupo.",
               "Después de aplanar se puede agregar: el total por cliente sale de una fila por artículo.",
               "Las filas con arreglo vacío o nulo desaparecen al aplanar: el pedido sin artículos no aparece. Hay una variante que las conserva con nulo.",
               ("flujo", [("Pedido", "3 artículos"), ("Aplanar", "una fila por artículo"), ("Agregar", "total por cliente")],
                {"resaltar": (1,)}),
               "Aplanar es la forma de pasar de datos anidados a una tabla plana. Si cada elemento es una estructura, sus campos se "
               "expanden en columnas. Ojo con los arreglos vacíos: desaparecen, y eso rompe la conciliación si no se tiene en cuenta. "
               "Parquet guarda arreglos, estructuras y mapas con su tipo, así que no hace falta aplanar para guardarlos entre etapas.",
               define=["aplanar"])
    g.errores("Cuatro errores comunes", [
        ("Inferir", "confiar en el esquema inferido en una canalización.", "escribir el contrato y verificarlo en cada etapa."),
        ("Nulos", "contar una condición y su negación como si fueran todo.", "contar también los NULL: tres grupos, no dos."),
        ("Borrar", "descartar filas inválidas sin guardarlas.", "mandarlas a cuarentena con su motivo."),
        ("Aplanar", "olvidar que un arreglo vacío desaparece al aplanar.", "usar la variante que conserva las filas, o contarlas aparte."),
    ], "Cuatro errores frecuentes. El tercero es el más grave: sin cuarentena, la conciliación no puede cuadrar.")
    g.repaso("Lo que conviene llevarse", [
        "El esquema es un contrato: nombre, tipo y nulificabilidad de cada columna, escrito a mano y verificado.",
        "Una canalización de calidad lee como texto, convierte de forma tolerante y valida con reglas con nombre.",
        "Con NULL, una condición es verdadera, falsa o desconocida: el total es la suma de los tres grupos.",
        "La cuarentena guarda las filas rechazadas con su motivo; la conciliación comprueba leídas = válidas + cuarentena + duplicados.",
        "Arreglos, estructuras y mapas guardan datos anidados; aplanar da una fila por elemento para poder agregar.",
    ], "Cinco ideas para llevarse de esta guía.")
    g.resumen("Cada herramienta y la pregunta que responde", [
        ["Herramienta", "Qué responde", "Ejemplo del curso"],
        ["Contrato de datos", "¿Qué forma deben tener los datos?", "Lecturas: id, sector, volumen, fecha"],
        ["Verificar el esquema", "¿Llegó lo que esperaba?", "Lista de diferencias vacía"],
        ["Leer como texto", "¿Cómo no perder el valor original?", "Todas las columnas como texto"],
        ["Conversión tolerante", "¿Cómo convertir sin detener todo?", "Nulo donde falla"],
        ["Lógica de tres valores", "¿Por qué no suman las filas?", "10 + 1 + 1 = 12"],
        ["Regla de calidad", "¿Qué condición falla?", "pulsos positivos"],
        ["Cuarentena", "¿Dónde están los rechazos?", "Filas con su motivo"],
        ["Conciliación", "¿Cada fila está en algún lugar?", "12 = 4 + 6 + 2"],
        ["Aplanar", "¿Cómo agregar datos anidados?", "Una fila por artículo"],
    ], "Tabla para llevarse con cada herramienta de calidad y su ejemplo en los notebooks.", anchos=[3.0, 4.6, 4.23])
    g.explicalo([
        "¿Por qué leer con contrato puede esconder un dato roto?",
        "¿Por qué una condición y su negación no siempre suman todas las filas?",
        "¿Qué gana una canalización con una cuarentena en lugar de borrar?",
        "¿Qué pasa con un pedido sin artículos al aplanar?",
    ], [
        "escribes un contrato con tipos precisos y columnas obligatorias;",
        "cuentas verdaderas, falsas y desconocidas y la suma da el total;",
        "separas filas válidas y de cuarentena con su motivo;",
        "compruebas la conciliación con números.",
    ], "Comprueba lo que entendiste antes de pasar a los notebooks 05, 07 y 10.")
    g.practica([
        "Esquema, inferencia y contrato de datos.",
        "Nulos, duplicados, reglas de calidad y cuarentena.",
        "Conciliación: leídas = válidas + cuarentena + duplicados.",
        "Tipos complejos, JSON y aplanar.",
    ], NB, "Siguiente guía: A5 · Agregar y combinar sin perder filas.",
        "Resumen: un contrato acuerda la forma de los datos, las reglas revisan su calidad, la cuarentena guarda los rechazos y "
        "la conciliación rinde cuentas de cada fila. Practica con los ejercicios de los notebooks 05, 07 y 10.")
    return g
