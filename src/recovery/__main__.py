"""Run experimental read-only layer tracker."""
import argparse
import logging
import os
from pathlib import Path
from .moonraker import Moonraker
from .checkpoint import Store
from .tracker import Tracker

def main():
    parser = argparse.ArgumentParser(description="Read-only Klipper layer tracker")
    parser.add_argument("--url", default="http://127.0.0.1:7125")
    parser.add_argument("--state", type=Path, default=Path.home()/".local/state/klipper-smart-recovery/checkpoints.json")
    parser.add_argument("--interval", type=float, default=0.5)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    Tracker(Moonraker(args.url, os.environ.get("MOONRAKER_API_KEY")), Store(args.state)).run(args.interval)

if __name__ == "__main__":
    main()
