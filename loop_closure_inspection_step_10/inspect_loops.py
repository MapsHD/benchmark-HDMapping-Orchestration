"""Find loops in a TUM trajectory and draw them on a 3D plot of the path.

A loop is a pair of poses (source, target) that are
  - at most --radius metres apart,
  - at least --min-time-gap seconds apart, and
  - separated by a departure: the robot went further than --radius from the
    source before coming back, so standing still is not a loop.

Driving a corridor back and forth satisfies this for every pose along it. All
such pairs form one connected patch in the (source, target) plane, and only one
loop is kept per patch, at its limit: where the source first enters the shared
stretch. For a back-and-forth stretch that is also where the target finally
leaves it, i.e. the pair with the longest time between its poses.
"""
import argparse
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage
from scipy.spatial.distance import cdist

# Poses are thinned to one per this many metres before the pairwise search.
KEYFRAME_SPACING = 0.05


def read_tum(path):
    poses = np.loadtxt(path, comments="#", ndmin=2)
    if poses.shape[0] < 2 or poses.shape[1] != 8:
        raise SystemExit(f"ERROR: expected at least 2 poses with 8 columns in {path}")
    if not np.isfinite(poses).all():
        raise SystemExit(f"ERROR: non-finite values in {path}")
    poses = poses[np.argsort(poses[:, 0], kind="stable")]
    return poses[:, 0], poses[:, 1:4]


def keyframe_indices(positions):
    """Indices of poses at least KEYFRAME_SPACING from the previously kept one."""
    kept = [0]
    for i in range(1, len(positions)):
        if np.linalg.norm(positions[i] - positions[kept[-1]]) >= KEYFRAME_SPACING:
            kept.append(i)
    return np.array(kept)


def find_loops(times, positions, radius, min_time_gap, merge_gap, limit_window):
    """Return (source, target, distance) pose-index tuples, ordered by source."""
    keys = keyframe_indices(positions)
    t, p = times[keys], positions[keys]
    distance = cdist(p, p)

    # Row = source, column = target; only targets later than the source count.
    departed = np.logical_or.accumulate(np.triu(distance > radius), axis=1)
    is_loop = (distance <= radius) & departed & (t[None, :] - t[:, None] >= min_time_gap)

    # Label patches after growing them by half of merge_gap, so that a stretch
    # briefly interrupted by a small detour stays one patch.
    size = 2 * int(round(merge_gap / 2 / KEYFRAME_SPACING)) + 1
    grown = ndimage.maximum_filter(is_loop.astype(np.uint8), size=size, mode="constant")
    labels, count = ndimage.label(grown, structure=np.ones((3, 3)))
    sources, targets = np.nonzero(is_loop)
    patch_of = labels[sources, targets]

    loops = []
    window = int(round(limit_window / KEYFRAME_SPACING))
    for patch in range(1, count + 1):
        src, dst = sources[patch_of == patch], targets[patch_of == patch]
        # The very edge of a patch is by definition --radius apart, so take the
        # closest pair within the first limit_window metres instead.
        at_limit = src <= src.min() + window
        src, dst = src[at_limit], dst[at_limit]
        best = np.argmin(distance[src, dst])
        i, j = src[best], dst[best]
        loops.append((keys[i], keys[j], distance[i, j]))
    return sorted(loops)


def write_csv(path, times, positions, loops):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["loop", "source_timestamp", "target_timestamp", "time_gap_s", "distance_m",
                         "source_x", "source_y", "source_z", "target_x", "target_y", "target_z"])
        for number, (i, j, dist) in enumerate(loops, 1):
            writer.writerow([number, f"{times[i]:.9f}", f"{times[j]:.9f}",
                             f"{times[j] - times[i]:.3f}", f"{dist:.4f}",
                             *(f"{v:.6f}" for v in (*positions[i], *positions[j]))])


def draw(title, times, positions, loops, radius):
    fig = plt.figure(figsize=(16, 9))
    # A 3D axes is drawn in the largest square that fits its rectangle. One that
    # is taller than the figure lets the flat path use the full figure width.
    ax = fig.add_axes([0, -0.5, 1, 2], projection="3d", computed_zorder=False)

    keys = keyframe_indices(positions)
    line = ax.scatter(*positions[keys].T, c=times[keys] - times[0], cmap="viridis", s=3,
                      depthshade=False, zorder=1)
    fig.colorbar(line, cax=fig.add_axes([0.3, 0.08, 0.4, 0.02]), orientation="horizontal",
                 label="time from start [s]")

    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 25), np.linspace(0, np.pi, 13))
    unit = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)])
    summary = []
    for number, (i, j, dist) in enumerate(loops, 1):
        source, target = positions[i], positions[j]
        centre = (source + target) / 2
        ax.plot_surface(*(centre[:, None, None] + radius * unit), color="tab:red",
                        alpha=0.18, linewidth=0, zorder=2)
        first = number == 1
        ax.scatter(*source, color="tab:blue", edgecolor="black", marker="o", s=70, depthshade=False,
                   zorder=3, label="source (earlier pose)" if first else None)
        ax.scatter(*target, color="tab:orange", edgecolor="black", marker="^", s=30, depthshade=False,
                   zorder=4, label="target (later pose)" if first else None)
        ax.text(*(centre + [0, 0, 1.8 * radius]), str(number), ha="center", fontsize=14,
                fontweight="bold", color="darkred", zorder=5)
        summary.append(f"{number}: {times[i] - times[0]:5.1f} s → {times[j] - times[0]:5.1f} s, "
                       f"{dist:.2f} m")

    # Same scale on all axes, so the spheres are round and distances comparable.
    margin = 2 * radius
    low, high = positions.min(axis=0) - margin, positions.max(axis=0) + margin
    ax.set(xlim=(low[0], high[0]), ylim=(low[1], high[1]), zlim=(low[2], high[2]),
           xlabel="x [m]", ylabel="y [m]", zlabel="z [m]")
    ax.set_box_aspect(high - low, zoom=0.87)
    ax.locator_params(axis="y", nbins=5)
    ax.locator_params(axis="z", nbins=2)
    ax.yaxis.labelpad = 15
    fig.text(0.5, 0.95, title, ha="center", fontsize=16)
    ax.view_init(elev=50, azim=-80)
    if loops:
        fig.legend(loc="upper left", bbox_to_anchor=(0.12, 0.92), fontsize=12)
        fig.text(0.42, 0.91, "\n".join(summary), va="top", family="monospace", fontsize=12)
    return fig


def show_window(title, fig):
    """Show a figure drawn with Agg in a Tk window and wait until it is closed.

    Tk sizes the toolbar icons from the screen's physical size. Some X screens
    report a size that makes that icon size invalid, so Tk gets 96 DPI in that
    case (as in Step 5).
    """
    import tkinter
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

    root = tkinter.Tk()
    if not 0 < root.winfo_pixels("18p") < 256:
        root.tk.call("tk", "scaling", 96 / 72)
    root.title(title)
    root.protocol("WM_DELETE_WINDOW", root.quit)
    canvas = FigureCanvasTkAgg(fig, master=root)
    NavigationToolbar2Tk(canvas, root).update()
    canvas.get_tk_widget().pack(side=tkinter.TOP, fill=tkinter.BOTH, expand=True)
    root.mainloop()
    root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("trajectory", help="TUM trajectory file")
    parser.add_argument("output_dir")
    parser.add_argument("--name", default="ground_truth", help="prefix of the output files")
    parser.add_argument("--radius", type=float, default=0.7, help="maximum pose distance [m]")
    parser.add_argument("--min-time-gap", type=float, default=30.0, help="minimum time between poses [s]")
    parser.add_argument("--merge-gap", type=float, default=3.0,
                        help="revisited stretches interrupted for less than this path length are one [m]")
    parser.add_argument("--limit-window", type=float, default=2.0,
                        help="path length at the limit of a stretch searched for the closest pair [m]")
    args = parser.parse_args()
    for option in ("radius", "min_time_gap", "merge_gap", "limit_window"):
        value = getattr(args, option)
        if not np.isfinite(value) or value < 0 or (option == "radius" and value == 0):
            parser.error(f"invalid --{option.replace('_', '-')}: {value}")

    times, positions = read_tum(args.trajectory)
    loops = find_loops(times, positions, args.radius, args.min_time_gap,
                       args.merge_gap, args.limit_window)

    print(f"{args.name}: {len(times)} poses, {times[-1] - times[0]:.1f} s, {len(loops)} loop(s) "
          f"(within {args.radius:g} m, at least {args.min_time_gap:g} s apart)")
    for number, (i, j, dist) in enumerate(loops, 1):
        print(f"  {number}: source t={times[i] - times[0]:.1f} s, target t={times[j] - times[0]:.1f} s, "
              f"gap {times[j] - times[i]:.1f} s, distance {dist:.3f} m")

    csv_path = os.path.join(args.output_dir, f"{args.name}_loops.csv")
    png_path = os.path.join(args.output_dir, f"{args.name}_loops.png")
    write_csv(csv_path, times, positions, loops)
    fig = draw(f"{args.name}: {len(loops)} loop(s) within {args.radius:g} m, "
               f"at least {args.min_time_gap:g} s apart", times, positions, loops, args.radius)
    # Saved first, so the picture exists whatever happens to the window.
    fig.savefig(png_path, dpi=150)

    if not os.environ.get("DISPLAY"):
        print("No display: the plot window is not opened.")
        return
    print("Showing the plot; close its window to continue.", flush=True)
    try:
        show_window(f"Step 10: {args.name} loops", fig)
    except Exception as error:
        print(f"Cannot open the plot window: {error}")


if __name__ == "__main__":
    main()
