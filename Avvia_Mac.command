#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 -c 'import sys; assert sys.version_info >= (3,11), "Serve Python 3.11 o successivo"'
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt
exec .venv/bin/python -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
