#!/bin/bash
# Renders every loop in the Step 9 container: the ground-truth cloud and each
# algorithm's cloud from the same 14 orthographic views, plus one mosaic per view.
#
# Usage: render_loops.sh ALGORITHM_ID...   (sets the order in the mosaics)
# Mount: /output (Step 10 results; reads loop_clouds/, writes loop_views/).

set -euo pipefail

# The tool labels a cloud by its folder, so link each one into a folder of its own.
links="$(mktemp -d)"
mkdir -p /output/loop_views

for loop in $(ls /output/loop_clouds | sort -V); do
    compare_args=()
    for id in ground_truth "$@"; do
        cloud="/output/loop_clouds/$loop/$id.ply"
        if [[ -f "$cloud" ]]; then
            mkdir -p "$links/$loop/$id"
            ln -s "$cloud" "$links/$loop/$id/cloud.ply"
            if [[ "$id" != ground_truth ]]; then
                compare_args+=(--compare "$links/$loop/$id/cloud.ply")
            fi
        fi
    done

    # Intensity is 0 for source and 1 for target points: blue and red. The clouds
    # are voxel-filtered, so points are drawn larger than Step 9's single pixel.
    views="/output/loop_views/$loop"
    mkdir -p "$views"
    echo "Rendering $loop: ground truth and $((${#compare_args[@]} / 2)) algorithm(s)"
    if ! cloud_visual_compare \
        --reference "$links/$loop/ground_truth/cloud.ply" \
        "${compare_args[@]}" \
        --output-dir "$views" \
        --resolution 4096 \
        --mosaic-resolution 8192 \
        --point-radius 2 \
        --fit-fraction 0.995 \
        --format color_alpha \
        --colormap blue_white_red > "$views/render.log" 2>&1; then
        cat "$views/render.log" >&2
        echo "ERROR: rendering $loop failed" >&2
        exit 1
    fi
    grep -m1 "OpenCL device" "$views/render.log" || true
    # Tiles are only the scaled-down renders the mosaics are made of.
    rm -rf -- "$views/tile"
done
