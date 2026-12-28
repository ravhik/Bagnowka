# -*- coding: utf-8 -*-
"""Tekstury PBR i modele CC0 z Poly Haven dla modeli spaceru 3D → biblioteka/zewnetrzne/polyhaven (dopisuje licencja.json). Do serwisu trafia tylko nazwa zasobu."""
import hashlib, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

K = Path(__file__).resolve().parents[3] / "biblioteka/zewnetrzne/polyhaven"
TEX = ["white_stucco", "curly_teddy_natural", "rough_linen", "terry_cloth", "concrete_floor_01", "gravel_floor_02", "wood_chip_path", "leafy_grass", "bark_willow_02", "caban"]
MOD = {"grass_medium_01": "1k", "grass_bermuda_01": "1k"}


def http(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-client"}), timeout=180).read()


def wez(q, cel):
    if not (cel.exists() and hashlib.md5(cel.read_bytes()).hexdigest() == q["md5"]):
        d = http(q["url"])
        if hashlib.md5(d).hexdigest() != q["md5"]:
            raise ValueError(f"suma kontrolna: {cel.name}")
        cel.parent.mkdir(parents=True, exist_ok=True)
        cel.write_bytes(d)
    return dict(url=q["url"], md5=q["md5"], licencja="CC0 1.0")


def tekstura(a):
    f, L = json.loads(http(f"https://api.polyhaven.com/files/{a}")), {}
    for m in ("Diffuse", "nor_gl", "Rough", "AO"):
        if m in f:
            q = f[m]["2k"]["jpg"]
            n = Path(q["url"]).name
            L[n] = dict(zasob=a, **wez(q, K / a / n))
    return L


def model(a):
    q = json.loads(http(f"https://api.polyhaven.com/files/{a}"))["gltf"][MOD[a]]["gltf"]
    L = {a: dict(zasob=a, **wez(q, K / a / Path(q["url"]).name))}
    for r, p in q["include"].items():
        wez(p, K / a / r)
    return L


if __name__ == "__main__":
    lic = json.loads((K / "licencja.json").read_text("utf8"))
    with ThreadPoolExecutor(6) as ex:
        for L in [*ex.map(tekstura, TEX), *ex.map(model, MOD)]:
            lic.update(L)
            print(list(L))
    (K / "licencja.json").write_text(json.dumps(lic, ensure_ascii=False, indent=1), "utf8")
