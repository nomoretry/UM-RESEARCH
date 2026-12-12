#!/bin/sh
# Rebuild and check the paper's tables and figures from the published results.
# Run from the repository root of a git clone, inside a Python 3.12 virtual environment.
set -e
python -m pip install -r requirements-milp.txt -r studies/fleet-service/paper/requirements.txt
python -B studies/fleet-service/paper/reproduce.py
python -B studies/fleet-service/paper/check_sources.py
python -B -m pytest -q -p no:cacheprovider tests/test_paper_outputs.py tests/test_paper_reproduction.py
