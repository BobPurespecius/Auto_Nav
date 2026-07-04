# Auto_Nav

This repository contains helper scripts and small output files for running VINS-Fusion on EuRoC, KITTI, and TUM VI datasets.

Raw datasets are **not included**. Large files such as ROS bags, KITTI images, TUM VI images, point clouds, zip/tar archives, and downloaded web assets are ignored by `.gitignore`.

## Expected Environment

- Ubuntu + ROS Noetic
- VINS-Fusion located at `/home/bob/catkin_ws/src/VINS-Fusion`
- Workspace built with `catkin_make`
- Experiment working directory: `/home/bob/Nav_Hw`

Before running experiments:

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
cd /home/bob/Nav_Hw
mkdir -p output
```

## Scripts

### `scripts/check_kitti_odometry.py`

Checks whether a KITTI odometry sequence folder is ready for VINS-Fusion.

It verifies:

- `times.txt`
- `calib.txt`
- `image_0/`
- `image_1/`
- matching image count and timestamp count
- expected image names such as `000000.png`

Usage:

```bash
python3 scripts/check_kitti_odometry.py /home/bob/Nav_Hw/00
```

### `scripts/tumvi_to_bag.py`

Converts a TUM VI EuRoC-style folder into a ROS bag that VINS-Fusion can play like EuRoC.

It publishes:

```text
/cam0/image_raw
/cam1/image_raw
/imu0
/leica/position
```

Usage:

```bash
python3 scripts/tumvi_to_bag.py dataset-room1_512_16 -o dataset-room1_512_16/dataset-room1_512_16.bag
```

### `scripts/run_tumvi_room1.sh`

Runs the TUM VI `dataset-room1_512_16` experiment. If the converted bag does not exist, it creates it first.

Usage:

```bash
./scripts/run_tumvi_room1.sh
```

Logs are written to `logs/`. VINS output is written to `output/`.

### `scripts/vins_csv_to_tum.py`

Converts VINS-Fusion `vio.csv` to evo TUM trajectory format.

VINS format:

```text
timestamp,px,py,pz,qw,qx,qy,qz,vx,vy,vz,
```

TUM format:

```text
timestamp tx ty tz qx qy qz qw
```

Usage:

```bash
python3 scripts/vins_csv_to_tum.py output/vio.csv output/vio_tum.txt
```

Plot with evo:

```bash
rm -f output/vio_tum_plot.pdf
evo_traj tum output/vio_tum.txt --plot_mode xyz --save_plot output/vio_tum_plot.pdf
```

### `scripts/clear_rviz_cache_check.sh`

Backs up RViz/Mesa cache files to help check whether repeated RViz crashes are caused by graphics cache or persistent RViz state.

Usage:

```bash
./scripts/clear_rviz_cache_check.sh
```

## EuRoC Usage

Start RViz:

```bash
roslaunch vins vins_rviz.launch
```

Run one of the EuRoC modes:

```bash
rosrun vins vins_node ~/catkin_ws/src/VINS-Fusion/config/euroc/euroc_mono_imu_config.yaml
rosrun vins vins_node ~/catkin_ws/src/VINS-Fusion/config/euroc/euroc_stereo_imu_config.yaml
rosrun vins vins_node ~/catkin_ws/src/VINS-Fusion/config/euroc/euroc_stereo_config.yaml
```

Play a bag:

```bash
rosbag play /home/bob/Nav_Hw/MH_01_easy/MH_01_easy.bag
```

Save output before the next run overwrites it:

```bash
cp output/vio.csv output/MH_01_easy_stereo_imu.csv
```

## KITTI Odometry Usage

Check the sequence first:

```bash
python3 scripts/check_kitti_odometry.py /home/bob/Nav_Hw/00
```

Run KITTI odometry:

```bash
rosrun vins kitti_odom_test \
  ~/catkin_ws/src/VINS-Fusion/config/kitti_odom/kitti_config00-02.yaml \
  /home/bob/Nav_Hw/00/
```

Outputs:

```text
output/vio.csv
output/vio.txt
```

## KITTI GPS Fusion Usage

KITTI GPS Fusion uses KITTI raw data, not KITTI odometry `sequences/00` data.

Example:

```bash
rosrun vins kitti_gps_test \
  ~/catkin_ws/src/VINS-Fusion/config/kitti_raw/kitti_10_03_config.yaml \
  /home/bob/Nav_Hw/2011_10_03_drive_0027_sync
```

Use a config matching the KITTI raw date whenever possible.

## TUM VI Usage

Convert manually:

```bash
python3 scripts/tumvi_to_bag.py dataset-room1_512_16 -o dataset-room1_512_16/dataset-room1_512_16.bag
```

Or run directly:

```bash
./scripts/run_tumvi_room1.sh
```

## Output Files

Output files are stored in `output/`. The repository may keep small CSV/TXT result files, for example:

```text
output/vio.csv
output/vio.txt
output/vio_euroc_easy.csv
output/vio_euroc_medium.csv
output/vio_euroc_difficult.csv
output/vio_kitti00.csv
output/vio_tumvi.csv
```

VINS-Fusion overwrites `output/vio.csv` on each run. Copy it after every experiment if you want to keep separate results.
