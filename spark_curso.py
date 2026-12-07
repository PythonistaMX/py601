"""Crea la SparkSession que usan todos los cuadernos del curso.

Una SparkSession es el punto de partida para trabajar con datos en Spark:
permite leer tablas, hacer consultas y abrir la interfaz web en el
puerto 4040. Este curso no añade al arranque herramientas de tablas
transaccionales ni de catálogo compartido; esas se ven en cursos
posteriores de la serie.

Todos los cuadernos crean su SparkSession así (desde la raíz del repositorio):

    from spark_curso import crear_spark
    spark = crear_spark("py601-<cuaderno>")
"""

from __future__ import annotations

from pyspark.sql import SparkSession


def crear_spark(app_name: str = "py601-pyspark") -> SparkSession:
    """Arranca Spark en este equipo, usando todos los núcleos disponibles."""
    return (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.ui.port", "4040")
        # Evita que Spark intente descargar bibliotecas extra al arrancar.
        .config("spark.jars.packages", "")
        .getOrCreate()
    )
