#!/usr/bin/env python3
"""Main QA experiment. The original human/LLM comparison is in legacy_experiment.py."""
import sys
from qa.assist import main

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
