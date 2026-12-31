"""Compare how loop-closing algorithms recreate the ground-truth loops.

For every loop found by inspect_loops.py, two sections of the ground-truth
session are cut out: the points recorded around the source timestamp and those
recorded around the target timestamp, each expressed in the frame of its
ground-truth pose and limited to --cut-radius metres from it.

Placing both sections at their ground-truth poses gives the reference cloud.
Placing the very same sections at an algorithm's poses for the same timestamps
gives the cloud that algorithm would have built. Both hold the same points, so
an algorithm that recovers the loop exactly scores zero distance.

Metrics are computed by pointcloud_metrics.py, the evaluator used in Step 8.
"""
import argparse
import csv
import json
import os

import laspy
import numpy as np
import open3d as o3d
from scipy.spatial.transform import Rotation, Slerp

import pointcloud_metrics as pcm

SOURCE_COLOR = (0, 0, 255)
TARGET_COLOR = (255, 0, 0)

# Rotation from the ground-truth sensor axes (x forward, y left, z up) to the
# axes of the poses an algorithm publishes. Only algorithms that differ.
# LeGO-LOAM publishes camera axes: x left, y up, z forward.
BODY_AXES = {
    "lego-loam": np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 0.0, 0.0]]),
}

METRICS = [
    # CSV column, label in the Markdown table, format
    ("chamfer_distance_m", "Chamfer", ".4f"),
    ("hausdorff_distance_m", "Hausdorff", ".4f"),
    ("precision", "Precision", ".4f"),
    ("recall", "Recall", ".4f"),
    ("fscore", "F-score", ".4f"),
    ("rmse_m", "RMSE", ".4f"),
    ("translation_error_m", "Pose err. [m]", ".4f"),
    ("rotation_error_deg", "Pose err. [°]", ".3f"),
]


def apply(pose, points):
    return points @ pose[:3, :3].T + pose[:3, 3]


class Trajectory:
    """Poses over time, interpolated between the two nearest ones."""

    def __init__(self, times, matrices):
        order = np.argsort(times, kind="stable")
        times, matrices = times[order], matrices[order]
        unique = np.r_[True, np.diff(times) > 0]
        self.times, self.matrices = times[unique], matrices[unique]

    @classmethod
    def from_tum(cls, path, body_axes=None):
        rows = np.loadtxt(path, comments="#", ndmin=2)
        if rows.shape[1] != 8:
            raise ValueError(f"expected 8 columns, found {rows.shape[1]}")
        rows = rows[np.isfinite(rows).all(axis=1) & (np.linalg.norm(rows[:, 4:], axis=1) > 0)]
        if len(rows) == 0:
            raise ValueError("no valid poses")
        matrices = np.tile(np.eye(4), (len(rows), 1, 1))
        matrices[:, :3, :3] = Rotation.from_quat(rows[:, 4:]).as_matrix()
        matrices[:, :3, 3] = rows[:, 1:4]
        if body_axes is not None:
            matrices[:, :3, :3] = matrices[:, :3, :3] @ body_axes
        return cls(rows[:, 0], matrices)

    def at(self, time, max_gap):
        """Pose at a time, or None without poses close enough on both sides."""
        after = int(np.searchsorted(self.times, time))
        for i in (after - 1, after):
            if 0 <= i < len(self.times) and abs(self.times[i] - time) < 1e-6:
                return self.matrices[i]
        if after == 0 or after == len(self.times):
            return None
        t0, t1 = self.times[after - 1], self.times[after]
        if t1 - t0 > max_gap:
            return None
        pair = self.matrices[after - 1:after + 1]
        pose = np.eye(4)
        pose[:3, :3] = Slerp([t0, t1], Rotation.from_matrix(pair[:, :3, :3]))(time).as_matrix()
        pose[:3, 3] = pair[0, :3, 3] + (time - t0) / (t1 - t0) * (pair[1, :3, 3] - pair[0, :3, 3])
        return pose


class Session:
    """Ground-truth HDMapping session: scans, their poses and trajectories."""

    def __init__(self, path):
        self.folder = os.path.dirname(path)
        with open(path) as handle:
            document = json.load(handle)
        # Paths in the session come from the machine it was made on.
        names = [os.path.basename(scan["file_name"]) for scan in document["laz_file_names"]]
        scan_poses = self._read_scan_poses(
            os.path.basename(document["Session Settings"]["poses_file_name"]))

        self.scans, times, matrices = [], [], []
        for name in names:
            number = os.path.splitext(name)[0].rsplit("_", 1)[-1]
            rows = np.loadtxt(os.path.join(self.folder, f"trajectory_lio_{number}.csv"),
                              skiprows=1, ndmin=2)
            local = np.tile(np.eye(4), (len(rows), 1, 1))
            local[:, :3, :4] = rows[:, 1:13].reshape(-1, 3, 4)
            seconds = rows[:, 0] / 1e9
            self.scans.append((name, scan_poses[name], seconds.min(), seconds.max()))
            times.append(seconds)
            matrices.append(scan_poses[name] @ local)
        self.trajectory = Trajectory(np.concatenate(times), np.concatenate(matrices))

    def _read_scan_poses(self, name):
        """A count, then per scan its name and the rows of a 4x4 matrix."""
        with open(os.path.join(self.folder, name)) as handle:
            lines = [line.strip() for line in handle if line.strip()]
        poses = {}
        for start in range(1, 1 + 5 * int(lines[0]), 5):
            poses[lines[start]] = np.array([[float(v) for v in line.split()]
                                            for line in lines[start + 1:start + 5]])
        return poses

    def section(self, time, duration, radius):
        """Points recorded within duration / 2 of a time, in the frame of the pose there."""
        pose = self.trajectory.at(time, max_gap=1.0)
        if pose is None:
            raise SystemExit(f"ERROR: the ground-truth session has no pose at {time:.9f}")
        begin, end = time - duration / 2, time + duration / 2
        parts = []
        for name, scan_pose, first, last in self.scans:
            if last < begin or first > end:
                continue
            scan = laspy.read(os.path.join(self.folder, name))
            stamps = np.asarray(scan.gps_time) / 1e9
            inside = (stamps >= begin) & (stamps <= end)
            parts.append(apply(np.linalg.inv(pose) @ scan_pose, np.asarray(scan.xyz)[inside]))
        points = np.concatenate(parts) if parts else np.empty((0, 3))
        points = points[np.linalg.norm(points, axis=1) <= radius]
        if len(points) == 0:
            raise SystemExit(f"ERROR: the ground-truth session has no points around {time:.9f}")
        return pose, points


def voxel_filter(points, size):
    if size == 0:
        return points
    cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(points))
    return np.asarray(cloud.voxel_down_sample(size).points)


def write_cloud(path, source, target):
    """Binary PLY. Intensity is 0 for source and 1 for target points: the views
    of render_loops.sh are coloured by it."""
    vertices = np.empty(len(source) + len(target), dtype=[
        ("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("intensity", "<f4"),
        ("red", "u1"), ("green", "u1"), ("blue", "u1")])
    vertices["x"], vertices["y"], vertices["z"] = np.concatenate([source, target]).T
    is_target = np.arange(len(vertices)) >= len(source)
    vertices["intensity"] = is_target
    for channel, name in enumerate(("red", "green", "blue")):
        vertices[name] = np.where(is_target, TARGET_COLOR[channel], SOURCE_COLOR[channel])
    names = {"<f4": "float", "|u1": "uchar"}
    header = "".join(f"property {names[vertices.dtype[name].str]} {name}\n"
                     for name in vertices.dtype.names)
    with open(path, "wb") as handle:
        handle.write(f"ply\nformat binary_little_endian 1.0\nelement vertex {len(vertices)}\n"
                     f"{header}end_header\n".encode())
        vertices.tofile(handle)


def evaluate(reference, candidate, threshold):
    search = pcm._NearestNeighborSearch(candidate, reference)
    chamfer, to_reference, to_candidate = pcm.chamfer_distance(candidate, reference, _search=search)
    return {
        "chamfer_distance_m": chamfer,
        "chamfer_algorithm_to_gt_m": to_reference,
        "chamfer_gt_to_algorithm_m": to_candidate,
        "hausdorff_distance_m": pcm.hausdorff_distance(candidate, reference, _search=search),
        **pcm.precision_recall_fscore(candidate, reference, threshold, _search=search),
        # Same points in the same order, so this is the true point displacement.
        "rmse_m": pcm.rmse(candidate, reference),
    }


def pose_error(gt_source, gt_target, source, target):
    """Error of the source-to-target motion, independent of the map frame."""
    expected = np.linalg.inv(gt_source) @ gt_target
    actual = np.linalg.inv(source) @ target
    error = np.linalg.inv(expected) @ actual
    return {
        "translation_error_m": np.linalg.norm(error[:3, 3]),
        "rotation_error_deg": np.degrees(Rotation.from_matrix(error[:3, :3]).magnitude()),
    }


def write_csv(path, rows):
    columns = ["loop", "source_timestamp", "target_timestamp", "algorithm_id", "status", "points",
               "chamfer_distance_m", "chamfer_algorithm_to_gt_m", "chamfer_gt_to_algorithm_m",
               "hausdorff_distance_m", "precision", "recall", "fscore", "rmse_m",
               "translation_error_m", "rotation_error_deg"]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value:.6f}" if isinstance(value, float) else value
                             for key, value in row.items()})


def write_markdown(path, loops, algorithms, rows, args):
    cells = {(row["loop"], row["algorithm_id"]): row for row in rows}
    aligned = ("Algorithm clouds are moved so that the source poses coincide, so only the error "
               "between source and target counts." if args.alignment == "source" else
               "Algorithm poses are used as they are, so the error of the whole trajectory's "
               "alignment to the ground truth is included.")
    lines = [
        "# Step 10 loop closure comparison", "",
        f"Sections of {args.section_time:g} s around each pose, cut at {args.cut_radius:g} m, "
        f"voxel {args.voxel_size:g} m, precision/recall threshold {args.threshold:g} m. {aligned}", "",
        "Distances are in metres. `no_pose`: the trajectory does not cover the source or target "
        "timestamp. `missing_trajectory`: Step 4 exported no poses.", "",
        "| Loop (source → target) | " + " | ".join(algorithms) + " |",
        "| --- |" + " --- |" * len(algorithms),
    ]
    for loop in loops:
        line = [f"**{loop['loop']}**<br>{loop['source_timestamp']} →<br>{loop['target_timestamp']}"]
        for algorithm in algorithms:
            row = cells[loop["loop"], algorithm]
            line.append(row["status"] if row["status"] != "evaluated" else "<br>".join(
                f"{label}: {row[key]:{spec}}" for key, label, spec in METRICS))
        lines.append("| " + " | ".join(line) + " |")
    with open(path, "w") as handle:
        handle.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("session", help="ground-truth session file")
    parser.add_argument("tum_dir", help="directory with the Step 4 trajectories")
    parser.add_argument("loops_csv", help="loops written by inspect_loops.py")
    parser.add_argument("output_dir")
    parser.add_argument("--algorithm", action="append", required=True, metavar="ID=OUTPUT",
                        help="algorithm id and its output column in algorithms.conf")
    parser.add_argument("--cut-radius", type=float, default=20.0,
                        help="maximum distance of points from their pose [m]")
    parser.add_argument("--section-time", type=float, default=5.0,
                        help="duration of a section, centred on its pose [s]")
    parser.add_argument("--voxel-size", type=float, default=0.05,
                        help="voxel filter of each section, 0 disables it [m]")
    parser.add_argument("--threshold", type=float, default=0.05,
                        help="precision/recall distance [m]")
    parser.add_argument("--max-pose-gap", type=float, default=1.0,
                        help="longest gap between poses that is interpolated [s]")
    parser.add_argument("--alignment", choices=("source", "none"), default="source",
                        help="move each algorithm so its source pose matches the ground truth")
    args = parser.parse_args()
    for option in ("cut_radius", "section_time", "voxel_size", "threshold", "max_pose_gap"):
        value = getattr(args, option)
        if not np.isfinite(value) or value < 0 or (value == 0 and option != "voxel_size"):
            parser.error(f"invalid --{option.replace('_', '-')}: {value}")

    with open(args.loops_csv, newline="") as handle:
        loops = list(csv.DictReader(handle))

    trajectories, problems = {}, {}
    for item in args.algorithm:
        algorithm, output = item.split("=", 1)
        trajectories[algorithm] = None
        path = os.path.join(args.tum_dir, f"output_hdmapping-{output}_trajectory_tum.txt")
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            problems[algorithm] = "missing_trajectory"
            print(f"WARNING: {algorithm}: missing or empty trajectory {os.path.basename(path)}")
            continue
        try:
            trajectories[algorithm] = Trajectory.from_tum(path, BODY_AXES.get(algorithm))
        except ValueError as error:
            problems[algorithm] = "invalid_trajectory"
            print(f"WARNING: {algorithm}: {error}: {os.path.basename(path)}")

    session = Session(args.session)
    os.makedirs(os.path.join(args.output_dir, "loop_clouds"), exist_ok=True)
    rows = []
    for loop in loops:
        times = float(loop["source_timestamp"]), float(loop["target_timestamp"])
        # Filtered once, before being placed, so that every cloud of this loop
        # holds the same points and the filter adds no error of its own.
        (gt_source, source), (gt_target, target) = (
            (pose, voxel_filter(points, args.voxel_size)) for pose, points in
            (session.section(time, args.section_time, args.cut_radius) for time in times))
        folder = os.path.join(args.output_dir, "loop_clouds", f"loop_{loop['loop']}")
        os.makedirs(folder, exist_ok=True)
        placed = apply(gt_source, source), apply(gt_target, target)
        reference = np.concatenate(placed)
        write_cloud(os.path.join(folder, "ground_truth.ply"), *placed)
        print(f"Loop {loop['loop']}: {len(source)} source + {len(target)} target points", flush=True)

        for algorithm, trajectory in trajectories.items():
            row = {"loop": loop["loop"], "source_timestamp": loop["source_timestamp"],
                   "target_timestamp": loop["target_timestamp"], "algorithm_id": algorithm}
            rows.append(row)
            if trajectory is None:
                row["status"] = problems[algorithm]
                continue
            poses = [trajectory.at(time, args.max_pose_gap) for time in times]
            if any(pose is None for pose in poses):
                row["status"] = "no_pose"
                print(f"  {algorithm}: no pose at the source or target timestamp")
                continue
            align = gt_source @ np.linalg.inv(poses[0]) if args.alignment == "source" else np.eye(4)
            placed = apply(align @ poses[0], source), apply(align @ poses[1], target)
            write_cloud(os.path.join(folder, f"{algorithm}.ply"), *placed)
            metrics = {key: float(value) for key, value in
                       evaluate(reference, np.concatenate(placed), args.threshold).items()}
            row.update(status="evaluated", points=len(reference), **metrics,
                       **{key: float(value) for key, value in
                          pose_error(gt_source, gt_target, *poses).items()})
            print(f"  {algorithm}: Chamfer {row['chamfer_distance_m']:.4f} m, "
                  f"F-score {row['fscore']:.4f}, pose error {row['translation_error_m']:.3f} m / "
                  f"{row['rotation_error_deg']:.2f} deg", flush=True)

    write_csv(os.path.join(args.output_dir, "loop_comparison.csv"), rows)
    write_markdown(os.path.join(args.output_dir, "loop_comparison.md"), loops,
                   list(trajectories), rows, args)


if __name__ == "__main__":
    main()
