# -*- coding: utf-8 -*-
"""ESPHome modułów RPral — część gabinetu 1.04 (Bramka 3, 2026-12-20): IO1 (światła, drukarka), IO3 (żaluzje N1, N2), PWM2 (LED witryny G5)
oraz sceny Home Assistant. Wzorce i paczki boneIO — narzedzia/automatyka.py (R-AUT, strefa dzienna); adresy — gab_instalacje.WYJSCIA / WEJSCIA.

Pliki są kompletnymi konfiguracjami z samą częścią 1.04, żeby dało się je zwalidować; przy prefabrykacji RPral scalić z częścią pozostałych
pokoi na tych samych modułach. Walidacja: uvx esphome config (jak w automatyka.py). Uruchomienie: gab_esphome.py [--bez-esphome]. Kod 1 przy błędzie."""
import base64
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
sys.path[:0] = [str(TU), str(TU.parent)]
import automatyka as A  # noqa: E402
import gab_dane as D  # noqa: E402
import gab_instalacje as I  # noqa: E402

OUT = ROOT / "02_Kondygnacje" / "01_Parter" / "1.04_Gabinet" / "03_instalacje" / "SmartHome_ESPHome"
ROB = ROOT / "Srodowisko" / "_build" / "parter" / "_robocze" / "esphome_104"
SP = yaml.safe_load((ROOT / "Srodowisko" / "dane" / "sprzet_automatyki.yaml").read_text(encoding="utf-8"))
NAG = "# {plik} — WYGENEROWANE (Srodowisko/narzedzia/pt2/gab_esphome.py), część pokoju 1.04. Nie edytować ręcznie.\n"


def rpral(t, plik):
    """Nagłówek i nazwy modułu R-AUT → RPral, klucze API / OTA osobne dla RPral."""
    t = re.sub(r"^# .*WYGENEROWANE.*\n", NAG.format(plik=plik), t, count=1)
    t = t.replace("r-aut-", "rpral-").replace("R-AUT", "RPral")
    return re.sub(r"!secret (api_key|ota)_(\w+)", r"!secret \1_rpral_\2", t)


def trzymaj(kr, dl):
    return A.krotko_dlugo(kr, dl)


def multi(kr, dl):
    """Krótko (do 0,5 s) i przytrzymanie (od 0,8 s) — listy akcji."""
    f = lambda l: "".join(f"          - {x}\n" for x in l)
    out = "    on_multi_click:\n"
    if kr:
        out += "      - timing: [ON for at most 0.5s, OFF for at least 0.1s]\n        then:\n" + f(kr)
    return out + "      - timing: [ON for at least 0.8s]\n        then:\n" + f(dl)


def io1():
    P = {k: v for k, v in (("DO06", "G1"), ("DO07", "LN01"), ("DO09", "GN8a"), ("DO10", "GN3D"), ("DO11", "G6"))}
    sw = lambda n, nazwa, i, tryb, kom, wewn=False: f"""  - platform: output                       # DO{n:02d}: {kom}
    name: "{nazwa}"
    id: {i}
    output: out_{n:02d}
    restore_mode: {tryb}
""" + ("    internal: true\n" if wewn else "")
    li = lambda n, nazwa, i: f"""  - platform: binary                       # DO{n:02d}
    name: "{nazwa}"
    id: {i}
    output: out_{n:02d}
    restore_mode: ALWAYS_OFF
"""
    t = "\nlight:\n" + li(7, "1.04 LN01 — noc: wejście i cokoły", "ln01") + li(9, "1.04 GN8a — lampka", "gn8a") + li(11, "1.04 G6 — halo TV", "g6")
    t += "\nswitch:\n" + sw(6, "DIM2.SW1 — G1", "sw_g1", "ALWAYS_OFF", "lustro klawiszy na wejście ściemniacza (krótko = zał./wył., przytrzymanie = ściemnianie)", True)
    t += sw(10, "1.04 GN3D — zezwolenie drukarki 3D", "gn3d", "ALWAYS_OFF", "cewka K-3D w szeregu ze stykiem NC SATEL OUT12 — alarm dymu rozłącza drukarkę bez udziału tego modułu")
    lus = "    on_press:\n      - switch.turn_on: sw_g1\n    on_release:\n      - switch.turn_off: sw_g1\n"
    W = lambda n, nazwa, i, tresc="", **k: A.wej(SP, "M-IO", n, nazwa, i, tresc, **k)
    t += "\nbinary_sensor:\n" + W(4, "KL3.k1 — G1", "kl3_k1", lus) + W(5, "KL4.k1 — G1", "kl4_k1", lus)
    t += W(10, "KL3.k2 — Wieczór, przytrzymanie: wyłącz wszystko", "kl3_k2", multi(["light.turn_on: g6", "light.turn_on: gn8a"], ["light.turn_off: g6", "light.turn_off: gn8a"]))
    t += W(11, "KL4.k2 — lampka, przytrzymanie: Dobranoc", "kl4_k2", multi(["light.toggle: gn8a"], ["light.turn_off: g6", "light.turn_off: gn8a"]))
    t += W(12, "CZ11 — ruch przy łóżku", "cz11", """    on_press:                                # noc 22–6; bez poprawnego zegara świeci zawsze (1 W, 2700 K)
      - if:
          condition:
            lambda: |-
              auto t = id(czas).now();
              return !t.is_valid() || t.hour >= 22 || t.hour < 6;
          then:
            - light.turn_on: ln01
    on_release:
      - light.turn_off: ln01
""", filtr="[invert, delayed_off: 120s]", extra="    device_class: occupancy\n")
    t += W(13, "K-3D — drukarka pod napięciem", "k_3d", """    on_release:                              # zanik przy załączonym zezwoleniu = odcięcie przez SATEL: nie wracać samoczynnie po skasowaniu alarmu
      - if:
          condition:
            switch.is_on: gn3d
          then:
            - delay: 2s
            - if:
                condition:
                  binary_sensor.is_off: k_3d
                then:
                  - switch.turn_off: gn3d
""", extra="    device_class: power\n")
    return rpral(A.io(1, P, SP, t, "gabinet 1.04 — światła, lampka, drukarka 3D"), "rpral-io1_1.04.yaml")


def io3():
    P = {f"DO0{i}": "N" for i in range(1, 5)}
    t = """
globals:
  - id: wiatr_blokada
    type: bool
    restore_value: no
    initial_value: "false"

switch:
"""
    NAP = (("n1", 1, 2, "1.04 N1 — żaluzja O3 (wsch.)"), ("n2", 3, 4, "1.04 N2 — żaluzja O4 (płn.)"))
    for i, a, b, _ in NAP:
        t += f"""  - platform: output                       # DO{a:02d}: ZAŁ
    id: {i}_zal
    output: out_{a:02d}
    restore_mode: ALWAYS_OFF
    internal: true
  - platform: output                       # DO{b:02d}: styk przełączny GÓRA (0) / DÓŁ (1) — oba kierunki naraz są niemożliwe sprzętowo
    id: {i}_kier
    output: out_{b:02d}
    restore_mode: ALWAYS_OFF
    internal: true
"""
    t += "\ncover:\n"
    for i, a, b, nazwa in NAP:
        ruch = lambda kier, wc: "".join(f"{wc}- {x}\n" for x in (f"switch.turn_off: {i}_zal", "delay: 300ms", f"switch.turn_{kier}: {i}_kier", "delay: 300ms", f"switch.turn_on: {i}_zal"))
        t += f"""  - platform: time_based                   # obwód RPral-Q09
    name: "{nazwa}"
    id: {i}
    device_class: blind
    open_duration: 60s                       # czas z rev2 — zmierzyć przy uruchomieniu
    close_duration: 60s
    has_built_in_endstop: true
    open_action:
{ruch('off', '      ')}    close_action:
      - if:
          condition:
            lambda: return !id(wiatr_blokada);
          then:
{ruch('on', '            ')}          else:
            - cover.stop: {i}
    stop_action:
      - switch.turn_off: {i}_zal
"""
    t += "\nscript:\n"
    for i, *_ in NAP:                                          # obrót lameli: krótkie impulsy, dopóki klawisz jest trzymany
        for kier, sw in (("gora", "off"), ("dol", "on")):
            t += f"""  - id: {i}_lamele_{kier}
    mode: single
    then:
      - if:
          condition:
            lambda: return {'true' if kier == 'gora' else '!id(wiatr_blokada)'};
          then:
            - switch.turn_off: {i}_zal
            - delay: 200ms
            - switch.turn_{sw}: {i}_kier
            - delay: 200ms
            - switch.turn_on: {i}_zal
            - delay: 150ms
            - switch.turn_off: {i}_zal
"""
    t += "\nbinary_sensor:\n"
    W = lambda n, nazwa, i, tresc="", **k: A.wej(SP, "M-IO", n, nazwa, i, tresc, **k)
    for n, kl, i, ak, kier, op in ((1, "kl3rol_k1", "n1", "open", "gora", "O3 w górę"), (2, "kl3rol_k3", "n1", "close", "dol", "O3 w dół"), (3, "kl3rol_k2", "n2", "open", "gora", "O4 w górę"), (4, "kl3rol_k4", "n2", "close", "dol", "O4 w dół")):
        t += W(n, f"KL3-ROL.{kl[-2:]} — {op}, w ruchu: stop, przytrzymanie: lamele", kl, f"""    on_multi_click:
      - timing: [ON for at most 0.5s, OFF for at least 0.1s]
        then:
          - if:
              condition:
                lambda: return id({i}).current_operation != esphome::cover::COVER_OPERATION_IDLE;
              then:
                - cover.stop: {i}
              else:
                - cover.{ak}: {i}
    on_press:
      - delay: 800ms
      - while:
          condition:
            binary_sensor.is_on: {kl}
          then:
            - script.execute: {i}_lamele_{kier}
            - delay: 900ms
""")
    t += W(9, "WIATR — WS02", "wiatr", "    on_press:\n      - lambda: id(wiatr_blokada) = true;\n      - cover.open: n1\n      - cover.open: n2\n    on_release:\n      - lambda: id(wiatr_blokada) = false;\n",
           filtr="[delayed_on: 1s, delayed_off: 15min]", extra="    device_class: safety\n")
    t += W(10, "KL4.k2 — przytrzymanie: Dobranoc, żaluzje w dół", "kl4_k2", multi([], ["cover.close: n1", "cover.close: n2"]))
    return rpral(A.io(3, P, SP, t, "gabinet 1.04 — żaluzje fasadowe N1, N2"), "rpral-io3_1.04.yaml")


def pwm2():
    t = "\nlight:\n" + A.swiatlo("g5", "1.04 G5 — witryna LEGO", "ch8") + "\nbinary_sensor:\n"
    t += A.wej(SP, "M-PWM", 6, "KL3.k2 — Wieczór: witryna 40 %, przytrzymanie: wyłącz", "kl3_k2", multi(["light.turn_on: {id: g5, brightness: 0.4}"], ["light.turn_off: g5"]))
    t += A.wej(SP, "M-PWM", 7, "KL4.k2 — przytrzymanie: Dobranoc", "kl4_k2", multi([], ["light.turn_off: g5"]))
    return rpral(A.pwm(2, SP, t, "gabinet 1.04 — LED witryny G5 (CH8)", (8,)), "rpral-pwm2_1.04.yaml")


def sceny_ha():
    """Sceny L2 (poziomy z gab_dane.SCENY) i trzy automatyzacje. Nazwy encji sprawdzić po adopcji urządzeń."""
    G1, G5, G6, LAM, N1, N2 = "light.dim2_o1_g1", "light.rpral_pwm2_1_04_g5_witryna_lego", "light.rpral_io1_1_04_g6_halo_tv", "light.rpral_io1_1_04_gn8a_lampka", "cover.rpral_io3_1_04_n1", "cover.rpral_io3_1_04_n2"
    on = lambda p: {"state": "on", "brightness": round(p * 2.55)} if p else {"state": "off"}
    S = [("Praca", {G1: on(80), G6: on(0)}), ("Wideorozmowa", {G1: on(70), G5: on(30), G6: on(0)}), ("Wieczór", {G1: on(30), G5: on(40), G6: {"state": "on"}, LAM: {"state": "on"}}),
         ("TV / film", {G1: on(0), G5: on(20), G6: {"state": "on"}, N1: {"state": "closed"}, N2: {"state": "closed"}}),
         ("Dobranoc", {G1: on(0), G5: on(0), G6: on(0), LAM: on(0), N1: {"state": "closed"}, N2: {"state": "closed"}}), ("Wyjście z pokoju", {G1: on(0), G5: on(0), G6: on(0), LAM: on(0)})]
    sc = [dict(id="gabinet_" + re.sub(r"\W+", "_", n.lower().translate(str.maketrans("ąćęłńóśźż", "acelnoszz"))).strip("_"), name=f"Gabinet — {n}", entities=e) for n, e in S]
    au = [
        dict(id="gabinet_co2", alias="Gabinet — CO2 > 1000 ppm: wyższy bieg rekuperacji", trigger=[dict(platform="numeric_state", entity_id="sensor.th08_co2", above=1000, **{"for": "00:05:00"})],
             action=[dict(service="fan.set_percentage", target=dict(entity_id="fan.rekuperator"), data=dict(percentage=75))]),
        dict(id="gabinet_drukarka_ok", alias="Gabinet — drukarka: odcięcie po wydruku", trigger=[dict(platform="state", entity_id="sensor.p1s_print_status", to="finish", **{"for": "00:15:00"})],
             condition=[dict(condition="numeric_state", entity_id="sensor.p1s_nozzle_temperature", below=50)], action=[dict(service="switch.turn_off", target=dict(entity_id="switch.rpral_io1_1_04_gn3d_zezwolenie_drukarki_3d"))]),
        dict(id="gabinet_punkt_rosy", alias="Gabinet — chłodzenie: ostrzeżenie o punkcie rosy", trigger=[dict(platform="template", value_template="{{ states('sensor.th08_punkt_rosy')|float(0) + 2 > states('sensor.pc_zasilanie_podlogi')|float(99) }}")],
             action=[dict(service="climate.turn_off", target=dict(entity_id="climate.ls02_z1"))]),
    ]
    kom = "# Sceny i automatyzacje L2 gabinetu. Klawisze działają bez tego pliku (L1 w modułach RPral). Encje drukarki P1S, TH08 i pompy ciepła — nazwy do sprawdzenia po integracji.\n"
    return NAG.format(plik="ha_gabinet_1.04.yaml") + kom + yaml.safe_dump(dict(scene=sc, automation=au), allow_unicode=True, sort_keys=False, width=160)


def zgodnosc(pl):
    """Adresy w konfiguracjach = tabele WYJSCIA / WEJSCIA (gab_instalacje). Lista różnic."""
    roz = []
    for mod, plik in (("IO1", "rpral-io1_1.04.yaml"), ("IO3", "rpral-io3_1.04.yaml")):
        t = pl[plik]
        wy = {int(n) for n in re.findall(r"output: out_(\d+)", t)}
        tw = {int(x[1][2:]) for x in I.WYJSCIA if x[0] == mod}
        ws = {tuple(SP["M-IO"]["wejscia"][int(x[1][2:])]) for x in I.WEJSCIA if x[0] == mod}
        wk = {(a, int(b)) for a, b in re.findall(r"pcf8574: (\S+)\n\s+number: (\d+)", t)} - ({tuple(SP["M-IO"]["wejscia"][9])} if mod == "IO3" else set())
        if wy != tw:
            roz.append(f"{mod}: wyjścia {sorted(wy)} ≠ {sorted(tw)}")
        if wk != ws:
            roz.append(f"{mod}: wejścia {sorted(wk ^ ws)}")
    ws = {tuple(SP["M-PWM"]["wejscia"][int(x[1][2:])]) for x in I.WEJSCIA if x[0] == "PWM2"}
    wk = {(a, int(b)) for a, b in re.findall(r"pcf8574: (\S+)\n\s+number: (\d+)", pl["rpral-pwm2_1.04.yaml"])}
    if ws != wk or "pin: " + SP["M-PWM"]["kanaly"][8] not in pl["rpral-pwm2_1.04.yaml"]:
        roz.append("PWM2: wejścia lub kanał CH8 niezgodne")
    return roz


def main():
    pl = {"rpral-io1_1.04.yaml": io1(), "rpral-io3_1.04.yaml": io3(), "rpral-pwm2_1.04.yaml": pwm2()}
    OUT.mkdir(parents=True, exist_ok=True)
    for n, t in {**pl, "ha_gabinet_1.04.yaml": sceny_ha()}.items():
        (OUT / n).write_text(t, encoding="utf-8", newline="\n")
    bl = zgodnosc(pl)
    print("zgodność adresów z tabelami:", "OK" if not bl else bl)
    if "--bez-esphome" not in sys.argv:
        ROB.mkdir(parents=True, exist_ok=True)
        los = lambda: base64.b64encode(os.urandom(32)).decode()              # klucze jednorazowe, tylko do walidacji składni
        (ROB / "secrets.yaml").write_text("".join(f'api_key_rpral_{u}: "{los()}"\nota_rpral_{u}: "test"\n' for u in ("io1", "io3", "pwm2")), encoding="utf-8")
        env = {**os.environ, "PYTHONUTF8": "1", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.sslBackend", "GIT_CONFIG_VALUE_0": "schannel"}
        for n, t in pl.items():
            (ROB / n).write_text(t, encoding="utf-8", newline="\n")
            r = subprocess.run(["uvx", "--native-tls", "--python", getattr(sys, "_base_executable", sys.executable), "--with", "pip-system-certs", f"esphome@{SP['esphome']}", "config", n],
                               cwd=ROB, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
            ok = r.returncode == 0 and "Configuration is valid" in r.stdout + r.stderr
            print(n, "— konfiguracja poprawna" if ok else "\n".join(z for z in (r.stdout + r.stderr).splitlines() if not z.startswith("INFO"))[-1800:])
            if not ok:
                bl.append(n)
    return 1 if bl else 0


if __name__ == "__main__":
    sys.exit(main())
