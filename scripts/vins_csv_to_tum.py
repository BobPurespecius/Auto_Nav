#!/usr/bin/env python3
import argparse
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert VINS-Fusion vio.csv to evo TUM trajectory format."
    )
    parser.add_argument("input", help="VINS-Fusion vio.csv")
    parser.add_argument("output", nargs="?", help="Output TUM trajectory file")
    return parser.parse_args()


def main():
    args = parse_args()
    input_path = Path(args.input).expanduser()
    output_path = Path(args.output).expanduser() if args.output else input_path.with_suffix(".tum.txt")

    written = 0
    with input_path.open("r", encoding="utf-8") as src, output_path.open("w", encoding="utf-8") as dst:
        for line_number, line in enumerate(src, 1):
            values = [item.strip() for item in line.strip().split(",") if item.strip()]
            if len(values) < 8:
                continue
            timestamp_ns, tx, ty, tz, qw, qx, qy, qz = values[:8]
            timestamp_s = int(timestamp_ns) / 1e9
            dst.write(f"{timestamp_s:.9f} {tx} {ty} {tz} {qx} {qy} {qz} {qw}\n")
            written += 1

    print(f"wrote {written} poses to {output_path}")


if __name__ == "__main__":
    main()
