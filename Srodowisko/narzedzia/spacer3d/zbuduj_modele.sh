#!/usr/bin/env bash
# Modele Blendera → scena pilotażu → mapy światła → GLB. Użycie: zbuduj_modele.sh [modele] [scena] [salon] [zewn] [glb]; bez argumentów całość (ok. 15 min, w tym wypał 7 min).
# Wymaga BLENDER (ścieżka do blender.exe). Pliki .blend poprawione ręcznie nie są nadpisywane.
set -e
cd "$(dirname "$0")/blender"
: "${BLENDER:?ustaw BLENDER na ścieżkę blender.exe}"
PY=../../../.venv/Scripts/python.exe
export BLENDER_USER_RESOURCES="${BLENDER_USER_RESOURCES:-$(mktemp -d)}"
b() { "$BLENDER" -b --factory-startup -P "$1" -- "${@:2}" | grep -E "MODEL|UV1|SCENA|GLB|KONIEC|rror" || true; }
K="${*:-modele scena salon zewn glb}"
[[ $K == *modele* ]] && { $PY -X utf8 dane_sceny.py; for s in salon elewacja stolarka taras rabata; do b modele_$s.py; done; }
[[ $K == *scena* ]] && b scena.py
[[ $K == *salon* ]] && { b piecz.py salon niebo 256 2048; b piecz.py salon lampy 256 2048; }
[[ $K == *zewn* ]] && b piecz.py zewn niebo 128 2048
[[ $K == *glb* ]] && { b eksport_glb.py pilot; b eksport_glb.py flora; }
$PY -X utf8 ../lm_koduj.py
