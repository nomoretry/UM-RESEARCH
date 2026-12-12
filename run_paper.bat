@echo off
rem Rebuild and check the paper's tables and figures from the published results.
rem Run from the repository root of a git clone, inside a Python 3.12 virtual environment.
python -m pip install -r requirements-milp.txt -r studies/fleet-service/paper/requirements.txt || exit /b 1
python -B studies/fleet-service/paper/reproduce.py || exit /b 1
python -B studies/fleet-service/paper/check_sources.py || exit /b 1
python -B -m pytest -q -p no:cacheprovider tests/test_paper_outputs.py tests/test_paper_reproduction.py || exit /b 1
