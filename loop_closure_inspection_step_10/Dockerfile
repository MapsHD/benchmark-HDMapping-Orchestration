FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        git \
        libegl1 \
        libgl1 \
        libglib2.0-0t64 \
        libgomp1 \
        libx11-6 \
        python3 \
        python3-matplotlib \
        python3-numpy \
        python3-pil.imagetk \
        python3-scipy \
        python3-tk \
        python3-venv && \
    rm -rf /var/lib/apt/lists/*

# The evaluator of Step 8, with its locked dependencies, plus a LAZ reader.
RUN python3 -m venv /opt/uv && \
    /opt/uv/bin/pip install --no-cache-dir uv

WORKDIR /workspace

RUN git config --global http.version HTTP/1.1 && \
    git clone https://github.com/MapsHD/point_clouds_evaluation.git && \
    cd point_clouds_evaluation && \
    /opt/uv/bin/uv sync --locked --no-dev --no-cache --python /usr/bin/python3 && \
    /opt/uv/bin/uv pip install --no-cache --python .venv/bin/python "laspy[lazrs]==2.6.1"

# The container runs as the invoking user, who has no home directory in it.
ENV MPLCONFIGDIR=/tmp/matplotlib \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# inspect_loops.py runs with the system Python (Tk window), compare_loops.py
# with the evaluator's environment.
COPY inspect_loops.py compare_loops.py ./
