# -*- coding: utf-8 -*-
"""Pobiera tekstury PBR i modele dekoracji z Poly Haven (licencja CC0 — wolno używać i modyfikować bez podania autora) do biblioteka/zewnetrzne/polyhaven.
Zapisuje licencja.json z identyfikatorem, adresem i sumą MD5 podaną przez serwis. Do serwisu trafia wyłącznie nazwa pliku."""
import hashlib, json, sys, urllib.request
from pathlib import Path
K = Path(__file__).resolve().parents[1] / "biblioteka/zewnetrzne/polyhaven"
TEX = {"oak_veneer_01": ("Diffuse", "nor_gl", "Rough")}
MOD = ["food_apple_01", "lemon", "potted_plant_04", "food_pears_asian_01", "wooden_cutting_board", "ceramic_vase_02", "tree_small_02", "shrub_04"]
def wez(u, cel, md5=None):
    if cel.exists() and (md5 is None or hashlib.md5(cel.read_bytes()).hexdigest() == md5): return cel.stat().st_size
    cel.parent.mkdir(parents=True, exist_ok=True); r = urllib.request.Request(u, headers={"User-Agent": "generic-client"}); d = urllib.request.urlopen(r, timeout=120).read()
    if md5 and hashlib.md5(d).hexdigest() != md5: raise ValueError(f"suma kontrolna: {cel.name}")
    cel.write_bytes(d); return len(d)
def pliki(a): return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{a}", headers={"User-Agent": "generic-client"}), timeout=60).read())
L = {}
for a, mapy in TEX.items():
    f = pliki(a)
    for m in mapy:
        q = f[m]["2k"]["jpg"]; n = wez(q["url"], K / a / Path(q["url"]).name, q["md5"]); L[Path(q["url"]).name] = dict(zasob=a, url=q["url"], md5=q["md5"], licencja="CC0 1.0"); print(a, m, n // 1024, "kB")
for a in MOD:
    f = pliki(a)["gltf"]["1k"]["gltf"]; n = wez(f["url"], K / a / Path(f["url"]).name, f["md5"])
    for r, q in f["include"].items(): n += wez(q["url"], K / a / r, q["md5"])
    L[a] = dict(zasob=a, url=f["url"], md5=f["md5"], licencja="CC0 1.0"); print(a, n // 1024, "kB")
(K / "licencja.json").write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding="utf-8")
