# -*- coding: utf-8 -*-
"""Skrypt scalający modułowy projekt domu Bagnówka (SSOT: 01_Baza_Domu/ + 02_Kondygnacje/).

Działanie:
  1. Wczytuje globalne standardy, katalog produktów i centralne systemy instalacyjne z `01_Baza_Domu/`.
  2. Wczytuje wszystkie pokoje z `02_Kondygnacje/01_Parter/*/pokoj.yaml`.
  3. Regeneruje zbiorczy plik `Srodowisko/dane/parter_PT02.yaml` (zgodny ze wszystkimi narzędziami PT02)
     oraz synchronizuje `Srodowisko/dane/budynek.yaml` i `punkty_parter_baza.json`.
  4. Odświeża wyciągi instalacyjne `02_Kondygnacje/01_Parter/<pokoj>/03_instalacje/wyciag_instalacji.md`
     (z sekcją 5 — połączenia z terenem i ogrodem z `01_Baza_Domu/instalacje/teren_ogrod.yaml`).
  5. Sprawdza połączenia ogród ↔ dom (`Srodowisko/narzedzia/ogrod/teren_dom.py`, kontrole KT-01…KT-15) i zapisuje
     wyciąg strefy `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.
  6. Z flagą `--model` uruchamia `model_pt2.py` do `Srodowisko/_build/parter/`.
  7. Z flagą `--publikuj` kopiuje gotowe dokumenty z `Srodowisko/_build/parter/` do `03_Projekt_Techniczny_Domu/`
     oraz opracowanie ogrodu E6 z `Srodowisko/_build/ogrod/` do `03_Projekt_Techniczny_Domu/07_Zagospodarowanie_Terenu_i_Ogrod/`
     i do bramek `02_Kondygnacje/03_Zewnetrze/`; z `--tylko-ogrod` publikuje wyłącznie ogród.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
import yaml

ROOT = Path(r'C:\Projects\Bagnowka')
sys.path.insert(0, str(ROOT / 'Srodowisko/narzedzia/ogrod'))
import teren_dom as TD  # noqa: E402  ogród ↔ dom: kontrole, wyciąg strefy 03_Zewnetrze, publikacja E6
D_BAZA = ROOT / '01_Baza_Domu'
D_INST = D_BAZA / 'instalacje'
D_PAR = ROOT / '02_Kondygnacje/01_Parter'
D_TECH = ROOT / '03_Projekt_Techniczny_Domu'
D_DANE = ROOT / 'Srodowisko/dane'
D_BUILD = ROOT / 'Srodowisko/_build/parter'


def load_yaml(p: Path) -> dict:
    return yaml.safe_load(p.read_text('utf8')) or {}


class KatalogLoader(yaml.SafeLoader):
    """Duplikat m.in. pola źródła w YAML domyślnie nadpisuje poprawną wartość."""
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if key.value in seen:
                raise ValueError(f'Katalog • powtórzone pole {key.value} w wierszu {key.start_mark.line+1}')
            seen.add(key.value)
        return super().construct_mapping(node, deep=deep)


def katalog_z_tekstu(raw: str) -> dict:
    kat = yaml.load(raw, Loader=KatalogLoader)
    for symbol, produkt in kat['produkty'].items():
        if not str(produkt.get('zrodlo') or '').strip():
            raise ValueError(f'Katalog • {symbol} bez źródła')
    return kat


def scal_parter() -> tuple[dict, list[tuple[Path, dict]]]:
    std = load_yaml(D_BAZA / 'standardy.yaml')
    kat = katalog_z_tekstu((D_BAZA / 'katalog_produktow.yaml').read_text('utf8'))
    wk = load_yaml(D_INST / 'wod_kan.yaml')
    co = load_yaml(D_INST / 'ogrzewanie_co.yaml')
    wm = load_yaml(D_INST / 'wentylacja_ac.yaml')
    el = load_yaml(D_INST / 'elektryka_sh.yaml')

    posadzki_pom = {}
    meble = {}
    funkcje_pom = {}
    korekta_salon_109 = {}
    karnisze_extra = {}
    pokoje = []

    for rdir in sorted(p for p in D_PAR.iterdir() if p.is_dir() and (p / 'pokoj.yaml').exists()):
        py = load_yaml(rdir / 'pokoj.yaml')
        kod = str(py['pomieszczenie'])
        if 'funkcja_pralni' in py:
            funkcje_pom[kod] = py['funkcja_pralni']
        pokoje.append((rdir, py))
        if py.get('posadzka'):
            posadzki_pom[kod] = py['posadzka']
        for mk, mv in (py.get('meble') or {}).items():
            meble[mk] = mv
        if kod == '1.09' and py.get('wariant_salonu') == 'S1':
            from salon_model import korekta
            korekta_salon_109.update(korekta())
        elif py.get('korekta_salon_109'):
            korekta_salon_109.update(py['korekta_salon_109'])
        if py.get('karnisze_extra'):
            karnisze_extra.update(py['karnisze_extra'])

    merged = {
        'rewizja': std.get('rewizja', 'PT02'),
        'data': std.get('data', '2026-12-17'),
        'faza': std.get('faza', ''),
        'inwestor': std.get('inwestor', ''),
        'obiekt': std.get('projekt', ''),
        'status_prawny': std.get('status_prawny', ''),
        'kierunki_stylistyczne': std.get('kierunki_stylistyczne', {}),
        'paleta': std.get('paleta', {}),
        'posadzki_pom': posadzki_pom,
        'produkty': kat.get('produkty', {}),
        'meble': meble,
        'funkcje_pom': funkcje_pom,
        'korekta_salon_109': korekta_salon_109,
        'karnisze_extra': karnisze_extra,
        'wentylacja': wm.get('wentylacja', {}),
        'sanitarne': wk.get('sanitarne', {}),
        'ogrzewanie': co.get('ogrzewanie', {}),
        'smarthome_pt02': el.get('smarthome_pt02', []),
        'pytania_inwestora': el.get('pytania_inwestora', {}),
        'zmiany_pt01_pt02': std.get('zmiany_pt01_pt02', []),
    }

    out_yaml = D_DANE / 'parter_PT02.yaml'
    header = (
        "# WYGENEROWANO AUTOMATYCZNIE przez Srodowisko/narzedzia/pt2/scal_dom.py\n"
        "# Źródło prawdy (SSOT): 01_Baza_Domu/ + 02_Kondygnacje/01_Parter/*/pokoj.yaml\n"
    )
    out_yaml.write_text(header + yaml.safe_dump(merged, allow_unicode=True, sort_keys=False, width=120), 'utf8')

    # Synchronizuj budynek.yaml i punkty_parter_baza.json do Srodowisko/dane/
    if (D_BAZA / 'budynek.yaml').exists():
        shutil.copy2(D_BAZA / 'budynek.yaml', D_DANE / 'budynek.yaml')
    if (D_INST / 'punkty_parter_baza.json').exists():
        shutil.copy2(D_INST / 'punkty_parter_baza.json', D_DANE / 'punkty_parter_baza.json')

    return merged, pokoje


def odswiez_wyciagi(Y: dict, pokoje: list[tuple[Path, dict]], teren: tuple | None = None) -> None:
    model_json = D_BUILD / 'Model_PT02.json'
    if model_json.exists():
        mdata = json.loads(model_json.read_text('utf8'))
        pts = mdata.get('punkty', {})
        nrms = mdata.get('punkty_normalne', {})
    else:
        baza_pts = json.loads((D_INST / 'punkty_parter_baza.json').read_text('utf8'))
        pts = baza_pts.get('punkty', {})
        nrms = {}

    for rdir, py in pokoje:
        kod = str(py['pomieszczenie'])
        nazwa = py.get('nazwa', kod)
        el_pts = [(k, a) for k, a in sorted(pts.items()) if a[0] == kod]
        san_pts = [(k, v) for k, v in sorted(Y['sanitarne'].items()) if v['pom'] == kod]
        co_pts = [(k, v) for k, v in sorted(Y['ogrzewanie'].items()) if kod in str(v['pom'])]
        wm_pts = [(k, v) for k, v in sorted(Y['wentylacja'].items()) if k.endswith('-' + kod)]

        md = [
            f"# Wyciąg instalacji — {kod} {nazwa}\n",
            "> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**\n",
            f"## 1. Elektryka, oświetlenie i Smart Home ({len(el_pts)} punktów)",
        ]
        if el_pts:
            md += ["| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |",
                   "|---|---|---|---|---|---|---|"]
            for k, a in el_pts:
                md.append(f"| `{k}` | {a[1]} | {a[2]}, {a[3]}, {a[4]} | {nrms.get(k, '—')} | {a[9]} | {a[6]} / {a[5]} | {a[8]} |")
        else:
            md.append("_Brak przypisanych punktów._")

        md.append(f"\n## 2. Instalacje sanitarne WOD-KAN ({len(san_pts)} przyborów)")
        if san_pts:
            md += ["| ID | Przybór | DN [mm] | ZW / CW / Cyrk. | h [mm] | Pion | Źródło |",
                   "|---|---|---|---|---|---|---|"]
            for k, v in san_pts:
                yn = lambda b: 'TAK' if b else '—'
                dn = '—' if kod=='1.14' and not v['dn'] else f"DN{v['dn']}"
                md.append(f"| `{k}` | {v['opis']} | {dn} | {yn(v['zw'])} / {yn(v['cw'])} / {yn(v['cyrk'])} | {v['h']} | {v['pion']} | {v['zrodlo']} |")
        else:
            md.append("_Brak przyborów WOD-KAN w tym pomieszczeniu._")

        md.append(f"\n## 3. Ogrzewanie podłogowe / ścienne i chłodzenie ({len(co_pts)} pętli)")
        if co_pts:
            md += ["| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |",
                   "|---|---|---|---|---|---|---|---|"]
            for cid, c in co_pts:
                md.append(f"| `{cid}` | {c['rozdz']} | {c['typ']} | {c['rozstaw']} mm | {c['dl_m']} m | {c['q_w']} W | {'TAK' if c.get('chlodz') else 'NIE'} | {c['ts']} ({c['listwa']}) |")
        else:
            md.append("_Brak pętli CO._" if kod!='1.14' else "_PW IS nie przewiduje własnej pętli grzewczej w 1.14._")
        if kod=='1.14' and 'CO01' in pts:
            links = [(k, c) for k, c in sorted(Y['ogrzewanie'].items()) if c['rozdz']=='CO01']
            md.extend(["", f"### Rozdzielacz CO01 w 1.14 zasilający inne pomieszczenia ({len(links)} pętli)", "",
                       "| Pętla | Pokój | Moc | Długość PW | Sterowanie | Chłodzenie |","|---|---|---|---|---|---|"])
            for cid, c in links:
                md.append(f"| `{cid}` | {c['pom']} | {c['q_w']} W | {c['dl_m']} m | {c['ts']} • {c['listwa']} | {'TAK' if c.get('chlodz') else 'NIE'} |")
            md.extend(["",f"Razem **{sum(c['q_w'] for _,c in links)} W**. Odcinki od szafki i podział stref wg [IS-1.14](IS-1.14_T1.pdf). Długości końcowe po wyznaczeniu całych pętli w pokojach."])

        md.append(f"\n## 4. Wentylacja / Rekuperacja ({len(wm_pts)} punktów)")
        if wm_pts:
            md += ["| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |",
                   "|---|---|---|---|---|---|"]
            for k, v in wm_pts:
                rodz = 'Kompensacja okapu' if k.startswith('KN') else ('Nawiew' if k.startswith('N-') else 'Wywiew')
                md.append(f"| `{k}` | {rodz} | {v['q']} | {v['rury']} szt. | {v['xy'][0]}, {v['xy'][1]} | {v['uwaga']} |")
        else:
            md.append("_Brak punktów wentylacyjnych._")

        if teren:
            md += TD.sekcja_pokoju(teren[0], kod, teren[1])

        out = rdir / '03_instalacje/wyciag_instalacji.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text('\n'.join(md) + '\n', 'utf8')


def publikuj_z_buildu() -> None:
    mapping = [
        ('00_Audyt_i_Rejestr_Wymagan_PT02.pdf', '06_Zestawienia_i_Kontrola'),
        ('01_Koncepcja_Wnetrz_Parteru_PT02.pdf', '01_Projekt_Wnetrz'),
        ('02_Album_Wizualizacji_Parteru_PT02.pdf', '01_Projekt_Wnetrz'),
        ('03_Projekt_Funkcjonalny_Parteru_PT02.pdf', '01_Projekt_Wnetrz'),
        ('04_Projekt_Wykonczenia_Wnetrz_PT02.pdf', '01_Projekt_Wnetrz'),
        ('05_Projekt_Zabudow_Meblowych_PT02.pdf', '01_Projekt_Wnetrz'),
        ('06_Projekt_Oswietlenia_PT02.pdf', '03_Instalacje_Elektryczne'),
        ('07_Projekt_Instalacji_WOD_KAN_PT02.pdf', '02_Instalacje_Sanitarne'),
        ('08_Projekt_Ogrzewania_i_Chlodzenia_PT02.pdf', '02_Instalacje_Sanitarne'),
        ('09_Projekt_Rekuperacji_i_Wentylacji_PT02.pdf', '02_Instalacje_Sanitarne'),
        ('10_Projekt_Klimatyzacji_PT02.pdf', '02_Instalacje_Sanitarne'),
        ('11_Projekt_Instalacji_Elektrycznej_PT02.pdf', '03_Instalacje_Elektryczne'),
        ('12_Projekt_SmartHome_PT02.pdf', '04_SmartHome_i_Teletechnika'),
        ('13_Projekt_Rozdzielnic_i_Zabudow_Technicznych_PT02.pdf', '03_Instalacje_Elektryczne'),
        ('14_Projekt_Koordynacji_Miedzybranzowej_PT02.pdf', '05_Koordynacja_BIM_CAD'),
        ('15_Zestawienia_i_Kosztorys_PT02.xlsx', '06_Zestawienia_i_Kontrola'),
        ('16_Raport_Kontroli_Jakosci_PT02.pdf', '06_Zestawienia_i_Kontrola'),
        ('17_Raport_Zmian_PT01_PT02.pdf', '06_Zestawienia_i_Kontrola'),
    ]
    copied = 0
    for fn, sub in mapping:
        src = D_BUILD / fn
        if src.exists():
            dst = D_TECH / sub / fn
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    src18 = D_BUILD / '18_Modele_i_Pliki_Zrodlowe_PT02'
    for src, dst in [
        (src18 / 'Parter_PT02.blend', D_TECH / '05_Koordynacja_BIM_CAD/Parter_PT02.blend'),
        (src18 / 'IFC/Bagnowka_PT02.ifc', D_TECH / '05_Koordynacja_BIM_CAD/Bagnowka_PT02.ifc'),
        (src18 / 'IFC/Bagnowka_Bonsai_PT02.blend', D_TECH / '05_Koordynacja_BIM_CAD/Bagnowka_Bonsai_PT02.blend'),
    ]:
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    for sub, pat, dst_sub in [
        ('PDF', 'PT02-*.pdf', '05_Koordynacja_BIM_CAD/Arkusze_CAD_PDF'),
        ('DWG', 'PT02-*.dwg', '05_Koordynacja_BIM_CAD/Arkusze_CAD_DWG'),
        ('Automatyka', 'pt02_*.yaml', '04_SmartHome_i_Teletechnika'),
    ]:
        sdir = src18 / sub
        if sdir.exists():
            ddir = D_TECH / dst_sub
            ddir.mkdir(parents=True, exist_ok=True)
            for f in sorted(sdir.glob(pat)):
                shutil.copy2(f, ddir / f.name)
                copied += 1
    print(f"Opublikowano {copied} plików do 03_Projekt_Techniczny_Domu/")


def main():
    ap = argparse.ArgumentParser(description='Scal modułowe dane domu Bagnówka i zaktualizuj wyciągi.')
    ap.add_argument('--model', action='store_true', help='Uruchom także model_pt2.py (przebuduj Model_PT02.json)')
    ap.add_argument('--publikuj', action='store_true', help='Skopiuj wyniki buildu do 03_Projekt_Techniczny_Domu/')
    ap.add_argument('--tylko-ogrod', action='store_true', help='Z --publikuj: opublikuj tylko opracowanie ogrodu (bez tomów domu)')
    args = ap.parse_args()

    Y, pokoje = scal_parter()
    print(f"Scalono {len(pokoje)} pokoi parteru: {len(Y['meble'])} mebli, {len(Y['produkty'])} produktów, "
          f"{len(Y['sanitarne'])} pkt WOD-KAN, {len(Y['ogrzewanie'])} pętli CO, {len(Y['wentylacja'])} pkt wentylacji.")
    if args.model:
        py_exe = sys.executable
        res = subprocess.run([py_exe, '-X', 'utf8', str(ROOT / 'Srodowisko/narzedzia/pt2/model_pt2.py')], check=True)
    T, S = TD.wczytaj()
    K = TD.kontrole(T)
    n = {w: sum(r['wynik'] == w for r in K) for w in ('OK', 'UWAGA', 'NIE')}
    print(f"Teren i ogród ↔ dom: kontroli {len(K)} — OK {n['OK']}, UWAGA {n['UWAGA']}, NIE {n['NIE']}"
          + (" (" + ", ".join(r['nr'] for r in K if r['wynik'] == 'NIE') + ")" if n['NIE'] else ""))
    odswiez_wyciagi(Y, pokoje, (T, K))
    if not args.tylko_ogrod:
        subprocess.run([sys.executable, '-X', 'utf8',
                        str(ROOT / 'Srodowisko/narzedzia/pd10/wyciagi.py')], check=True)
    print(f"Odświeżono wyciągi 03_instalacje/wyciag_instalacji.md dla {len(pokoje)} pomieszczeń parteru.")
    TD.zapisz_wyciag(T, S, K)
    print("Odświeżono wyciąg strefy 02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md.")
    if args.publikuj:
        if not args.tylko_ogrod:
            publikuj_z_buildu()
        TD.publikuj(S, K)


if __name__ == '__main__':
    main()
