#!/usr/bin/env python3
import argparse
from pathlib import Path


def count_lines(path):
    with path.open("r", encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def main():
    parser = argparse.ArgumentParser(description="Check KITTI odometry sequence layout for VINS-Fusion.")
    parser.add_argument("sequence", help="Path to KITTI sequence folder, e.g. /path/to/sequences/00")
    args = parser.parse_args()

    seq = Path(args.sequence).expanduser().resolve()
    problems = []

    times = seq / "times.txt"
    calib = seq / "calib.txt"
    image_0 = seq / "image_0"
    image_1 = seq / "image_1"

    for path in [times, calib, image_0, image_1]:
        if not path.exists():
            problems.append(f"missing: {path}")

    if problems:
        print("KITTI layout is NOT ready for VINS-Fusion.")
        for problem in problems:
            print(f"- {problem}")
        return 1

    n_times = count_lines(times)
    left = sorted(image_0.glob("*.png"))
    right = sorted(image_1.glob("*.png"))

    print(f"sequence: {seq}")
    print(f"times.txt lines: {n_times}")
    print(f"image_0 png: {len(left)}")
    print(f"image_1 png: {len(right)}")

    if len(left) != n_times:
        problems.append(f"image_0 count {len(left)} != times.txt lines {n_times}")
    if len(right) != n_times:
        problems.append(f"image_1 count {len(right)} != times.txt lines {n_times}")

    for i in range(min(n_times, 20)):
        name = f"{i:06d}.png"
        if not (image_0 / name).exists():
            problems.append(f"missing left image: image_0/{name}")
            break
        if not (image_1 / name).exists():
            problems.append(f"missing right image: image_1/{name}")
            break

    if problems:
        print("KITTI layout is NOT ready for VINS-Fusion.")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print("KITTI layout looks ready for VINS-Fusion.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
