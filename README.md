# py601 · PySpark para ingeniería de datos: de DataFrames a Spark SQL

Curso de PySpark y Spark SQL. PySpark es la interfaz de Python para Apache Spark, un motor para procesar conjuntos de datos grandes. Spark SQL es el módulo de Spark que permite consultar esos datos con el lenguaje SQL.

Requisito: programar en Python y conocer las herramientas de análisis de datos del curso py301 (NumPy, pandas y Polars). No se suponen conocimientos de ingeniería ni de arquitectura de datos: cada concepto de esas áreas se define antes de usarse, y Spark se aprende desde cero.

El entorno reproducible está en `.devcontainer/`. Las consultas SQL se hacen con `spark.sql()`, no con extensiones de celda. Todos los cuadernos crean la SparkSession con `spark_curso.crear_spark()` (módulo en la raíz del repositorio).

Los datos de los ejemplos son ficticios: el módulo `datos_red_agua.py` genera las lecturas de una red de agua que usan los cuadernos 05, 06, 07 y 17.

Las presentaciones de clase y las guías de autoestudio están en `presentaciones/`; sus fuentes y generadores, en `herramientas/` (`clase/` y `autoestudio/`).

Versiones del entorno: Python 3.14, Java 21 y PySpark 4.3.0 (referencia: `.devcontainer/LEEME.md`).

## Licencias

- El código se publica bajo la licencia MIT (véase `LICENSE`).
- El contenido se publica bajo [Creative Commons Atribución 4.0 Internacional](http://creativecommons.org/licenses/by/4.0/).

Pythonista®. 2017-2027.

Los cuadernos en `legado/` son material de origen de los repositorios previos y no forman parte del temario vigente.
