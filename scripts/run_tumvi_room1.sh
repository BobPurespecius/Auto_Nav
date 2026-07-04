#!/usr/bin/env bash
set -euo pipefail

DATASET="${1:-/home/bob/Nav_Hw/dataset-room1_512_16}"
BAG="${2:-${DATASET}/dataset-room1_512_16.bag}"
CONFIG="/home/bob/catkin_ws/src/VINS-Fusion/config/tumvi_room1/tumvi_room1_stereo_imu_config.yaml"
OUTPUT_DIR="/home/bob/Nav_Hw/output"
LOG_DIR="/home/bob/Nav_Hw/logs"

source /opt/ros/noetic/setup.bash
source /home/bob/catkin_ws/devel/setup.bash

mkdir -p "$OUTPUT_DIR" "$LOG_DIR"

if [ ! -f "$BAG" ]; then
  python3 /home/bob/Nav_Hw/scripts/tumvi_to_bag.py "$DATASET" -o "$BAG"
fi

PIDS=()
cleanup() {
  for pid in "${PIDS[@]}"; do
    kill "$pid" 2>/dev/null || true
  done
}
trap cleanup EXIT

if ! rostopic list >/dev/null 2>&1; then
  roscore >"$LOG_DIR/tumvi_room1_roscore.log" 2>&1 &
  PIDS+=("$!")
  sleep 2
fi

roslaunch vins vins_rviz.launch >"$LOG_DIR/tumvi_room1_rviz.log" 2>&1 &
PIDS+=("$!")
sleep 2

rosrun vins vins_node "$CONFIG" >"$LOG_DIR/tumvi_room1_vins.log" 2>&1 &
PIDS+=("$!")
sleep 2

rosbag play "$BAG"
