#!/bin/bash
# OpenCL device selection for containers of the Step 9 image, shared by the
# runners of Steps 9 and 10.

# OpenCL device. cloud_visual_compare takes the first GPU of any OpenCL platform,
# otherwise any device. The container only sees the devices passed below and the
# drivers in /etc/OpenCL/select/<mode> (OCL_ICD_VENDORS).
#
# nvidia_args <IMAGE>
# NVIDIA: prefer the nvidia runtime (works in both legacy and CDI-mode toolkit
# configs, where the --gpus hook path is rejected); fall back to --gpus all.
nvidia_args() {
    local runtimes
    runtimes="$(docker info --format '{{json .Runtimes}}' 2>/dev/null || true)"
    if [[ "$runtimes" == *'"nvidia"'* ]]; then
        DEVICE_ARGS=(--runtime=nvidia --env NVIDIA_VISIBLE_DEVICES=all --env NVIDIA_DRIVER_CAPABILITIES=compute,utility)
        echo "OpenCL: NVIDIA GPU through the nvidia runtime"
    elif docker run --rm --gpus all "$1" true >/dev/null 2>&1; then
        DEVICE_ARGS=(--gpus all)
        echo "OpenCL: NVIDIA GPU through --gpus all"
    else
        return 1
    fi
}

# Intel and AMD: pass the DRM render nodes and their group, since the container
# runs as the invoking user. NVIDIA_VISIBLE_DEVICES=void keeps a default nvidia
# runtime from adding the NVIDIA GPU.
dri_args() {
    local nodes=(/dev/dri/renderD*) gid
    if [[ ! -e "${nodes[0]}" ]]; then
        return 1
    fi
    DEVICE_ARGS=(--device /dev/dri --env NVIDIA_VISIBLE_DEVICES=void)
    for gid in $(stat -c %g "${nodes[@]}" | sort -u); do
        DEVICE_ARGS+=(--group-add "$gid")
    done
    echo "OpenCL: GPUs from /dev/dri (${nodes[*]##*/})"
}

# select_opencl_device <auto|nvidia|intel|amd|cpu> <IMAGE>
# Sets DEVICE_ARGS, the docker run arguments for the device. Exits when an
# explicitly requested device is unavailable.
select_opencl_device() {
    DEVICE_ARGS=()
    case "$1" in
        auto)
            if ! nvidia_args "$2" && ! dri_args; then
                DEVICE_ARGS=(--env NVIDIA_VISIBLE_DEVICES=void)
                echo "WARNING: no GPU available to Docker; rendering on the PoCL CPU device (slower)."
            fi
            ;;
        nvidia)
            if ! nvidia_args "$2"; then
                echo "ERROR: --opencl nvidia needs a working NVIDIA Container Toolkit" >&2
                exit 1
            fi
            ;;
        intel|amd)
            if ! dri_args; then
                echo "ERROR: --opencl $1 needs GPU render nodes in /dev/dri" >&2
                exit 1
            fi
            ;;
        cpu)
            DEVICE_ARGS=(--env NVIDIA_VISIBLE_DEVICES=void)
            echo "OpenCL: PoCL CPU device only"
            ;;
    esac
    DEVICE_ARGS+=(--env "OCL_ICD_VENDORS=/etc/OpenCL/select/$1")
}
