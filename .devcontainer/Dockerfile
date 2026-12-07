# Python 3.14 sobre Debian trixie, que trae OpenJDK 21.
# Se fija la etiqueta 3.3.4-3.14-trixie (existe en el registro); la 1-3.14-trixie no existe.
FROM mcr.microsoft.com/devcontainers/python:3.3.4-3.14-trixie

USER root

# Se retira el repo de Yarn de la imagen base, cuya clave pública está
# caducada y hace fallar apt-get update.
ENV TZ=America/Mexico_City
ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"
ENV SPARK_CONF_DIR=/opt/spark-conf
ENV PYSPARK_PYTHON=/usr/local/bin/python
ENV PYSPARK_DRIVER_PYTHON=/usr/local/bin/python

RUN rm -f /etc/apt/sources.list.d/yarn.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends openjdk-21-jdk-headless ca-certificates tzdata \
    && ln -sf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo "$TZ" > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

COPY .devcontainer/requirements.txt /tmp/requirements.txt
COPY .devcontainer/spark-defaults.conf /opt/spark-conf/spark-defaults.conf

RUN python -m pip install --upgrade pip \
    && python -m pip install --no-cache-dir -r /tmp/requirements.txt \
    && chmod -R a+rX /opt/spark-conf

USER vscode
WORKDIR /workspaces/py601
