#!/usr/bin/env bash
set -e
python3 main.py --drawing all --out output
python3 tests/quality_check.py
printf "\nГотово. Файли створено у папці output.\n"
