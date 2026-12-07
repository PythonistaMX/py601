# Python 3.14 sobre Debian trixie; OpenJDK 21 se instala abajo.
FROM mcr.microsoft.com/devcontainers/python:3.3.4-3.14-trixie

USER root

ENV TZ=America/Mexico_City
# Enlace sin arquitectura en la ruta: la imagen existe para amd64 y arm64.
ENV JAVA_HOME=/usr/lib/jvm/java-21
ENV PATH="${JAVA_HOME}/bin:${PATH}"
ENV SPARK_CONF_DIR=/opt/spark-conf
ENV PYSPARK_PYTHON=/usr/local/bin/python
ENV PYSPARK_DRIVER_PYTHON=/usr/local/bin/python

# Se retira el repo de Yarn de la imagen base, cuya clave pública está
# caducada y hace fallar apt-get update.
RUN rm -f /etc/apt/sources.list.d/yarn.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends openjdk-21-jdk-headless ca-certificates tzdata \
    && ln -s "/usr/lib/jvm/java-21-openjdk-$(dpkg --print-architecture)" /usr/lib/jvm/java-21 \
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
