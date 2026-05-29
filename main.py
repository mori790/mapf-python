from __future__ import annotations

import argparse
from pathlib import Path

from visualizer.app import VisualizerApp
from visualizer.loader import load_scenario


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Visualize Multi-Agent Path Finding solutions.")
    parser.add_argument(
        "--map",
        default="examples/random-32-32-20.txt",
        help="Path to a text map file. '#' is obstacle; '.', spaces, S/G, and digits are free.",
    )
    parser.add_argument(
        "--solution",
        default="examples/random-32-32-20-solution.json",
        help="Path to solution JSON containing agents with start, goal, and path.",
    )
    parser.add_argument("--width", type=int, default=960, help="Initial window width.")
    parser.add_argument("--height", type=int, default=720, help="Initial window height.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scenario = load_scenario(Path(args.map), Path(args.solution))
    VisualizerApp(scenario, (args.width, args.height)).run()


if __name__ == "__main__":
    main()
