#!/usr/bin/env bash
# Modele Blendera → scena pilotażu → mapy światła → GLB. Użycie: zbuduj_modele.sh [modele] [scena] [salon] [dzienna] [sypialnia] [zewn] [glb]; bez argumentów całość (ok. 1,5 h, głównie wypał).
# Wymaga BLENDER (ścieżka do blender.exe). Pliki .blend poprawione ręcznie nie są nadpisywane.
set -e
cd "$(dirname "$0")/blender"
: "${BLENDER:?ustaw BLENDER na ścieżkę blender.exe}"
PY=../../../.venv/Scripts/python.exe
export BLENDER_USER_RESOURCES="${BLENDER_USER_RESOURCES:-$(mktemp -d)}"
b() { "$BLENDER" -b --factory-startup -P "$1" -- "${@:2}" | grep -E "MODEL|UV1|SCENA|GLB|KONIEC|rror" || true; }
K="${*:-modele scena salon dzienna sypialnia zewn glb}"
[[ $K == *modele* ]] && { $PY -X utf8 dane_sceny.py; b modele_osprzet.py; for s in salon dzienna sypialnia elewacja stolarka taras rabata ogrod; do b modele_$s.py; done; for s in gabinet lazienka wc hol garaz techniczne pralnia; do b sceny_pokoi.py $s; done; for s in $($PY -X utf8 -c "import strefy; print(*(m.split('/')[-1] for q in strefy.STREFY.values() if 'auto' in q for m in q['modele']))" | tr -d "\r"); do b modele_pokoje.py $s; done; }
[[ $K == *scena* ]] && b scena.py
for p in $($PY -X utf8 -c "import strefy; print(*strefy.STREFY)" | tr -d "\r"); do if [[ $K == *$p* ]]; then b piecz.py $p niebo; b piecz.py $p lampy; fi; done
[[ $K == *zewn* ]] && b piecz.py zewn niebo 128 2048
[[ $K == *glb* ]] && { b eksport_glb.py pilot; b eksport_glb.py flora; }
$PY -X utf8 ../lm_koduj.py
