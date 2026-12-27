![IMG_2050](logo/cenagis.jpeg)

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
![plot](plots/trajectories.png)

## Report from file ~/hdmapping-benchmark/data/tum/ape_table_github.md
### APE (Absolute Pose Error)
| method | max | mean | median | min | rmse | sse | std |
| ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- | ------------- |
| BIEVR-LIO | 0.082964 | 0.030741 | 0.031274 | 0.004515 | 0.033779 | 0.572786 | 0.014001 |
| D-LIO | 6.176987 | 3.307869 | 2.843471 | 0.593113 | 3.550247 | 5432.432507 | 1.289286 |
| DALI_SLAM | 0.083093 | 0.037603 | 0.036844 | 0.004941 | 0.041212 | 0.660688 | 0.016866 |
| EllipseLIO | 0.068775 | 0.031110 | 0.030611 | 0.006917 | 0.032379 | 2.091526 | 0.008974 |
| FMCW-LIO | 0.248051 | 0.053738 | 0.042056 | 0.005592 | 0.066856 | 2.243773 | 0.039773 |
| HDMapping_LIO | 0.082734 | 0.031376 | 0.027222 | 0.002526 | 0.035435 | 10.045317 | 0.016469 |
| HDMapping_LIO_lite | 0.079533 | 0.028272 | 0.023623 | 0.001681 | 0.032281 | 8.315660 | 0.015581 |
| LIO-SAM | 138.791533 | 84.643188 | 79.089729 | 56.787632 | 89.199139 | 1989121.594018 | 28.142798 |
| MAP_LIO | 0.105177 | 0.035654 | 0.036563 | 0.001703 | 0.040422 | 0.816962 | 0.019045 |
| NV-LIOM | - | - | - | - | - | - | - |
| PIN-SLAM | 10.466642 | 4.117212 | 3.843205 | 1.786594 | 4.452397 | 9931.743235 | 1.694818 |
| SE3-LIO | 0.650925 | 0.241551 | 0.219098 | 0.048339 | 0.278306 | 38.727112 | 0.138229 |
| SR-LIO | 0.066137 | 0.022170 | 0.021456 | 0.001796 | 0.024587 | 0.512626 | 0.010630 |
| Voxel-SLAM | 0.080606 | 0.031052 | 0.029993 | 0.002709 | 0.034334 | 0.572911 | 0.014650 |
| c3p-voxelmap | 13.225511 | 8.732645 | 9.219492 | 1.231592 | 9.329499 | 43606.817146 | 3.283362 |
| ct-icp | - | - | - | - | - | - | - |
| dlio | 0.611257 | 0.175595 | 0.165113 | 0.012808 | 0.196466 | 193.148974 | 0.088121 |
| dlo | 0.611633 | 0.050275 | 0.042219 | 0.003945 | 0.064167 | 2.046372 | 0.039874 |
| fast-lio | 0.202070 | 0.050457 | 0.043367 | 0.003472 | 0.062327 | 1.394602 | 0.036589 |
| faster-lio | - | - | - | - | - | - | - |
| floam | 3.114134 | 1.405069 | 1.233264 | 0.191815 | 1.577504 | 1244.258898 | 0.717147 |
| form | 3.372497 | 1.243555 | 1.173250 | 0.469706 | 1.366258 | 923.997121 | 0.565891 |
| fr-lio | - | - | - | - | - | - | - |
| genz | 0.775800 | 0.082780 | 0.057733 | 0.003993 | 0.116692 | 6.808461 | 0.082246 |
| genz-lio | 1.094818 | 0.448372 | 0.434863 | 0.039081 | 0.497613 | 124.304678 | 0.215827 |
| glass-lio | 1.251054 | 0.364343 | 0.288519 | 0.040406 | 0.428128 | 87.431050 | 0.224828 |
| glim | 0.258912 | 0.098686 | 0.095485 | 0.011876 | 0.112915 | 6.374848 | 0.054870 |
| hp2-slam | 2.340908 | 1.157259 | 1.274177 | 0.129531 | 1.204407 | 726.748326 | 0.333688 |
| i2ekf-lo | - | - | - | - | - | - | - |
| ig-lio | 4.670120 | 0.704882 | 0.596018 | 0.249787 | 0.915269 | 419.696147 | 0.583830 |
| kiss | 3.208897 | 0.879638 | 0.711832 | 0.289246 | 0.979874 | 474.315666 | 0.431729 |
| kiss-slam | 3.387391 | 0.900381 | 0.726498 | 0.275453 | 1.009255 | 510.316838 | 0.455971 |
| lego-loam | - | - | - | - | - | - | - |
| lidar-odometry-ros | 0.703844 | 0.228801 | 0.222310 | 0.033660 | 0.257313 | 32.575422 | 0.117730 |
| lio-ekf | 18.989232 | 7.534769 | 7.020954 | 2.125191 | 8.168167 | 32959.166377 | 3.153763 |
| loam-livox * | 17.602643 | 9.607838 | 13.308740 | 0.000000 | 11.453071 | 197021.584042 | 6.233961 |
| log-lio2 | 15627.879484 | 4558.834806 | 3414.674846 | 1042.357145 | 5614.428409 | 15760903181.712854 | 3277.015651 |
| mm-lins | 0.126658 | 0.053199 | 0.049296 | 0.009527 | 0.058461 | 1.705414 | 0.024240 |
| mola | 0.170698 | 0.058275 | 0.051781 | 0.016254 | 0.062901 | 1.543039 | 0.023675 |
| pelorus | 0.063935 | 0.014921 | 0.013164 | 0.001123 | 0.018118 | 0.164789 | 0.010278 |
| point-lio | - | - | - | - | - | - | - |
| pv-lio | 1.110002 | 0.267252 | 0.210431 | 0.036330 | 0.333357 | 55.674483 | 0.199256 |
| r-voxelmap | 1.138762 | 0.866256 | 0.941725 | 0.120904 | 0.879544 | 387.572447 | 0.152308 |
| resple | 3.171634 | 0.962195 | 0.687675 | 0.117763 | 1.208361 | 645.379745 | 0.730970 |
| resple2 | 0.391816 | 0.178832 | 0.166207 | 0.068119 | 0.192437 | 31.736311 | 0.071069 |
| rko-lio | 1.003856 | 0.344621 | 0.332837 | 0.089677 | 0.385105 | 74.301345 | 0.171880 |
| slict | 6.057869 | 2.157801 | 1.637729 | 0.762416 | 2.518606 | 177.614511 | 1.298949 |
| super-lio * | 15.141112 | 8.547889 | 11.270285 | 0.000000 | 10.470433 | 47579.404864 | 6.046781 |
| superOdom | 0.353768 | 0.130974 | 0.120779 | 0.007651 | 0.148346 | 53.783824 | 0.069658 |
| vina-slam | 0.135169 | 0.041538 | 0.040799 | 0.004012 | 0.045147 | 1.023216 | 0.017687 |
| voxel-map | 18.913352 | 9.364273 | 8.381108 | 1.391161 | 10.532371 | 49142.365079 | 4.820916 |

# More info
Our paper about benchmark
- https://www.sciencedirect.com/science/article/pii/S2352711026003146

To cite benchmark suite please use as follows:
```
@article{BEDKOWSKI2026102822,
title = {MapsHD: A benchmark suite for LiDAR odometry frameworks},
journal = {SoftwareX},
volume = {35},
pages = {102822},
year = {2026},
issn = {2352-7110},
doi = {https://doi.org/10.1016/j.softx.2026.102822},
url = {https://www.sciencedirect.com/science/article/pii/S2352711026003146},
author = {Janusz Bȩdkowski and Michał Pełka and Karol Majek and Marcin Matecki and Adrian Radulescu and Charles Hamesse and Ethan Decleyn and Przemysław Lekston and Tomasz Owerko and Przemysław Kuras and Michał Ciszewski and Jakub Kolecki and Karolina Tomaszkiewicz and Łukasz Ambroziński and Joanna Koszyk and Bartosz Hyla and Karolina Pargieła and Anna Malczewska and Tomasz Lipecki and Artur Adamek and Bartosz Mitka and Klapa Przemysław and Pelagia Gawronek and Martin Mokros and Jozef Výboštok and Juliána Chudá and Michal Skladan and Carlos Cabo and Kim André Anstensen and Craciun Daniel-Marian and Antun Jakopec and Michal Wlasiuk and Kornel Mrozowski and Maksymilian Kulicki and Krzysztof Stereńczak and Oskar Bartosz and Jakub Markiewicz and Sławomir Łapiński and Adam Kostrzewa and Mariana Campos and Machi Zawidzki and Jacek Szklarski and Rami Faraj and Loris Redovniković and Jurica Jagetić and Samer Karam and Răzvan Dumbravă and Milosz Mielcarek and Grzegorz Krok and Michal Laszkowski and Jaroslaw Wajs and Jakub Chudziński},
keywords = {LiDAR odometry, LiDAR-inertial odometry, Benchmarking},
abstract = {This paper describes a software toolbox for LiDAR (Light Detection and Ranging) and LiDAR-Inertial Odometry qualitative and quantitative evaluation. We provide software as https://github.com/MapsHD organization with all necessary information at https://github.com/MapsHD/HDMapping. Our software contributions are a) ground truth data processing tool, b) dockerized state-of-the-art LO and LIO algorithms, c) multi-session data registration to common coordinate system, d) Absolute Pose Error (APE) and Relative Pose Error (RPE) metrics, e) import/export tools for easier 3D data handling and visualizing, e.g., in Cloud Compare software. This software is compatible with ROS1 (Robot Operating System) and ROS2 data formats. We show an example benchmark of LeGO-LOAM, LIO-SAM, FAST-LIO, DLO, VoxelMap, Faster-LIO, KISS-ICP, CT-ICP, SLICT, DLIO, GLIM, iG-LIO, LIO-EKF, I2EKF-LO, GenZ-ICP, RESPLE, odometry_ros_wrapper, Point-LIO, and LOAM-Livox algorithms. For all experiments we provide movies. The contribution of the paper is software-oriented LO/LIO algorithm benchmark suite. The novelty lies in the integration of multiple benchmarking steps into a unified framework, thus overall effort needed for qualitative and quantitative evaluation is reduced.}
}
```

