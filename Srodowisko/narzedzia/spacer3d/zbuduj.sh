#!/usr/bin/env bash
# Pełne odtworzenie spaceru 3D: siatki → pakowanie → jeden HTML. Pierwszy przebieg po zmianie IFC trwa ok. 3 min.
set -e
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python.exe
[ -d node_modules ] || npm ci
$PY -X utf8 eksport_ogrod.py
$PY -X utf8 eksport_dom.py
$PY -X utf8 kontrola.py
$PY -X utf8 blender/dane_sceny.py
$PY -X utf8 lm_koduj.py smart
node pakuj.mjs
node pieczenie.mjs
node paczki.mjs
node zloz.mjs
