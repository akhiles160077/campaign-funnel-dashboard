#!/bin/bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 -m streamlit run "$HERE/app.py" --server.port 8501 