#!/usr/bin/env python3
"""Comprueba que Spark arranca y responde a una consulta sencilla."""

from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from spark_curso import crear_spark  # noqa: E402


def _versiones(spark) -> dict[str, str]:
    import pyspark

    java = spark._jvm.System.getProperty("java.version")
    return {
        "python": platform.python_version(),
        "java": java,
        "java_home": os.environ.get("JAVA_HOME", ""),
        "pyspark": pyspark.__version__,
        "spark_runtime": spark.version,
    }


def probar_spark_sql(spark) -> None:
    filas = spark.sql("SELECT 1 + 1 AS dos").collect()
    if filas[0]["dos"] != 2:
        raise AssertionError(f"Spark SQL inesperado: {filas}")
    print("OK Spark SQL: SELECT 1+1 -> 2")


def main() -> int:
    print("=== Versiones ===")
    spark = crear_spark(app_name="py601-prueba")
    for k, v in _versiones(spark).items():
        print(f"  {k}: {v}")
    try:
        probar_spark_sql(spark)
        print("=== Prueba del entorno OK ===")
        return 0
    finally:
        try:
            spark.stop()
        except Exception:
            pass


if __name__ == "__main__":
    sys.exit(main())
