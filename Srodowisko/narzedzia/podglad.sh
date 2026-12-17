#!/usr/bin/env bash
# Szybki podgląd: podglad.sh V01,V02 [próbki] [szerokość]
cd /c/Projects/Bagnowka/Srodowisko; R="C:/Projects/Bagnowka/Pilotaz strefa dzienna/_robocze"
BL="/c/Users/dutki/AppData/Local/Programs/Blender 5.2 LTS/blender-5.2.5-windows-x64/blender.exe"
.venv/Scripts/python.exe -X utf8 -c "
import sys; sys.path.insert(0,'narzedzia')
from pathlib import Path
from bagnowka.model import Model; from bagnowka import scena
scena.zapisz(Model(), Path(r'$R/scena'))" && "$BL" -b --factory-startup -P narzedzia/blender/render.py -- "$R/scena" "$R/podglad" "$1" --s "${2:-32}" --w "${3:-1200}" --szybko 2>&1 | grep -E "RENDER|Error|ERROR|Traceback|line " | grep -v HIP
