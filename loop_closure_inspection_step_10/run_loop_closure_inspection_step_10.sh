#!/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMAGE_NAME="hdmapping_loop_closure_inspection"
DATA_DIR="$HOME/hdmapping-benchmark/data"
OUTPUT_DIR=""
FORCE=true
DETECTOR_ARGS=()
RESULTS=(ground_truth_loops.csv ground_truth_loops.png)

usage() {
    echo "Usage: $0 [--data-dir DIRECTORY] [--output-dir DIRECTORY] [--radius METERS]"
    echo "          [--min-time-gap SECONDS] [--merge-gap METERS] [--limit-window METERS] [--no-force]"
    echo
    echo "Step 10: find loops in the ground-truth trajectory (<data-dir>/tum/ground_truth.tum,"
    echo "written by Step 4) and draw them on a 3D plot of the path."
    echo "The plot also opens in an interactive window if a display is available; close it"
    echo "to continue. Unset DISPLAY to run without the window."
    echo "Skipped when no selected algorithm has loop_closure_supported = yes in algorithms.conf."
    echo "Use --radius for the maximum distance between the two loop poses (default: 0.7 m)."
    echo "Use --min-time-gap for the minimum time between them (default: 30 s)."
    echo "A stretch driven back and forth yields one loop, at its limit:"
    echo "  --merge-gap     stretches interrupted for a shorter path than this are one (default: 3 m)"
    echo "  --limit-window  path length at the limit searched for the closest pair (default: 2 m)"
    echo "Input defaults to \$HOME/hdmapping-benchmark/data."
    echo "Output defaults to <data-dir>/step10_loop_closure."
    echo "Set ONLY_ALGOS=\"id1 id2 ...\" to select algorithms from algorithms.conf."
    echo "Existing results are replaced by default. Use --no-force to preserve them."
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -h|--help)
            usage
            exit 0
            ;;
        --data-dir|--output-dir|--radius|--min-time-gap|--merge-gap|--limit-window)
            if [[ $# -lt 2 || -z "$2" || "$2" == --* ]]; then
                echo "ERROR: $1 requires a value" >&2
                exit 1
            fi
            case "$1" in
                --data-dir) DATA_DIR="$2" ;;
                --output-dir) OUTPUT_DIR="$2" ;;
                *) DETECTOR_ARGS+=("$1=$2") ;;
            esac
            shift 2
            ;;
        --no-force)
            FORCE=false
            shift
            ;;
        *)
            echo "ERROR: unknown argument: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

source "$SCRIPT_DIR/../algos_lib.sh"
check_only_algos

selected=()
for id in $(loop_closure_algo_ids); do
    if [[ -z "${ONLY_ALGOS:-}" || " $ONLY_ALGOS " == *" $id "* ]]; then
        selected+=("$id")
    fi
done
if [[ ${#selected[@]} -eq 0 ]]; then
    echo "No selected algorithm supports loop closure. Skipping Step 10."
    exit 0
fi
echo "Loop-closing algorithms selected: ${selected[*]}"

GROUND_TRUTH="$DATA_DIR/tum/ground_truth.tum"
if [[ ! -s "$GROUND_TRUTH" ]]; then
    echo "ERROR: missing or empty ground-truth trajectory: $GROUND_TRUTH; run Step 4 first" >&2
    exit 1
fi
GROUND_TRUTH="$(realpath -e -- "$GROUND_TRUTH")"
OUTPUT_DIR="$(realpath -m -- "${OUTPUT_DIR:-$DATA_DIR/step10_loop_closure}")"
for path in "$GROUND_TRUTH" "$OUTPUT_DIR"; do
    if [[ "$path" == *,* ]]; then
        echo "ERROR: Docker mount paths must not contain commas: $path" >&2
        exit 1
    fi
done
if [[ "$FORCE" == false ]]; then
    for name in "${RESULTS[@]}"; do
        if [[ -e "$OUTPUT_DIR/$name" ]]; then
            echo "ERROR: refusing to overwrite (--no-force): $OUTPUT_DIR/$name" >&2
            exit 1
        fi
    done
fi

echo "Building Docker image '$IMAGE_NAME'..."
docker build --tag "$IMAGE_NAME" "$SCRIPT_DIR"

# The plot opens a window, so give the container the same X access as Step 5.
DISPLAY_ARGS=()
if [[ -n "${DISPLAY:-}" ]]; then
    xhost +local:docker >/dev/null || echo "WARNING: xhost failed; the plot window may not open" >&2
    DISPLAY_ARGS=(--network host --env "DISPLAY=$DISPLAY" --volume /tmp/.X11-unix:/tmp/.X11-unix)
fi

mkdir -p -- "$OUTPUT_DIR"
docker run --rm --init \
    "${DISPLAY_ARGS[@]}" \
    --user "$(id -u):$(id -g)" \
    --mount "type=bind,source=$GROUND_TRUTH,target=/input/ground_truth.tum,readonly" \
    --mount "type=bind,source=$OUTPUT_DIR,target=/output" \
    "$IMAGE_NAME" \
    python3 /app/inspect_loops.py /input/ground_truth.tum /output --name ground_truth "${DETECTOR_ARGS[@]}"

echo "Step 10 results: $OUTPUT_DIR"
