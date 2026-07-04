#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

import cv2
import rosbag
import rospy
from cv_bridge import CvBridge
from geometry_msgs.msg import PointStamped
from sensor_msgs.msg import Imu


def stamp_from_ns(ns_text):
    ns = int(ns_text)
    return rospy.Time(ns // 1000000000, ns % 1000000000)


def load_camera_rows(csv_path):
    rows = []
    with csv_path.open(newline="") as f:
        reader = csv.reader(line for line in f if not line.startswith("#"))
        for timestamp, filename in reader:
            rows.append((int(timestamp), filename))
    return rows


def load_numeric_rows(csv_path):
    rows = []
    with csv_path.open(newline="") as f:
        reader = csv.reader(line for line in f if not line.startswith("#"))
        for row in reader:
            rows.append((int(row[0]), [float(x) for x in row[1:]]))
    return rows


def image_to_mono8(path):
    image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise RuntimeError("failed to read image: {}".format(path))
    if image.dtype == "uint8":
        return image
    return cv2.convertScaleAbs(image, alpha=255.0 / 65535.0)


def write_image(bag, bridge, topic, dataset_dir, cam_name, timestamp_ns, filename):
    image_path = dataset_dir / "mav0" / cam_name / "data" / filename
    image = image_to_mono8(image_path)
    msg = bridge.cv2_to_imgmsg(image, encoding="mono8")
    msg.header.stamp = stamp_from_ns(timestamp_ns)
    msg.header.frame_id = cam_name
    bag.write(topic, msg, msg.header.stamp)


def write_imu(bag, timestamp_ns, values):
    msg = Imu()
    msg.header.stamp = stamp_from_ns(timestamp_ns)
    msg.header.frame_id = "imu0"
    msg.angular_velocity.x = values[0]
    msg.angular_velocity.y = values[1]
    msg.angular_velocity.z = values[2]
    msg.linear_acceleration.x = values[3]
    msg.linear_acceleration.y = values[4]
    msg.linear_acceleration.z = values[5]
    bag.write("/imu0", msg, msg.header.stamp)


def write_mocap_position(bag, timestamp_ns, values):
    msg = PointStamped()
    msg.header.stamp = stamp_from_ns(timestamp_ns)
    msg.header.frame_id = "world"
    msg.point.x = values[0]
    msg.point.y = values[1]
    msg.point.z = values[2]
    bag.write("/leica/position", msg, msg.header.stamp)


def main():
    parser = argparse.ArgumentParser(
        description="Convert a TUM VI EuRoC-style folder to a VINS-Fusion-friendly rosbag."
    )
    parser.add_argument("dataset", type=Path, help="Path such as dataset-room1_512_16")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output bag path. Defaults to <dataset>/<dataset-name>.bag",
    )
    parser.add_argument(
        "--no-mocap",
        action="store_true",
        help="Do not include /leica/position ground-truth position messages.",
    )
    args = parser.parse_args()

    dataset = args.dataset.resolve()
    output = args.output.resolve() if args.output else dataset / (dataset.name + ".bag")

    cam0 = load_camera_rows(dataset / "mav0" / "cam0" / "data.csv")
    cam1 = load_camera_rows(dataset / "mav0" / "cam1" / "data.csv")
    imu = load_numeric_rows(dataset / "mav0" / "imu0" / "data.csv")
    mocap = [] if args.no_mocap else load_numeric_rows(dataset / "mav0" / "mocap0" / "data.csv")

    events = []
    events.extend((ts, "cam0", filename) for ts, filename in cam0)
    events.extend((ts, "cam1", filename) for ts, filename in cam1)
    events.extend((ts, "imu", values) for ts, values in imu)
    events.extend((ts, "mocap", values) for ts, values in mocap)
    events.sort(key=lambda item: item[0])

    output.parent.mkdir(parents=True, exist_ok=True)
    bridge = CvBridge()
    with rosbag.Bag(str(output), "w") as bag:
        for i, (timestamp_ns, kind, payload) in enumerate(events, 1):
            if kind == "cam0":
                write_image(bag, bridge, "/cam0/image_raw", dataset, "cam0", timestamp_ns, payload)
            elif kind == "cam1":
                write_image(bag, bridge, "/cam1/image_raw", dataset, "cam1", timestamp_ns, payload)
            elif kind == "imu":
                write_imu(bag, timestamp_ns, payload)
            elif kind == "mocap":
                write_mocap_position(bag, timestamp_ns, payload)
            if i % 5000 == 0:
                print("wrote {}/{} messages".format(i, len(events)))

    print("wrote rosbag: {}".format(output))


if __name__ == "__main__":
    main()
