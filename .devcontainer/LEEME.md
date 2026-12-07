# Entorno de desarrollo propuesto para py601 (PySpark para ingeniería de datos: de DataFrames a Spark SQL)

Este directorio describe cómo abrir el curso en un contenedor listo para
trabajar: no hace falta instalar Spark a mano. El material de los cuadernos
y su orden los define el Experto docente.

Este curso no usa en el entorno las herramientas de tablas transaccionales
ni de catálogo compartido. Se ven en cursos posteriores de la serie. Las
consultas SQL se hacen con `spark.sql()`.

## Qué incluye

- Python 3.14 y Java 21 (Spark necesita Java; se instala el JDK 21, que es
  una versión que Spark 4.3 admite de forma oficial).
- Regla de versiones: el entorno del curso usa Python 3.14; la CI prueba 3.13
  y 3.14; 3.15 queda fuera por el fallo medido de pandas (con Python 3.15.2,
  pandas 2.3.3 termina en fallo de segmentación al convertir fechas y horas,
  por ejemplo con `pd.to_datetime` o con `toPandas()`).
- PySpark **4.3.0**, con Spark SQL y la interfaz web de Spark en el puerto 4040.
- JupyterLab (puerto 8888), para abrir los cuadernos.

No hay servicios adicionales ni Docker Compose.

## Cómo abrirlo

En Visual Studio Code o GitHub Codespaces: «Reopen in Container».

Todos los cuadernos crean la SparkSession con el módulo `spark_curso.py` de la
raíz del repositorio:

```python
from spark_curso import crear_spark

spark = crear_spark("py601-mi-cuaderno")
```

La prueba automática del entorno está en `probar_entorno.py`.
