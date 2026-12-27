# benchmark-HDMapping-Orchestration

# branch FORENSICS-LIO-DATASET

### dataset source:
[https://zenodo.org/records/25446446](https://zenodo.org/records/25695095)

![IMG_2050](dataset_photos/IMG_2050.jpeg)
![top_view_gt](dataset_photos/top_view_gt.png)
![top_view_trajectory_hand_held](dataset_photos/top_view_trajectory_hand_held.png)
![top_view_trajectory_shoulder](dataset_photos/top_view_trajectory_shoulder.png)
![top_view_trajectory_k9](dataset_photos/top_view_trajectory_k9.png)

# Step 1 (download data)
Download first trial [https://zenodo.org/records/21318128/files/calibration-room.7z?download=1](https://zenodo.org/records/25695095/files/hand_held.7z?download=1) (You can do similar step for all other trials) 

# Step 2 (prepare data)
Unpack hand_held.7z (later on You can do similar for k9.7z, shoulder.7z)

You should see following data structure for hand_held data collection:

```FORENSICS-LIO-DATASET (single scenario) data structure
<root folder>/
├── hand_held
│   ├──HDMapping_GroundTruth
│   │   ├──all_tum_files
│   │   │   ├──gt_trajectory_tum_arm_uncertainty_montecarlo.txt (estimated uncertainty 'montecarlo method')
│   │   │   └─gt_trajectory_tum.txt (trajectory in TUM format)
│   │   └──lio_result_0 (mobile mapping ground truth as session for 'multi_view_tls_registration_step_2' tool)
│   │       ├── ...
│   │       ├── ...
│   │       └── ...
│   ├──HDMapping_Raw (raw data in format of data https://github.com/MapsHD/HDMapping)
│   │   ├──imu0005.csv
│   │   ├──imu0006.csv
│   │   ├──imu0007.csv
│   │   ├──...
│   │   ├──...
│   │   ├──lidar0005.laz
│   │   ├──lidar0006.laz
│   │   ├──lidar0007.laz
│   │   ├──...
│   │   └──...
│   ├──TLS_GroundTruth
│   │    ├──newSession.mjs (ground truth as session for 'multi_view_tls_registration_step_2' tool)
│   │    └──tls-gt-exported-to-global.laz (ground truth point cloud)
│   ├──top_view_gt.png
│   ├──top_view_trajectory.png
│   └──project_ground_truth.mjp (project file for 'multi_session_registration_step_3' tool)
├── k9
│   ├── ...
│   ├── ...
│   └── ...
└── shoulder
   ├── ...
   ├── ...
   └── ...
```

## Create worskpace folder and copy raw data (in HDMapping format)
open new terminal
```shell
mkdir -p ~/hdmapping-benchmark/data/raw
cd ~/hdmapping-benchmark/data/raw
cp ~/Downloads/hand_held/HDMapping_Raw/* .
```

## Convert data to ROS1 format
open new terminal
```shell
cd ~/hdmapping-benchmark
git clone https://github.com/MapsHD/mandeye_to_bag.git --recursive
cd ~/hdmapping-benchmark/mandeye_to_bag
docker build -t mandeye-ws_noetic --target ros1 .
docker build -t mandeye-ws_humble --target ros2 .
./mandeye-convert.sh '/home/janusz/hdmapping-benchmark/data/raw' '/home/janusz/hdmapping-benchmark/data/raw/ros1' hdmapping-to-ros1
mv ~/hdmapping-benchmark/data/raw/ros1/raw ../data/reg-1.bag 
```

You should see following folders
```
<~hdmapping-benchmark/data>/
├── raw (folder with raw hdmapping data)
└── reg-1.bag (bugfile for ROS1 - Robot Operating System 1)
```

# Step 3 (run benchmark)
open new terminal
```shell
cd ~/hdmapping-benchmark
git clone https://github.com/MapsHD/benchmark-HDMapping-Orchestration.git
cd benchmark-HDMapping-Orchestration
git checkout FORENSICS-LIO-DATASET
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/prepare_data_step1/prepare_data_step1.sh 
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/prepare_data_step1/mandeye-convert.sh 
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/prepare_data_step1/livox_bag.sh 
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/clone_github_repositories_step2/clone_github_repositories_step2.sh
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/run_benchmark_step3/run_benchmark_step3.sh
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/conversion_tum_step4/run_tum_step4.sh
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/evo_step5/tum-to-latex_step5.sh
chmod +x ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/start_benchmark.sh
cp ~/Downloads/hand_held/HDMapping_GroundTruth/all_tum_files/gt_trajectory_tum.txt ./conversion_tum_step4
cd ./conversion_tum_step4
mv gt_trajectory_tum.txt ground_truth.tum
```
Check if You have following data
```

<~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/conversion_tum_step4>/
├──Dockerfile
├──ground_truth.tum (this one can be missing --> it should be copied from ~/Downloads/hand_held/HDMapping_GroundTruth/all_tum_files/)
├──run_tum_step4.sh
└──save_to_tum.py
```

open new terminal
```shell
cd ~/hdmapping-benchmark/benchmark-HDMapping-Orchestration
~/hdmapping-benchmark/benchmark-HDMapping-Orchestration/start_benchmark.sh
```

# Step 4 (results for qualitative and quantitative inetpretation)
You should expect following results
```
<~/hdmapping-benchmark/data/tum>/
├──ape_table_github.md (Absolute Pose Error for github readme)
├──ground_truth.tum (ground truth trajectory in TUM format, [ts x y z qx qy qz qw])
├──image.png (plot of all trajectories)
├──output_hdmapping-BIEVR-LIO_trajectory_tum.txt (trajectory BIEVR-LIO in TUM format)
├──output_hdmapping-c3p-voxelmap_trajectory_tum.txt (trajectory c3p-voxelmap in TUM format)
├──output_hdmapping-ct-icp_trajectory_tum.txt (trajectory ct-icp in TUM format)
├──output_hdmapping-DALI_SLAM_trajectory_tum.txt (...)
├──output_hdmapping-dlio_trajectory_tum.txt
├──output_hdmapping-D-LIO_trajectory_tum.txt
├──output_hdmapping-dlo_trajectory_tum.txt
├──output_hdmapping-EllipseLIO_trajectory_tum.txt
├──output_hdmapping-faster-lio_trajectory_tum.txt
├──output_hdmapping-fast-lio_trajectory_tum.txt
├──output_hdmapping-form_trajectory_tum.txt
├──output_hdmapping-genz_trajectory_tum.txt
├──output_hdmapping-glim_trajectory_tum.txt
├──output_hdmapping-i2ekf-lo_trajectory_tum.txt
├──output_hdmapping-ig-lio_trajectory_tum.txt
├──output_hdmapping-kiss_trajectory_tum.txt
├──output_hdmapping-lego-loam_trajectory_tum.txt
├──output_hdmapping-lidar-odometry-ros_trajectory_tum.txt
├──output_hdmapping-lio-ekf_trajectory_tum.txt
├──output_hdmapping-log-lio2_trajectory_tum.txt
├──output_hdmapping-mm-lins_trajectory_tum.txt
├──output_hdmapping-nv-liom_trajectory_tum.txt
├──output_hdmapping-point-lio_trajectory_tum.txt
├──output_hdmapping-SE3-LIO_trajectory_tum.txt
├──output_hdmapping-slict_trajectory_tum.txt
├──output_hdmapping-super-lio_trajectory_tum.txt
├──output_hdmapping-superOdom_trajectory_tum.txt
├──output_hdmapping-Voxel-SLAM_trajectory_tum.txt
├──overlap_results.md (trajectory completness for github readme)
├──overlap_results.tex (trajectory completness in latex)
...
...
├──rpe_table_github.md (Relative Pose Error for github readme)
├──table_ape.csv (Absolute Pose Error in csv table)
├──table_ape.tex (Absolute Pose Error for latex)
├──table_rpe.csv (Relative Pose Error in csv table)
└──table_rpe.tex (Relative Pose Error for latex)
```

## Plot of trajectories from file ~/hdmapping-benchmark/data/tum/image.png
![plot](plots/image-HUMANOID-LIO-DATASET.png)

