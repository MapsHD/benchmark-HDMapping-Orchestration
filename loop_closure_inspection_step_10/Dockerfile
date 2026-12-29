FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 \
        python3-matplotlib \
        python3-numpy \
        python3-pil.imagetk \
        python3-scipy \
        python3-tk && \
    rm -rf /var/lib/apt/lists/*

# The container runs as the invoking user, who has no home directory in it.
ENV MPLCONFIGDIR=/tmp/matplotlib

WORKDIR /app

COPY inspect_loops.py .
