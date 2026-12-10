"""Export dashboard marts as portable Power BI inputs."""
import argparse
from pathlib import Path

from hotel.data import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("exports"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    marts, audit = build(args.seed)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, frame in {**marts, "quality": audit}.items():
        frame.to_csv(args.output / f"{name}.csv", index=False, date_format="%Y-%m-%d")
        print(f"{name}: {len(frame):,} rows")


if __name__ == "__main__":
    main()
