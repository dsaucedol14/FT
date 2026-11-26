#!/bin/bash
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
  echo "Preparando el sistema por primera vez, esto puede tardar un par de minutos..."
  python3 -m venv venv
  ./venv/bin/pip install --upgrade pip > /dev/null
  ./venv/bin/pip install -r requirements.txt
fi

./venv/bin/python app.py
