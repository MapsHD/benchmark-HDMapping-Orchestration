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
