# -*- coding: utf-8 -*-
"""ESPHome RG/IO1 — światło ogrodu (P-332): dziesięć grup, klawisz KL-T na tarasie, przycisk dla KL26.2 z kuchni, zgaszenie o 1:00.

Dane: 01_Baza_Domu/instalacje/teren_ogrod.yaml (oswietlenie_grupy, oswietlenie_sterowanie, sterowanie). Część modułu: garaż, woda, brama, zmierzch i ruch
trzeba dopisać i scalić przy prefabrykacji RG. Uruchomienie: ogrod_esphome.py [--bez-esphome]. Kod 1 przy błędzie."""
import base64
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
sys.path[:0] = [p for p in (str(TU), str(TU.parent)) if p not in sys.path]
import automatyka as A  # noqa: E402

PLIK = "rg-io1_ogrod.yaml"
OUT = ROOT / "02_Kondygnacje/03_Zewnetrze/03_instalacje/SmartHome_ESPHome"
ROB = ROOT / "Srodowisko/_build/parter/_robocze/esphome_ogrod"
SP = yaml.safe_load((ROOT / "Srodowisko/dane/sprzet_automatyki.yaml").read_text(encoding="utf-8"))
E = yaml.safe_load((ROOT / "01_Baza_Domu/instalacje/teren_ogrod.yaml").read_text(encoding="utf-8"))["elektryka"]
PRZYCISK = A.OGROD
KLT = ("Kolacja", "Ogród", "Przyjęcie", "wyłącz")
bez = lambda s: s.lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))


def dane():
    return E["oswietlenie_sterowanie"]


def wyjscia():
    return {g: int(q["wyjscie"].split(".DO")[1]) for g, q in E["oswietlenie_grupy"].items()}


def wejscia():
    s = E["sterowanie"]["RG/IO1"]
    return {n: int(k[2:]) for n in KLT for k, q in s.items() if k.startswith("DI") and re.match(rf"KL-T {n}\b", q["e6"])}


def konfiguracja():
    s, WY, WE = dane(), wyjscia(), wejscia()
    t = "\nlight:\n"
    for g, n in sorted(WY.items(), key=lambda q: q[1]):
        t += f"""  - platform: binary                       # DO{n:02d}
    name: "{g} — {E['oswietlenie_grupy'][g]['nazwa']}"
    id: {g.lower()}
    output: out_{n:02d}
    restore_mode: ALWAYS_OFF
"""
    t += "\nscript:\n"
    for n in KLT:
        t += f"  - id: ogrod_{bez(n)}\n    then:\n" + "".join(f"      - light.turn_{'off' if n == 'wyłącz' else 'on'}: {g.lower()}\n" for g in s["KL-T"][n])
    t += """  - id: ogrod_przelacz                       # KL26.2 długo; DRO świeci samo od zmierzchu, więc nie decyduje
    then:
      - if:
          condition:
            or:
""" + "".join(f"              - light.is_on: {g.lower()}\n" for g in s["w_domu"]["gasi_gdy"]) + """          then:
            - script.execute: ogrod_wylacz
          else:
            - script.execute: ogrod_kolacja

button:
  - platform: template
    name: "Taras: Kolacja albo wyłącz"       # naciska Home Assistant po KL26.2 długo; także z tabletu
    id: taras_przelacz
    on_press:
      - script.execute: ogrod_przelacz
"""
    t += "\nbinary_sensor:\n"
    for n in KLT:
        t += A.wej(SP, "M-IO", WE[n], f"KL-T — {n}", f"klt_{bez(n)}", f"    on_press:\n      - script.execute: ogrod_{bez(n)}\n")
    t = A.io(1, {f"DO{n:02d}": g for g, n in WY.items()}, SP, t, "światło ogrodu, klawisz KL-T, przycisk dla KL26.2 (P-332)")
    t = t.replace("    id: czas\n    timezone: Europe/Warsaw\n", """    id: czas
    timezone: Europe/Warsaw
    on_time:                                 # taras i drzewa gasną najpóźniej o 1:00 (P-302)
      - seconds: 0
        minutes: 0
        hours: 1
        then:
          - script.execute: ogrod_wylacz
""")
    t = re.sub(r"^# .*WYGENEROWANE.*\n", f"# {PLIK} — WYGENEROWANE (Srodowisko/narzedzia/pt2/ogrod_esphome.py) z teren_ogrod.yaml. Nie edytować ręcznie.\n"
               "# Część modułu RG/IO1. Zmierzch, ruch PIR09, brama, gaszenie przy uzbrojeniu alarmu, woda i garaż nie są jeszcze napisane.\n", t, count=1).replace("r-aut-", "rg-").replace("R-AUT", "RG")
    return re.sub(r"!secret (api_key|ota)_(\w+)", r"!secret \1_rg_\2", t)


def kontrola(t=None):
    """Wyjścia i wejścia programu = teren_ogrod.yaml; opublikowany plik = dane; nazwa przycisku = encja w HA."""
    t = t or konfiguracja()
    zle = [] if (OUT / PLIK).exists() and (OUT / PLIK).read_text(encoding="utf-8") == t else ["plik nieaktualny"]
    S = E["sterowanie"]["RG/IO1"]
    zle += [f"{g}: DO{n:02d}" for g, n in wyjscia().items() if S.get(f"DO{n:02d}", {}).get("e6") != g]
    if set(wejscia()) != set(KLT) or {(a, int(b)) for a, b in re.findall(r"pcf8574: (\S+)\n\s+number: (\d+)", t)} != {tuple(SP["M-IO"]["wejscia"][n]) for n in wejscia().values()}:
        zle.append("wejścia KL-T")
    nazwa = re.search(r'button:\n  - platform: template\n    name: "([^"]+)"', t)[1]
    if "button.rg_io1_" + re.sub(r"\W+", "_", bez(nazwa)) != PRZYCISK:
        zle.append("nazwa przycisku a encja w HA")
    return zle


def main():
    t = konfiguracja()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / PLIK).write_text(t, encoding="utf-8", newline="\n")
    zle = kontrola(t)
    print("zgodność z teren_ogrod.yaml:", zle or "OK")
    if "--bez-esphome" not in sys.argv:
        ROB.mkdir(parents=True, exist_ok=True)
        (ROB / "secrets.yaml").write_text(f'api_key_rg_io1: "{base64.b64encode(os.urandom(32)).decode()}"\nota_rg_io1: "test"\n', encoding="utf-8")      # jednorazowe, tylko do walidacji
        (ROB / PLIK).write_text(t, encoding="utf-8", newline="\n")
        env = {**os.environ, "PYTHONUTF8": "1", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.sslBackend", "GIT_CONFIG_VALUE_0": "schannel"}
        r = subprocess.run(["uvx", "--native-tls", "--python", getattr(sys, "_base_executable", sys.executable), "--with", "pip-system-certs", f"esphome@{SP['esphome']}", "config", PLIK],
                           cwd=ROB, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        ok = r.returncode == 0 and "Configuration is valid" in r.stdout + r.stderr
        print(PLIK, "— konfiguracja poprawna" if ok else (r.stdout + r.stderr)[-2500:])
        if not ok:
            zle.append(PLIK)
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
