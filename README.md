# Dom Jednorodzinny Bagnówka — Projekt Wnętrz i Projekt Techniczny Instalacji

Repozytorium kompletnego projektu wykończenia wnętrz, instalacji sanitarnych (WOD-KAN, CO, chłodzenie pasywne, rekuperacja, klimatyzacja), instalacji elektrycznych i systemu Smart Home (**BoneIO / ESPHome / Home Assistant / SATEL**) dla domu jednorodzinnego w Białymstoku (dz. nr 21/27, parter + poddasze).

> [!IMPORTANT]
> **Prywatność:** Repozytorium zawiera dane i dokumentację projektu prywatnego inwestora — na GitHubie musi mieć status **Private**. Pliki sekretów (`secrets.yaml`, `.env`, klucze) są wykluczone przez [`.gitignore`](.gitignore).

---

## Architektura projektu (model hybrydowy: pokoje + centralne instalacje)

```text
C:\Projects\Bagnowka\
├── 00_Wejscie\                     # Dokumenty bazowe TYLKO DO ODCZYTU (PB, PWK, PT IS, rev2, funkcjonalny)
├── 01_Baza_Domu\                   # JEDYNE ŹRÓDŁO PRAWDY (SSOT) dla całego domu
│   ├── budynek.yaml                # Geometria murów, otworów, stropu, rzędnych
│   ├── standardy.yaml              # Kierunek stylistyczny K1, paleta PBR, stałe zasady, rejestr zmian
│   ├── katalog_produktow.yaml      # Wspólny katalog rzeczywistych produktów (AGD, ceramika, oprawy, SH)
│   └── instalacje\                 # Centralne systemy (przekrój pionowy całego domu!)
│       ├── wod_kan.yaml            # Przybory, piony, kolektory, średnice
│       ├── ogrzewanie_co.yaml      # 19 pętli CO01/CO02, ogrzewanie ścienne, chłodzenie pasywne
│       ├── wentylacja_ac.yaml      # Rekuperacja Zehnder Q600, kanały 51×132, kompensacja okapu
│       ├── elektryka_sh.yaml       # Rozdzielnice, moduły BoneIO/Shelly, rezerwy, pytania inwestora
│       ├── punkty_parter_baza.json # Współrzędne i parametry 292 punktów elektrycznych/SH + 76 opraw
│       └── teren_ogrod.yaml        # Instalacje terenu i ich połączenia z domem (gniazda, słupki, oświetlenie, sondy PC, woda, kanalizacja)
├── 02_Kondygnacje\                 # Praca iteracyjna POMIESZCZENIE PO POMIESZCZENIU
│   ├── 01_Parter\                  # 1.01_Wiatrolap … 1.15_Garaz
│   │   └── <kod_pokoju>\
│   │       ├── pokoj.yaml          # Dane mebli, posadzki i detali wyłącznie tego pokoju
│   │       ├── STATUS.md           # Status 3 bramek + uwagi inwestora
│   │       ├── 01_funkcja\         # Rzut 2D / ergonomia (Bramka 1)
│   │       ├── 02_wnetrze\         # Wizualizacje 3D / detale (Bramka 2)
│   │       └── 03_instalacje\      # wyciag_instalacji.md (generowany automatycznie — Bramka 3)
│   ├── 02_Poddasze\                # 2.01_Komunikacja … 2.07_Strych_techniczny (baza PD09)
│   └── 03_Zewnetrze\               # Teren i ogród E6: teren.yaml, STATUS.md, 01_funkcja\, 02_zielen\ (+ wizualizacje), 03_instalacje\
├── 03_Projekt_Techniczny_Domu\     # SCALONY PROJEKT TECHNICZNY CAŁEGO DOMU (dla ekip i uzgodnień)
│   ├── 01_Projekt_Wnetrz\          # Tomy 01–05 (koncepcja, wizualizacje, funkcja, wykończenie, zabudowy)
│   ├── 02_Instalacje_Sanitarne\    # Tomy 07–10 (WOD-KAN, CO/chłodzenie, rekuperacja, klimatyzacja)
│   ├── 03_Instalacje_Elektryczne\  # Tomy 06, 11, 13 (oświetlenie, elektryka, rozdzielnice)
│   ├── 04_SmartHome_i_Teletechnika\ # Tom 12 + zwalidowane konfiguracje ESPHome (pt02_*.yaml)
│   ├── 05_Koordynacja_BIM_CAD\     # Tom 14, Blender, IFC4/Bonsai, 18 arkuszy CAD A2 (PDF)
│   ├── 06_Zestawienia_i_Kontrola\  # Tomy 00, 15 (XLSX), 16 (QA), 17 (zmiany PT01→PT02)
│   └── 07_Zagospodarowanie_Terenu_i_Ogrod\ # Tom 19 (ogród E6), 14 arkuszy PDF + DWG, 17 zestawień CSV, koordynacja teren ↔ dom
└── Srodowisko\                     # Silnik Python/Blender/FreeCAD/CADCraft, skrypty (pt2\, ogrod\), szablony, normy
```

> Wszystkie wcześniejsze wydania historyczne (`PT01`, `PT02` sprzed restrukturyzacji, `PD01–PD09`, `P1–P4`, `Projekt wnetrz` E0–E5 oraz rev. A–G ogrodu) są bezpiecznie zarchiwizowane poza repozytorium w `C:\Projects\Bagnowka_Archiwum\`.

---

## Metodyka pracy — 3 bramki odbioru pokoju

Aby uniknąć przeróbek instalacji podczas dopracowywania wnętrz, każde pomieszczenie przechodzi 3 kolejne bramki:

1. **Bramka 1 — Funkcja 2D (`01_funkcja/`)** — układ ścian, drzwi, mebli, ergonomia i przejścia (zatwierdzenie układu).
2. **Bramka 2 — Wnętrze 3D (`02_wnetrze/`)** — stylistyka, okładziny, materiały, lustra, zabudowy i wizualizacje (zatwierdzenie estetyki).
3. **Bramka 3 — Instalacje i Smart Home (`03_instalacje/` → `01_Baza_Domu/instalacje/`)** — dopiero po zamrożeniu Bramki 1 i 2 finalizujemy WOD-KAN, CO, wentylację, elektrykę, oprawy, gniazda, przyciski i rozdzielnice oraz przeliczamy cały dom do `03_Projekt_Techniczny_Domu/`.

### Synchronizacja i przebudowa całego domu

Po każdej zmianie w `pokoj.yaml` lub `01_Baza_Domu/`:

```powershell
# 1. Scal wszystkie pokoje + odśwież wyciągi 03_instalacje/wyciag_instalacji.md + przelicz model
.\Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --model

# 2. (Po zamknięciu partii pokoi) przelicz instalacje, CAD, BIM, wizualizacje i opublikuj do 03_Projekt_Techniczny_Domu\
.\Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --model --publikuj

# 3. Tylko ogród: kontrole ogród ↔ dom + publikacja E6 do 07_Zagospodarowanie_Terenu_i_Ogrod\ i bramek 03_Zewnetrze\
.\Srodowisko\.venv\Scripts\python.exe -X utf8 Srodowisko\narzedzia\pt2\scal_dom.py --publikuj --tylko-ogrod
```

Każde uruchomienie `scal_dom.py` sprawdza też połączenia ogród ↔ dom (kontrole KT-01…KT-15, `Srodowisko/narzedzia/ogrod/teren_dom.py`): wynik trafia do `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`, a przyłącza terenu przechodzące przez ściany — do sekcji 5 wyciągów pomieszczeń.

---

## Tablica postępu pomieszczeń (22 pomieszczenia)

### Parter (`02_Kondygnacje/01_Parter/`)

| Kod | Pomieszczenie | Status bieżący | Plik statusu |
|---|---|---|---|
| **1.01** | Wiatrołap | `ZATWIERDZONE (Bramka 1 i 2)` — Wersja 3 v5 + ścianka loftowa + lustra 38/110 cm | [`STATUS.md`](02_Kondygnacje/01_Parter/1.01_Wiatrolap/STATUS.md) |
| **1.02** | Komunikacja | `SZKIC_PT02` — do przeglądu uwag | [`STATUS.md`](02_Kondygnacje/01_Parter/1.02_Komunikacja/STATUS.md) |
| **1.03** | Pralnia | `SZKIC_PT02` — zsynchronizowana z PD09 (`WK-01`) | [`STATUS.md`](02_Kondygnacje/01_Parter/1.03_Pralnia/STATUS.md) |
| **1.04** | Gabinet / pokój gościnny | `SZKIC_PT02` — biurko 160×80 + sofa | [`STATUS.md`](02_Kondygnacje/01_Parter/1.04_Gabinet/STATUS.md) |
| **1.05** | Łazienka rodziców | `SZKIC_PT02` — Corian 180 + kabina 100×100 | [`STATUS.md`](02_Kondygnacje/01_Parter/1.05_Lazienka_rodzicow/STATUS.md) |
| **1.06** | Garderoba rodziców | `SZKIC_PT02` — 4,0 mb szaf, `SW14` pełna | [`STATUS.md`](02_Kondygnacje/01_Parter/1.06_Garderoba_rodzicow/STATUS.md) |
| **1.07** | Sypialnia rodziców | `SZKIC_PT02` — łóżko 180×200 + TV 75″ bez wnęki | [`STATUS.md`](02_Kondygnacje/01_Parter/1.07_Sypialnia_master/STATUS.md) |
| **1.08** | WC gościnne | `SZKIC_PT02` — płytki 3D + V&B + lustro LED | [`STATUS.md`](02_Kondygnacje/01_Parter/1.08_WC_goscinne/STATUS.md) |
| **1.09** | Salon | `SZKIC_PT02` — kominek v3 + fotel Noti Clapp | [`STATUS.md`](02_Kondygnacje/01_Parter/1.09_Salon/STATUS.md) |
| **1.10** | Jadalnia i schody | `ZATWIERDZONE (Bramka 1 i 2)` — opracowanie `P4 F` (7 ujęć + FreeCAD `ZS`) | [`STATUS.md`](02_Kondygnacje/01_Parter/1.10_Jadalnia_schody/STATUS.md) |
| **1.11** | Kuchnia | `ZATWIERDZONE (Bramka 1 i 2)` — opracowanie `P4 F` (12 ujęć + FreeCAD `KA–KS`) | [`STATUS.md`](02_Kondygnacje/01_Parter/1.11_Kuchnia/STATUS.md) |
| **1.12** | Garderoba wejściowa (śluza) | `ZATWIERDZONE (Bramka 1 i 2)` — zamknięta szafa z zaoblonym narożnikiem R240 + drzwi przesuwne | [`STATUS.md`](02_Kondygnacje/01_Parter/1.12_Garderoba_wejsciowa/STATUS.md) |
| **1.13** | Spiżarnia | `ZATWIERDZONE (Bramka 1 i 2)` — opracowanie `P4 F` (4 ujęcia; wymaga zgody IS `Z-3` na `S1/D4`) | [`STATUS.md`](02_Kondygnacje/01_Parter/1.13_Spizarnia/STATUS.md) |
| **1.14** | Pomieszczenie techniczne | `SZKIC_PT02` — PC 12 kW, CWU, BWT, RACK, R-AUT | [`STATUS.md`](02_Kondygnacje/01_Parter/1.14_Pomieszczenie_techniczne/STATUS.md) |
| **1.15** | Garaż dwustanowiskowy | `SZKIC_PT02` — 2 auta, RG-E/RG-A REI 60, PV/BESS, EV | [`STATUS.md`](02_Kondygnacje/01_Parter/1.15_Garaz/STATUS.md) |

### Poddasze (`02_Kondygnacje/02_Poddasze/`)

| Kod | Pomieszczenie | Status bieżący | Plik statusu |
|---|---|---|---|
| **2.01** | Komunikacja i schody | `BAZA_PD09` — do scalenia po parterze | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.01_Komunikacja/STATUS.md) |
| **2.02** | Pokój dziecka 1 (zachód) | `BAZA_PD09` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.02_Pokoj_dziecka_1/STATUS.md) |
| **2.03** | Pokój dziecka 2 (środek) | `BAZA_PD09` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.03_Pokoj_dziecka_2/STATUS.md) |
| **2.04** | Pokój dziecka 3 (wschód) | `BAZA_PD09` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.04_Pokoj_dziecka_3/STATUS.md) |
| **2.05** | Łazienka piętra z sauną (`WK-01`) | `BAZA_PD09` — zsyp zsynchronizowany z `1.03` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.05_Lazienka_pietro_sauna/STATUS.md) |
| **2.06** | Pokój 2.06 (multimedialny / sypialnia) | `BAZA_PD09` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.06_Sypialnia_pok_multimedialny/STATUS.md) |
| **2.07** | Strych techniczny (Zehnder Q600, RP1) | `BAZA_PD09` | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.07_Strych_techniczny/STATUS.md) |

### Teren i ogród (`02_Kondygnacje/03_Zewnetrze/`)

| Kod | Strefa | Status bieżący | Plik statusu |
|---|---|---|---|
| **ZEW** | Teren i ogród (E6 rev. H z 2026-12-12) | `E6_REV_H_CZEKA_NA_AKCEPTACJE` — koordynacja z domem: [`wyciag_instalacji.md`](02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md) | [`STATUS.md`](02_Kondygnacje/03_Zewnetrze/STATUS.md) |

---

## Podłączenie do GitHub (repozytorium prywatne + Git LFS)

Duże pliki (`.blend`, `.ifc`, `.pdf`, `.png`, `.jpg`, `.dwg`, `.step`, `.FCStd`, `.xlsx`) są śledzone przez **Git LFS** ([`.gitattributes`](.gitattributes)).

```powershell
git remote add origin https://github.com/<twoj-login>/bagnowka.git
git push -u origin main --tags
```
