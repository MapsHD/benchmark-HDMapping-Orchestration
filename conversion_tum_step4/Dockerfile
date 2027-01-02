FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    build-essential \
    g++ \
    cmake \
    git \
    wget \
    pkg-config \
    python3 \
    python3-pip \
    python3-dev \
    libeigen3-dev \
    libtbb-dev \
    liblaszip-dev \
    libproj-dev \
    proj-bin \
    libopencv-dev \
    libopencv-contrib-dev \
    libgl1-mesa-dev \
    libglu1-mesa-dev \
    mesa-common-dev \
    xorg-dev \
    libx11-dev \
    libxi-dev \
    libxrandr-dev \
    libxinerama-dev \
    libxcursor-dev \
    libxxf86vm-dev \
    libglx-dev \
    libopengl-dev \
    libgl-dev \
    libglut-dev \
    liblz4-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --break-system-packages \
    numpy \
    pandas \
    pybind11

RUN wget https://github.com/Kitware/CMake/releases/download/v4.0.0/cmake-4.0.0-linux-x86_64.sh && \
    chmod +x cmake-4.0.0-linux-x86_64.sh && \
    ./cmake-4.0.0-linux-x86_64.sh --prefix=/usr/local --skip-license && \
    rm cmake-4.0.0-linux-x86_64.sh

WORKDIR /workspace

# Last HDMapping commit with pybind support (multi_session_registration_py).
ARG HDMAPPING_COMMIT=54cdb656fd21bb64d827f8b1c29df87ec036d07e

# Protocol v0: GitHub can answer anonymous HTTP/1.1 + protocol v2 fetches from a container
# with 401 ("could not read Username").
RUN git config --global http.version HTTP/1.1 && \
    git config --global protocol.version 0 && \
    git clone https://github.com/MapsHD/HDMapping.git && \
    cd HDMapping && \
    git checkout "$HDMAPPING_COMMIT" && \
    git submodule update --init --recursive

WORKDIR /workspace/HDMapping

RUN mkdir -p build && cd build && \
    cmake .. -DBUILD_WITH_PYBIND=ON && \
    cmake --build . --target multi_session_registration_py -j$(nproc)

COPY save_to_tum.py /workspace/

WORKDIR /workspace/HDMapping

CMD ["bash"]
