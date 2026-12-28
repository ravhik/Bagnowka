# -*- coding: utf-8 -*-
"""ESPHome RPral/IO1 — część holu 1.02 (P-230): jeden klawisz KL27, czujniki MW2 i PIR02 (styk z SATEL, P-290), lampy K4, lampka nocna KN-P2.

Całość działa w module, bez Home Assistant i bez sieci. Przy prefabrykacji RPral scalić z częścią gabinetu (gab_esphome.py) na tym samym module.
Uruchomienie: hol_esphome.py [--bez-esphome]. Kod 1 przy błędzie."""
import base64
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
sys.path[:0] = [str(TU), str(TU.parent)]
import adresy  # noqa: E402
import automatyka as A  # noqa: E402

PLIK = "rpral-io1_1.02.yaml"
OUT = ROOT / "02_Kondygnacje" / "01_Parter" / "1.02_Komunikacja" / "03_instalacje" / "SmartHome_ESPHome"
ROB = ROOT / "Srodowisko" / "_build" / "parter" / "_robocze" / "esphome_102"
SP = yaml.safe_load((ROOT / "Srodowisko" / "dane" / "sprzet_automatyki.yaml").read_text(encoding="utf-8"))
NAG = "# {plik} — WYGENEROWANE (Srodowisko/narzedzia/pt2/hol_esphome.py), część holu 1.02. Nie edytować ręcznie.\n"
WE = {"KL27": 15, "PIR02": 9, "MW2": 17}
WY = {"K4": 2, "KN-P2": 4}

LOGIKA = """
globals:
  - id: tryb                                 # 0 automat, 1 ręcznie włączone, 2 ręcznie wyłączone, 3 stałe świecenie
    type: int
    restore_value: no                        # po zaniku zasilania wraca automat
    initial_value: "0"

number:                                      # nastawy z tabletu, pamiętane w module
  - platform: template
    name: "1.02 Hol — noc od godziny"
    id: noc_od
    optimistic: true
    restore_value: true
    initial_value: 22
    min_value: 18
    max_value: 23
    step: 1
  - platform: template
    name: "1.02 Hol — noc do godziny"
    id: noc_do
    optimistic: true
    restore_value: true
    initial_value: 6
    min_value: 4
    max_value: 10
    step: 1
  - platform: template
    name: "1.02 Hol — świecenie po wyjściu [s]"
    id: czas_swiecenia
    optimistic: true
    restore_value: true
    initial_value: 0                         # czujnik MW2 sam trzyma sygnał, dopóki ktoś jest w holu
    min_value: 0
    max_value: 600
    step: 15

switch:
  - platform: template
    name: "1.02 Hol — czujniki wyłączone"
    id: blokada
    optimistic: true
    restore_mode: ALWAYS_OFF
    on_turn_on:
      - if:
          condition:
            lambda: return id(tryb) == 0;
          then:
            - light.turn_off: k4
            - light.turn_off: kn_p2
  - platform: template
    name: "1.02 Hol — stałe świecenie"
    id: stale
    lambda: return id(tryb) == 3;
    turn_on_action:
      - script.execute: stale_wlacz
    turn_off_action:
      - script.execute: zgas

light:
  - platform: binary                         # DO02
    name: "1.02 K4 — lampy sufitowe"
    id: k4
    output: out_02
    restore_mode: ALWAYS_OFF
  - platform: binary                         # DO04
    name: "1.02 KN-P2 — lampka nocna"
    id: kn_p2
    output: out_04
    restore_mode: ALWAYS_OFF

script:
  - id: ruch                                 # wejście do holu w trybie automatycznym
    then:
      - if:
          condition:
            lambda: return id(tryb) == 0 && !id(blokada).state;
          then:
            - if:
                condition:                   # bez poprawnego zegara: pełne światło
                  lambda: |-
                    auto t = id(czas).now();
                    return t.is_valid() && (t.hour >= (int) id(noc_od).state || t.hour < (int) id(noc_do).state);
                then:
                  - light.turn_on: kn_p2
                else:
                  - light.turn_on: k4
  - id: pusto                                # nikogo nie ma: koniec trybu ręcznego
    then:
      - if:
          condition:
            lambda: return id(tryb) != 3;
          then:
            - lambda: id(tryb) = 0;
            - light.turn_off: k4
            - light.turn_off: kn_p2
  - id: klik
    then:
      - if:
          condition:
            light.is_on: k4
          then:
            - script.execute: zgas
          else:
            - lambda: id(tryb) = 1;
            - light.turn_on: k4
            - light.turn_off: kn_p2
            - script.execute: reczny_koniec
  - id: zgas
    then:
      - script.stop: stale_koniec
      - script.stop: reczny_koniec
      - light.turn_off: k4
      - light.turn_off: kn_p2
      - lambda: "id(tryb) = id(obecnosc).state ? 2 : 0;"
  - id: reczny_koniec                        # czujnik milczy, np. przy świetle dziennym
    mode: restart
    then:
      - delay: 10min
      - if:
          condition:
            lambda: return id(tryb) == 1 && !id(obecnosc).state;
          then:
            - script.execute: pusto
  - id: stale_wlacz
    then:
      - script.stop: reczny_koniec
      - lambda: id(tryb) = 3;
      - light.turn_off: kn_p2
      - light.turn_off: k4                   # mignięcie = potwierdzenie
      - delay: 300ms
      - light.turn_on: k4
      - script.execute: stale_koniec
  - id: stale_koniec
    mode: restart
    then:
      - delay: 4h
      - lambda: id(tryb) = 1;
      - if:
          condition:
            lambda: return !id(obecnosc).state;
          then:
            - script.execute: pusto

binary_sensor:
  - platform: template
    name: "1.02 Hol — obecność"
    id: obecnosc
    device_class: occupancy
    lambda: return id(mw2).state || id(pir02).state;
    filters:
      - delayed_off: !lambda "return (uint32_t) (id(czas_swiecenia).state * 1000);"
    on_press:
      - script.execute: ruch
    on_release:
      - script.execute: pusto
"""
KLAWISZ = """    on_multi_click:
      - timing: [ON for at most 0.5s, OFF for at least 0.1s]
        then:
          - script.execute: klik
      - timing: [ON for at least 0.8s]
        then:
          - if:
              condition:
                lambda: return id(tryb) == 3;
              then:
                - script.execute: zgas
              else:
                - script.execute: stale_wlacz
"""


def konfiguracja():
    W = lambda k, nazwa, i, tresc="", **o: A.wej(SP, "M-IO", WE[k], nazwa, i, tresc, **o)
    t = LOGIKA + W("KL27", "KL27 — krótko: lampy, przytrzymanie: stałe świecenie", "kl27", KLAWISZ)
    for k, gdzie in (("MW2", "korytarz"), ("PIR02", "wnęka przy gabinecie, styk INT-IORS")):
        t += W(k, f"{k} — {gdzie}", k.lower(), filtr="[delayed_off: 60s]" if k == "PIR02" else "[delayed_on: 20ms, delayed_off: 20ms]", extra="    device_class: occupancy\n")
    t = A.io(1, {f"DO{n:02d}": k for k, n in WY.items()}, SP, t, "hol 1.02 — lampy, lampka nocna, klawisz, czujniki")
    t = re.sub(r"^# .*WYGENEROWANE.*\n", NAG.format(plik=PLIK), t, count=1).replace("r-aut-", "rpral-").replace("R-AUT", "RPral")
    return re.sub(r"!secret (api_key|ota)_(\w+)", r"!secret \1_rpral_\2", t)


def zgodnosc(t):
    """Adresy w konfiguracji = adresy punktów w bazie domu."""
    P = json.loads(adresy.PUNKTY.read_text("utf8"))["punkty"]
    zle = [k for k, n in WE.items() if f"IO1.DI{n:02d}" not in P[k][5]]
    zle += [k for k, n in (("K4a", 2), ("K4b", 2), ("K4c", 2), ("K4d", 2), ("KN-P2", 4)) if f"IO1.DO{n:02d}" not in P[k][5]]
    wk = {(a, int(b)) for a, b in re.findall(r"pcf8574: (\S+)\n\s+number: (\d+)", t)}
    if wk != {tuple(SP["M-IO"]["wejscia"][n]) for n in WE.values()}:
        zle.append("wejścia")
    return zle


def main():
    t = konfiguracja()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / PLIK).write_text(t, encoding="utf-8", newline="\n")
    zle = zgodnosc(t)
    print("zgodność adresów z bazą:", zle or "OK")
    if "--bez-esphome" not in sys.argv:
        ROB.mkdir(parents=True, exist_ok=True)
        klucz = base64.b64encode(os.urandom(32)).decode()                    # jednorazowy, tylko do walidacji
        (ROB / "secrets.yaml").write_text(f'api_key_rpral_io1: "{klucz}"\nota_rpral_io1: "test"\n', encoding="utf-8")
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
