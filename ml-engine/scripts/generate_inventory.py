"""Convenience script to regenerate dataset inventory."""
import sys
from data_acquisition.pipeline import main

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--all", "--inventory-only"]
    main()
