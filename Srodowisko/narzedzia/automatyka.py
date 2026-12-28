# -*- coding: utf-8 -*-
"""Automatyka strefy dziennej z danych nadrzędnych → konfiguracje ESPHome modułów R-AUT, sceny Home Assistant, tabela przydziału.
Kontrole: adres punktu = przydział w module, jeden kanał = jeden poziom w scenie, przekaźnik tylko 0/100 %, prąd wyjścia ≤ dopuszczalny.
Użycie: automatyka.py [--bez-esphome]   (walidacja: uvx esphome config; wymaga sieci przy pierwszym pobraniu paczek boneIO). Kod 1 przy błędzie."""
import base64
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import yaml

from bagnowka import sciezki as S
from bagnowka.model import Model

NAG = "# {plik} — WYGENEROWANE z Srodowisko/dane (narzedzia/automatyka.py). Nie edytować ręcznie: zmienić dane i wygenerować ponownie.\n"
GRUPY = {"Ku1": "IO1.DO01", "Ku2": "PWM1.CH6", "Ku3": "PWM1.CH4", "Ku4": "IO1.DO13", "Ku6": "PWM1.CH7", "J1": "DIM2.O1", "J2": "PWM1.CH1", "J3": "PWM1.CH3", "J4": "DIM3.O1", "S1": "DIM1.O1", "S2": "DIM1.O2", "S3": "PWM2.CH1", "S4": "PWM2.CH3"}


def przydzial(inst):
    """{'IO1': {'DO01': 'Ku1', …}, …} z moduly_io."""
    out = {}
    for m in inst["moduly_io"]:
        k = m["module"].split("/")[1]
        out[k] = {}
        for c in m["assign"].split(";"):
            a = re.match(r"\s*(DO|DI|CH|IN|O)(\d+)(?:-(\d+))?\s+(.+)", c)
            if a:
                for n in range(int(a[2]), int(a[3] or a[2]) + 1):
                    out[k][f"{a[1]}{n:02d}" if a[1] in ("DO", "DI") else f"{a[1]}{n}"] = a[4].strip()
    return out


def kontrole(m, P, sp):
    w, inst = [], m.inst
    d = lambda i, o, ok, inf="": w.append([i, o, inf, "OK" if ok else "BŁĄD"])
    for p in inst["punkty"]:                                                   # adresy klawiszy i czujników
        for k, mod, adr in re.findall(r"(?:(k\d)→)?(IO\d|PWM\d)\.(D[IO]\d+|IN\d+)", str(p["ster"])):
            jest = P.get(mod, {}).get(adr, "—")
            nazwa = {"GN22": "K-OK"}.get(p["id"], p["id"]) + (f".{k}" if k else "")
            d(f"{p['id']} {k}".strip(), f"adres {mod}.{adr}", nazwa in jest.split(" + "), f"w module: {jest}")
    for n in inst["napedy"]:
        a, b = re.findall(r"DO\d+", n["ster"])
        d(n["id"], f"wyjścia {a}/{b}", P["IO2"].get(a) == f"{n['id']} ZAŁ" and P["IO2"].get(b) == f"{n['id']} KIER")
    for o in inst["oprawy"] + inst["led"]:                                     # adres oprawy istnieje w module
        a = re.match(r"(IO\d|DIM\d|PWM\d)\.([A-Z]+\d+)(?:-(\d+))?", o["ster"])
        d(o["id"], f"tor {o['ster']}", bool(a) and a[2] in P.get(a[1], {}), P.get(a[1], {}).get(a[2], "brak") if a else "brak adresu")
        if "–" in o["cct"] and "→" not in o["cct"]:
            d(o["id"], "regulacja barwy: 2 kanały", bool(a and a[3]), o["ster"])
        c = next((c for c in inst["obwody"] if c["id"] == o["obwod"]), None)     # oprawa wymieniona w opisie swojego obwodu
        g = re.match(r"(Sp|Ku|J|S)\d", o["id"])[0]
        d(o["id"], f"obwód {o['obwod']} obejmuje {g}", bool(c) and bool(re.search(rf"\b{g}\b", c["load"])), c["load"] if c else "brak obwodu")
    for p in inst["punkty"]:
        if p["id"].startswith(("GN", "W4")) and str(p["obwod"]).startswith("RA-Q"):
            c = next((c for c in inst["obwody"] if c["id"] == p["obwod"]), None)
            d(p["id"], f"obwód {p['obwod']} obejmuje punkt", bool(c) and p["id"] in c["load"], c["load"] if c else "brak obwodu")
    kan = {}
    for o in inst["oprawy"] + inst["led"]:
        kan.setdefault(re.split(r"\s", o["ster"])[0], []).append(o["id"])
    for sc, poz in inst["sceny"].items():                                      # wykonalność scen
        for k, ids in kan.items():
            v = {poz.get(i, 1.0) for i in ids}
            if len(v) > 1:
                d(f"{sc} / {k}", "jeden poziom na kanał", False, f"{ids}: {sorted(v)}")
            elif k.startswith("IO"):
                d(f"{sc} / {k}", "przekaźnik: tylko 0 albo 100 %", v <= {0, 1, 1.0, 0.0}, f"{sorted(v)}")
            else:
                d(f"{sc} / {k}", "jeden poziom na kanał", True, f"{sorted(v)}")
    moc = {}                                                                   # prąd wyjść przekaźnikowych
    for o in inst["oprawy"]:
        if o["ster"].startswith("IO1"):
            moc[o["ster"][:8]] = moc.get(o["ster"][:8], 0) + o["lm"] / 90
    for k, v in moc.items():
        d(k, f"prąd wyjścia ≤ {sp['M-IO']['prad_A']} A", v / 230 < sp["M-IO"]["prad_A"], f"{v / 230:.2f} A")
    for c in inst["obwody"]:
        if c["id"] in ("RA-Q01", "RA-Q02", "RA-Q06"):
            b = int(re.search(r"B(\d+)", c["prot"])[1])
            d(c["id"], f"zabezpieczenie ≤ prąd styku {sp['M-IO']['prad_A']} A", b <= sp["M-IO"]["prad_A"], c["prot"])
    return w


WSP = """
logger:
api:
  reboot_timeout: 0s                        # sterowanie lokalne działa bez Home Assistant i bez sieci
  encryption:
    key: !secret api_key_{ukl}
ota:
  - platform: esphome
    password: !secret ota_{ukl}
time:
  - platform: homeassistant
    id: czas
    timezone: Europe/Warsaw
"""


def io(nr, P, sp, tresc, opis):
    u = f"io{nr}"
    wy = sorted(int(k[2:]) for k in P if k.startswith("DO"))
    paki = sorted({f"packages/boards/output/out{(n - 1) // 2 * 2 + 1:02d}_{(n - 1) // 2 * 2 + 2:02d}.yaml" for n in wy})
    baza = ["packages/devices/buzzer.yaml", "packages/devices/serial_no.yaml", "packages/devices_v0_7/display.yaml", "packages/devices_v0_7/i2c.yaml", "packages/devices_v0_7-v0_9/ina219.yaml",
            "packages/devices_v0_7-v0_9/lm75b.yaml", "packages/devices_v0_7-v0_9/pcf.yaml"]
    return NAG.format(plik=f"r-aut-{u}.yaml") + f"""# R-AUT/IO{nr}: {opis}
# Sprzęt: {sp['M-IO']['nazwa']}; mapa zacisków i paczki z {sp['M-IO']['konfiguracja']} ({sp['paczki']['ref']}). Wersję płytki sprawdzić na dostarczonym urządzeniu.
substitutions:
  name: r-aut-{u}
  friendly_name: R-AUT IO{nr}
  serial_prefix: esp

esphome:
  name: ${{name}}
  friendly_name: ${{friendly_name}}
  on_boot:
    - priority: 1001
      then:
        - lambda: |-
            gpio_reset_pin((gpio_num_t)14);
            gpio_reset_pin((gpio_num_t)15);

esp32:
  board: nodemcu-32s
  framework:
    type: esp-idf

ethernet:
  id: eth
  type: LAN8720
  mdc_pin: GPIO23
  mdio_pin: GPIO18
  clk:
    pin: GPIO0
    mode: CLK_EXT_IN
  phy_addr: 1
  power_pin: GPIO16

packages:
  boneio:
    url: {sp['paczki']['repo']}
    ref: {sp['paczki']['ref']}
    files:
""" + "".join(f"      - {f}\n" for f in baza + paki) + WSP.format(ukl=u) + tresc


def wej(sp, rodzaj, n, nazwa, id_, tresc="", filtr="[delayed_on: 20ms, delayed_off: 20ms]", extra=""):
    e, b = sp[rodzaj]["wejscia"][n]
    return f"""  - platform: gpio
    name: "{nazwa}"
    id: {id_}
    pin:
      pcf8574: {e}
      number: {b}
      mode:
        input: true
      inverted: true
    filters: {filtr}
{extra}{tresc}"""


def io1(m, P, sp):
    p = P["IO1"]
    t = "\nlight:\n"
    for d, n in (("DO01", "Ku1 — blat"), ("DO03", "Śl1 — śluza (poza pilotażem)"), ("DO04", "Sp1 — spiżarnia"), ("DO05", "PG1 — techniczne (poza pilotażem)"), ("DO06", "Sp2 — LED półek"), ("DO13", "Ku4 — światło główne kuchni")):
        i = p[d].lower().replace("ś", "s")
        t += f"""  - platform: binary                       # {d}
    name: "{n}"
    id: {i}
    output: out_{d[2:]}
    restore_mode: ALWAYS_OFF
"""
    t += "\nswitch:\n"
    for d, n, i in (("DO07", "DIM1.SW1 — S1", "sw_s1"), ("DO08", "DIM1.SW2 — S2", "sw_s2"), ("DO09", "DIM2.SW1 — J1", "sw_j1"), ("DO12", "DIM3.SW1 — J4", "sw_j4")):
        t += f"""  - platform: output                       # {d}: lustro klawisza na wejście ściemniacza (krótko = zał./wył., przytrzymanie = ściemnianie)
    name: "{n}"
    id: {i}
    output: out_{d[2:]}
    restore_mode: ALWAYS_OFF
    internal: true
"""
    for d, n, i in (("DO10", "Zasilacze LZ-S (S3, S4)", "lz_s"), ("DO11", "Zasilacze LZ-J (J2)", "lz_j")):
        t += f"""  - platform: output                       # {d}: po starcie ZAŁ. — taśmy działają z klawiszy PWM także bez sieci; HA może wyłączać na noc
    name: "{n}"
    id: {i}
    output: out_{d[2:]}
    restore_mode: ALWAYS_ON
"""
    t += """  - platform: output                       # DO15: przekaźnik pośredni 24 V, styk bez napięcia do puszki Option Box rekuperatora (C483)
    name: "Wietrzenie — rekuperator na 3. biegu"
    id: wietrzenie
    output: out_15
    restore_mode: ALWAYS_OFF
    on_turn_on:                              # także po załączeniu z HA (wilgotność, CO₂): zawsze kończy się samo
      - script.execute: koniec_wietrzenia
    on_turn_off:
      - script.stop: koniec_wietrzenia

script:
  - id: koniec_wietrzenia
    mode: restart
    then:
      - delay: 30min
      - switch.turn_off: wietrzenie
"""
    lus = lambda s: f"    on_press:\n      - switch.turn_on: {s}\n    on_release:\n      - switch.turn_off: {s}\n"
    ob = lambda *l: "    on_press:\n" + "".join(f"      - light.turn_on: {x}\n" for x in l) + "    on_release:\n" + "".join(f"      - light.turn_off: {x}\n" for x in l)
    t += "\nbinary_sensor:\n"
    t += wej(sp, "M-IO", 1, "KL10.k1 — J1", "kl10_k1", lus("sw_j1")) + wej(sp, "M-IO", 2, "KL11.k1 — J1", "kl11_k1", lus("sw_j1"))
    t += wej(sp, "M-IO", 3, "KL24.k1 — S1", "kl24_k1", lus("sw_s1")) + wej(sp, "M-IO", 4, "KL24.k2 — S2", "kl24_k2", lus("sw_s2"))
    t += wej(sp, "M-IO", 5, "KL25.k1 + KL26.k1 — Gotowanie: Ku1 + Ku4, przytrzymanie: wyłącz kuchnię", "kl25_k1", krotko_dlugo("""if:
              condition:
                or:
                  - light.is_on: ku1
                  - light.is_on: ku4
              then:
                - light.turn_off: ku1
                - light.turn_off: ku4
              else:
                - light.turn_on: ku1
                - light.turn_on: ku4""", "light.turn_off: ku1\n          - light.turn_off: ku4"))      # KL26: styki równolegle na tych samych wejściach
    t += wej(sp, "M-IO", 6, "KL26.k2 — wyłącz kuchnię", "kl26_k2", """    on_press:                                # Ku2, Ku3, Ku6 gasi ten sam styk podłączony do PWM1.IN6 — bez sieci
      - light.turn_off: ku1
      - light.turn_off: ku4
""")
    t += wej(sp, "M-IO", 7, "MW5 — obecność przy schodach", "mw5", extra="    device_class: occupancy\n")
    for n, c, l in ((8, "CZ3", ("sl1",)), (9, "CZ4", ("sp1", "sp2")), (10, "CZ5", ("pg1",))):
        t += wej(sp, "M-IO", n, f"{c} — obecność", c.lower(), ob(*l), "[delayed_off: 120s]" if c == "CZ5" else "[delayed_off: 1s]", "    device_class: occupancy\n")
    t += wej(sp, "M-IO", 11, "TK01 — czopuch kominka < 60 °C", "tk01") + wej(sp, "M-IO", 12, "K-OK — okap zezwolony", "k_ok")
    t += wej(sp, "M-IO", 13, "PP-OK — okap pracuje, nawiew KN otwarty", "pp_ok", extra="    device_class: running\n")
    t += wej(sp, "M-IO", 14, "KL25.k4 — Wietrzenie 30 min, przytrzymanie: koniec", "kl25_k4", krotko_dlugo("switch.turn_on: wietrzenie\n          - script.execute: koniec_wietrzenia", "switch.turn_off: wietrzenie"))
    t += wej(sp, "M-IO", 15, "KL25.k2 — Nastrój: przytrzymanie ściemnia J1", "kl25_k2", """    on_multi_click:                          # krótko: Ku6 i Ku3 w PWM1, J1 dołącza przez HA (ha_automatyzacje.yaml); lustro na DIM2.SW1 tylko przy przytrzymaniu
      - timing: [ON for at least 0.6s]
        then:
          - switch.turn_on: sw_j1
    on_release:
      - switch.turn_off: sw_j1
""")
    t += "# Blokada okapu przy paleniu w kominku jest sprzętowa (TK01 NC w szeregu z cewką K-OK); Nawiew KN-1.11 otwiera przekaźnik prądowy PP-OK. DI11–DI13 służą wyłącznie do odczytu stanu.\n"
    return io(1, p, sp, t, "oświetlenie 1.09–1.14, zasilacze LED, odczyt blokady okapu")


def io2(m, P, sp):
    p = P["IO2"]
    t = """
globals:
  - id: wiatr_blokada
    type: bool
    restore_value: no
    initial_value: "false"
  - id: taras_zamkniety                      # brak sygnału z SATEL = drzwi traktowane jako otwarte, N7 nie zjedzie za wychodzącym
    type: bool
    restore_value: no
    initial_value: "false"

switch:
"""
    for n in m.inst["napedy"]:
        a, b = (int(x[2:]) for x in re.findall(r"DO\d+", n["ster"]))
        i = n["id"].lower()
        t += f"""  - platform: output                       # DO{a:02d}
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
    t += """  - platform: output                       # DO09
    name: "GN30 — pompka cyrkulacji CWU"
    id: gn30
    output: out_09
    restore_mode: ALWAYS_OFF

cover:
"""
    for n in m.inst["napedy"]:
        i, fas = n["id"].lower(), "WIATR" in n["uwagi"]
        ruch = lambda kier, wc: "".join(f"{wc}- {x}\n" for x in (f"switch.turn_off: {i}_zal", "delay: 300ms", f"switch.turn_{kier}: {i}_kier", "delay: 300ms", f"switch.turn_on: {i}_zal"))
        zam = (f"      - if:\n          condition:\n            lambda: return !id(wiatr_blokada){' && id(taras_zamkniety)' if i == 'n7' else ''};\n          then:\n" + ruch("on", "            ") + f"          else:\n            - cover.stop: {i}\n") if fas else ruch("on", "      ")
        t += f"""  - platform: time_based                   # {n['opis']}; {n['obwod']}, {n['kabel']}
    name: "{n['id']} — {n['opis'].split(',')[0]}"
    id: {i}
    device_class: {'blind' if fas else 'curtain'}
    open_duration: 60s                       # czas z rev2 — zmierzyć przy uruchomieniu
    close_duration: 60s
    has_built_in_endstop: true
    open_action:
{ruch('off', '      ')}    close_action:
{zam}    stop_action:
      - switch.turn_off: {i}_zal
"""
    t += "\nbinary_sensor:\n"
    for nr, kl, g, ak in ((1, "KL11.k3", ("n7", "n8"), "open"), (2, "KL11.k4", ("n7", "n8"), "close"), (3, "KL24.k5", ("n5", "n6"), "open"), (4, "KL24.k6", ("n5", "n6"), "close")):
        t += wej(sp, "M-IO", nr, f"{kl} — {' + '.join(x.upper() for x in g)} {'otwórz' if ak == 'open' else 'zamknij'}, w ruchu: stop", kl.lower().replace(".", "_"),
                 "    on_press:\n" + "".join(f"      - if:\n          condition:\n            lambda: return id({x}).current_operation != esphome::cover::COVER_OPERATION_IDLE;\n          then:\n            - cover.stop: {x}\n          else:\n            - cover.{ak}: {x}\n" for x in g))
    t += wej(sp, "M-IO", 11, "KL25.k3 — Osłony jadalni N7 + N8 w górę i w dół, w ruchu: stop", "kl25_k3", krotko_dlugo("""if:
              condition:
                lambda: return id(n7).current_operation != esphome::cover::COVER_OPERATION_IDLE || id(n8).current_operation != esphome::cover::COVER_OPERATION_IDLE;
              then:
                - cover.stop: n7
                - cover.stop: n8
              else:
                - if:
                    condition:
                      lambda: return id(n8).position > 0.5f;   # kierunek według zasłony N8: żaluzję N7 może zatrzymać wiatr albo otwarte drzwi
                    then:
                      - cover.close: n7
                      - cover.close: n8
                    else:
                      - cover.open: n7
                      - cover.open: n8""", "cover.stop: n7\n          - cover.stop: n8"))
    t += wej(sp, "M-IO", 12, "KT09 — drzwi tarasowe jadalni zamknięte (SATEL, styk przekaźnika)", "kt09", """    on_press:
      - lambda: id(taras_zamkniety) = true;
    on_release:                              # otwarcie w czasie opuszczania zatrzymuje żaluzję
      - lambda: id(taras_zamkniety) = false;
      - if:
          condition:
            lambda: return id(n7).current_operation == esphome::cover::COVER_OPERATION_CLOSING;
          then:
            - cover.stop: n7
""")
    fas = [n["id"].lower() for n in m.inst["napedy"] if "WIATR" in n["uwagi"]]
    t += wej(sp, "M-IO", 5, "WIATR — WS02", "wiatr", "    on_press:\n      - lambda: id(wiatr_blokada) = true;\n" + "".join(f"      - cover.open: {x}\n" for x in fas) + "    on_release:\n      - lambda: id(wiatr_blokada) = false;\n",
             "[delayed_on: 1s, delayed_off: 15min]", "    device_class: safety\n")
    t += wej(sp, "M-IO", 6, "UPS-OK", "ups_ok") + wej(sp, "M-IO", 7, "W7 — zawór wody zamknięty", "w7_zamkniety") + wej(sp, "M-IO", 8, "W7 — zawór wody otwarty", "w7_otwarty")
    t += "# Odcięcie wody po zalaniu wykonuje SATEL sprzętowo; tu tylko odczyt położenia zaworu.\n"
    return io(2, p, sp, t, "żaluzje i karnisze N5–N8, pompka CWU, odczyt W7 i UPS")


def pwm(nr, sp, tresc, opis, kanaly):
    g = sp["M-PWM"]["kanaly"]
    t = NAG.format(plik=f"r-aut-pwm{nr}.yaml") + f"""# R-AUT/PWM{nr}: {opis}
# Sprzęt: {sp['M-PWM']['nazwa']}; zaciski z {sp['M-PWM']['konfiguracja']}. CH1–CH8 = CHL01–04, CHR01–04.
# gamma_correct 1.0: poziom w scenie = ułamek strumienia przyjęty w obliczeniach oświetlenia (PN-EN 12464-1).
substitutions:
  name: r-aut-pwm{nr}
  friendly_name: R-AUT PWM{nr}
  serial_prefix: dim2

esphome:
  name: ${{name}}
  friendly_name: ${{friendly_name}}

esp32:
  board: esp32-s3-devkitc-1
  framework:
    type: esp-idf

ethernet:
  id: eth
  type: W5500
  clk_pin: GPIO13
  mosi_pin: GPIO39
  miso_pin: GPIO38
  cs_pin: GPIO12
  interrupt_pin: GPIO2
  reset_pin: GPIO1
  clock_speed: 25MHz

i2c:
  sda: GPIO10
  scl: GPIO11
  scan: true
  frequency: 400kHz

pcf8574:
  - id: pcf_inputs
    address: 0x38
""" + WSP.format(ukl=f"pwm{nr}") + "\noutput:\n"
    for k in kanaly:
        t += f"  - platform: ledc\n    id: ch{k}\n    pin: {g[k]}\n    frequency: 1000Hz\n"
    return t + tresc


def krotko_dlugo(kr, dl):
    """Klawisz: krótkie naciśnięcie i przytrzymanie 0,6 s — dwie różne czynności, obie w module."""
    return f"""    on_multi_click:
      - timing: [ON for at most 0.5s, OFF for at least 0.1s]
        then:
          - {kr}
      - timing: [ON for at least 0.6s]
        then:
          - {dl}
"""


def sciemnianie(l):
    """Klawisz: krótko = przełącz, przytrzymanie = płynne ściemnianie naprzemiennie w górę i w dół."""
    return f"""    on_multi_click:
      - timing: [ON for at most 0.4s, OFF for at least 0.1s]
        then:
          - light.toggle: {l}
    on_press:
      - delay: 500ms
      - while:
          condition:
            binary_sensor.is_on: {{id}}
          then:
            - light.dim_relative:
                id: {l}
                relative_brightness: !lambda "return id({l}_gora) ? 0.04f : -0.04f;"
                transition_length: 80ms
            - delay: 100ms
    on_release:
      - lambda: id({l}_gora) = !id({l}_gora);
"""


def swiatlo(i, n, wy):
    return f"""  - platform: monochromatic
    name: "{n}"
    id: {i}
    output: {wy}
    default_transition_length: 1s
    gamma_correct: 1.0
    restore_mode: ALWAYS_OFF
"""


def glob(*l):
    return "\nglobals:\n" + "".join(f"  - id: {x}_gora\n    type: bool\n    restore_value: no\n    initial_value: \"true\"\n" for x in l)


def para(i, a, b):
    return f"""  - platform: template                     # dwa odcinki taśmy — ten sam poziom
    id: {i}
    type: float
    write_action:
      - output.set_level: {{id: ch{a}, level: !lambda return state;}}
      - output.set_level: {{id: ch{b}, level: !lambda return state;}}
"""


def pwm1(P, sp):
    k = lambda n, nazwa, i, l: wej(sp, "M-PWM", n, nazwa, i, sciemnianie(l).replace("{id}", i))
    t = para("wy_j2", 1, 2) + para("wy_ku3", 4, 5) + glob("j2", "j3", "ku2")
    t += "\nlight:\n" + swiatlo("j2", "J2 — stopnie", "wy_j2") + swiatlo("j3", "J3 — zasłona HS", "ch3") + swiatlo("ku3", "Ku3 — cokoły", "wy_ku3") + swiatlo("ku2", "Ku2 — półwysep", "ch6") + swiatlo("ku6", "Ku6 — kącik kawowy", "ch7")
    t += "\nbinary_sensor:\n" + k(1, "KL10.k2 — J2", "kl10_k2", "j2") + k(2, "KL11.k2 — J3", "kl11_k2", "j3") 
    t += wej(sp, "M-PWM", 3, "KL25.k1 + KL26.k1 — Gotowanie: Ku2 pełne, przytrzymanie: wyłącz LED kuchni", "kl25_k1", krotko_dlugo("""if:
              condition:                     # przygaszony Ku2 (Nastrój, Kolacja) najpierw rozjaśnia się do pełna, razem z Ku1 i Ku4
                lambda: return id(ku2).remote_values.is_on() && id(ku2).remote_values.get_brightness() > 0.9f;
              then:
                - light.turn_off: ku2
              else:
                - light.turn_on: {id: ku2, brightness: 1.0}""", "light.turn_off: ku2\n          - light.turn_off: ku3\n          - light.turn_off: ku6"))
    t += wej(sp, "M-PWM", 5, "KL25.k2 — Nastrój: Ku6 + Ku3 30 %, J1 przez HA", "kl25_k2", """    on_multi_click:                          # przytrzymanie obsługuje IO1.DI15 (ściemnianie J1)
      - timing: [ON for at most 0.5s, OFF for at least 0.1s]
        then:
          - if:
              condition:
                or:
                  - light.is_on: ku6
                  - light.is_on: ku3
              then:
                - light.turn_off: ku6
                - light.turn_off: ku3
                - homeassistant.event: {event: esphome.nastroj_jadalni, data: {stan: "off"}}
              else:
                - light.turn_on: ku6
                - light.turn_on: {id: ku3, brightness: 0.3}
                - homeassistant.event: {event: esphome.nastroj_jadalni, data: {stan: "on"}}
""")
    t += wej(sp, "M-PWM", 6, "KL26.k2 — wyłącz kuchnię (24 V)", "kl26_k2", "    on_press:\n      - light.turn_off: ku2\n      - light.turn_off: ku3\n      - light.turn_off: ku6\n")
    t += wej(sp, "M-PWM", 4, "MW5 — schody", "mw5", """    on_press:                                # próg jasności ustawiony w czujniku; noc 22–6: 10 %, poza tym i bez zegara: 30 % (sceny E4B)
      - light.turn_on:
          id: j2
          brightness: !lambda |-
            auto t = id(czas).now();
            return (t.is_valid() && (t.hour >= 22 || t.hour < 6)) ? 0.10f : 0.30f;
    on_release:
      - light.turn_off: j2
""", "[delayed_off: 1s]", "    device_class: occupancy\n")
    return pwm(1, sp, t, "LED stopni J2, zasłona J3, cokoły Ku3, półwysep Ku2, kącik kawowy Ku6", (1, 2, 3, 4, 5, 6, 7))


def pwm2(P, sp):
    cw = lambda i, n, a, b, c, z: f"""  - platform: cwww
    name: "{n}"
    id: {i}
    warm_white: ch{a}
    cold_white: ch{b}
    warm_white_color_temperature: {c} K
    cold_white_color_temperature: {z} K
    constant_brightness: true
    default_transition_length: 1s
    gamma_correct: 1.0
    restore_mode: ALWAYS_OFF
"""
    k = lambda n, nazwa, i, l: wej(sp, "M-PWM", n, nazwa, i, sciemnianie(l).replace("{id}", i))
    t = glob("s3", "s4") + "\nlight:\n" + cw("s3", "S3 — karnisz salonu", 1, 2, 1800, 4000) + cw("s4", "S4 — zabudowa TV", 3, 4, 2700, 6500)
    t += "\nbinary_sensor:\n" + k(1, "KL24.k3 — S3", "kl24_k3", "s3") + k(2, "KL24.k4 — S4", "kl24_k4", "s4")
    return pwm(2, sp, t, "LED karnisza S3 i zabudowy TV S4 (regulacja barwy)", (1, 2, 3, 4))


def sceny(m):
    """Sceny Home Assistant: poziomy z danych nadrzędnych, po jednej encji na kanał."""
    ENC = {"Ku1": "light.r_aut_io1_ku1_blat", "Ku2": "light.r_aut_pwm1_ku2_polwysep", "Ku3": "light.r_aut_pwm1_ku3_cokoly", "Ku4": "light.r_aut_io1_ku4_swiatlo_glowne_kuchni", "J4": "light.dim3_o1_j4", "Ku6": "light.r_aut_pwm1_ku6_kacik_kawowy", "J1": "light.dim2_o1_j1",
           "J2": "light.r_aut_pwm1_j2_stopnie", "J3": "light.r_aut_pwm1_j3_zaslona_hs", "S1": "light.dim1_o1_s1", "S2": "light.dim1_o2_s2", "S3": "light.r_aut_pwm2_s3_karnisz_salonu", "S4": "light.r_aut_pwm2_s4_zabudowa_tv"}
    BAR = {("Kolacja", "S3"): 2400, ("Film", "S4"): 6500}
    out = []
    for n, poz in m.inst["sceny"].items():
        e = {}
        for g, enc in ENC.items():
            o = next(x["id"] for x in m.inst["oprawy"] + m.inst["led"] if x["id"].startswith(g))
            v = poz.get(o, 1.0)
            e[enc] = {"state": "on" if v else "off"}
            if v and g not in ("Ku1", "Ku4"):
                e[enc]["brightness"] = round(v * 255)
            if v and (n, g) in BAR:
                e[enc]["color_temp_kelvin"] = BAR[n, g]
        out.append(dict(id="strefa_dzienna_" + re.sub(r"\W+", "_", n.split(" (")[0].lower().replace("ł", "l")), name=f"Strefa dzienna — {n}", entities=e))
    return NAG.format(plik="ha_sceny.yaml") + "# Dołączyć w Home Assistant: scene: !include ha_sceny.yaml. Nazwy encji sprawdzić po adopcji urządzeń.\n" + yaml.dump(out, allow_unicode=True, sort_keys=False)


def automatyzacje():
    """Dodatki Home Assistant; bez nich działają wszystkie klawisze, brakuje tylko J1 po krótkim k2 i wietrzenia z czujników."""
    glosniki = ["media_player.wiim_kuchnia", "media_player.wiim_taras"]
    A = [dict(id="gong_domofonu", alias="Domofon: gong w kuchni i na tarasie, telefony", mode="restart",
              description="P-233. Nazwy encji i pliki dźwięku ustawić po doborze stacji i czytnika. Muzyka powinna wrócić po gongu, sprawdzić na wzmacniaczach WiiM. W nocy (założenie 22–7) tylko panel i telefony.",
              triggers=[dict(trigger="state", entity_id="binary_sensor.furtka_dzwonek", to="on", id="furtka"), dict(trigger="state", entity_id="binary_sensor.drzwi_dzwonek", to="on", id="drzwi")],
              actions=[dict(event="dzwonek_domofonu", event_data=dict(miejsce="{{ trigger.id }}")),
                       dict(action="notify.domownicy", continue_on_error=True, data=dict(title="Domofon", message="{{ 'Ktoś dzwoni do furtki' if trigger.id == 'furtka' else 'Ktoś dzwoni do drzwi' }}")),
                       {"if": [dict(condition="time", after="07:00:00", before="22:00:00")],
                        "then": [dict(action="media_player.play_media", continue_on_error=True, target=dict(entity_id=glosniki),
                                      data=dict(announce=True, media_content_type="music", media_content_id="media-source://media_source/local/gong_{{ trigger.id }}.mp3"))]}]),
         dict(id="nastroj_j1", alias="Nastrój: lampa nad stołem razem z LED kuchni", mode="restart",
              triggers=[dict(trigger="event", event_type="esphome.nastroj_jadalni")],
              actions=[{"if": [dict(condition="template", value_template="{{ trigger.event.data.stan == 'on' }}")],
                        "then": [dict(action="light.turn_on", target=dict(entity_id="light.dim2_o1_j1"), data=dict(brightness_pct=60))],
                        "else": [dict(action="light.turn_off", target=dict(entity_id="light.dim2_o1_j1"))]}]),
         dict(id="wietrzenie_auto", alias="Wietrzenie: wilgotność lub CO₂ w strefie dziennej", mode="single",
              description="TH03. Progi 65 % i 1000 ppm to założenie, ustawić po pierwszych tygodniach. Moduł kończy wietrzenie sam po 30 min; sprawdzenie co 30 min przedłuża je, gdy powietrze nadal jest złe.",
              triggers=[dict(trigger="numeric_state", entity_id="sensor.th03_wilgotnosc", above=65, **{"for": "00:03:00"}),
                        dict(trigger="numeric_state", entity_id="sensor.th03_co2", above=1000, **{"for": "00:05:00"}), dict(trigger="time_pattern", minutes="/30")],
              conditions=[dict(condition="or", conditions=[dict(condition="numeric_state", entity_id="sensor.th03_wilgotnosc", above=65), dict(condition="numeric_state", entity_id="sensor.th03_co2", above=1000)])],
              actions=[dict(action="switch.turn_on", target=dict(entity_id="switch.r_aut_io1_wietrzenie_rekuperator_na_3_biegu"))])]
    return NAG.format(plik="ha_automatyzacje.yaml") + "# Dołączyć w Home Assistant: automation: !include ha_automatyzacje.yaml. Nazwy encji sprawdzić po adopcji urządzeń.\n" + yaml.dump(A, allow_unicode=True, sort_keys=False)


def main():
    S.katalogi()
    m = Model()
    sp = yaml.safe_load((S.DANE / "sprzet_automatyki.yaml").read_text(encoding="utf-8"))
    P, K = przydzial(m.inst), S.WYJ["auto"]
    w = kontrole(m, P, sp)
    pl = {"r-aut-io1.yaml": io1(m, P, sp), "r-aut-io2.yaml": io2(m, P, sp), "r-aut-pwm1.yaml": pwm1(P, sp), "r-aut-pwm2.yaml": pwm2(P, sp)}
    for n, t in pl.items():                                                      # `esphome config` nie sprawdza C++; resztka szablonu Pythona wychodziła dopiero w kompilacji
        reszt = re.findall(r"\{'[^\n]*|\{(?!name}|friendly_name})[A-Za-z_]\w*(?:\[[^\]\n]*\])?\}", t)
        w.append([n, "bez resztek szablonu", "; ".join(reszt[:3]) or "brak", "BŁĄD" if reszt else "OK"])
    n7 = pl["r-aut-io2.yaml"].split("id: n7\n", 1)[-1].split("close_action:", 1)[-1].split("stop_action:", 1)[0]
    w.append(["N7", "zjazd tylko przy zamkniętych drzwiach tarasowych", "warunek taras_zamkniety w close_action", "OK" if "&& id(taras_zamkniety)" in n7 else "BŁĄD"])
    for n, t in {**pl, "ha_sceny.yaml": sceny(m), "ha_automatyzacje.yaml": automatyzacje()}.items():
        (K / n).write_text(t, encoding="utf-8", newline="\n")
    (K / "secrets.przyklad.yaml").write_text("# Skopiować do secrets.yaml i wpisać własne wartości (klucz API: 32 bajty base64). Pliku secrets.yaml nie przekazywać z dokumentacją.\n" + "".join(
        f'api_key_{u}: "WPISAC — openssl rand -base64 32"\nota_{u}: "WPISAC"\n' for u in ("io1", "io2", "pwm1", "pwm2")), encoding="utf-8")
    if "--bez-esphome" not in sys.argv:
        rob = S.WYJ["rob"] / "esphome"
        rob.mkdir(exist_ok=True)
        los = lambda: base64.b64encode(os.urandom(32)).decode()                  # klucze jednorazowe, tylko do walidacji składni
        (rob / "secrets.yaml").write_text("".join(f'api_key_{u}: "{los()}"\nota_{u}: "test"\n' for u in ("io1", "io2", "pwm1", "pwm2")), encoding="utf-8")
        env = {**os.environ, "PYTHONUTF8": "1", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.sslBackend", "GIT_CONFIG_VALUE_0": "schannel"} if os.name == "nt" else None   # certyfikaty z magazynu Windows (antywirus)
        for n, t in pl.items():
            (rob / n).write_text(t, encoding="utf-8", newline="\n")
            r = subprocess.run(["uvx", "--native-tls", "--python", getattr(sys, "_base_executable", sys.executable), "--with", "pip-system-certs", f"esphome@{sp['esphome']}", "config", n], cwd=rob, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
            ok = r.returncode == 0 and "Configuration is valid" in r.stdout + r.stderr
            w.append([n, f"esphome {sp['esphome']} config", "konfiguracja poprawna" if ok else "\n".join(z for z in (r.stdout + r.stderr).splitlines() if not z.startswith(("INFO", "WARNING")))[-1800:], "OK" if ok else "BŁĄD"])
    with open(S.WYJ["qa"] / "automatyka.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([["Element", "Sprawdzenie", "Stan", "Wynik"]] + w)
    zle = [x for x in w if x[-1] != "OK"]
    print(f"automatyka: {len(w)} sprawdzeń, błędów {len(zle)}")
    for x in zle:
        print("  ", *x)
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
