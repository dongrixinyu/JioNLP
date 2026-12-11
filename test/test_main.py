# -*- coding=utf-8 -*-
"""Unified test entry point.

Prefer running `./run_test.sh` or `pytest` from the repository root.
Running `python test/test_main.py` also forwards to pytest with full
test discovery and proper exit codes.
"""

import os
import sys

import pytest


def main():
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if root_dir not in sys.path:
        sys.path.insert(0, root_dir)
    args = sys.argv[1:] or [os.path.join(root_dir, 'test')]
    return pytest.main(args)


if __name__ == '__main__':
    sys.exit(main())
