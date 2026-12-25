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
│       ├── ogrzewanie_co.yaml      # Rozdzielacze CO01/CO02 i chłodzenie pasywne (pętle: podlogowka_parter.yaml, podlogowka_poddasze.yaml)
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
│   ├── 02_Poddasze\                # 2.01_Komunikacja … 2.07_Strych_techniczny (PD10 i PD11)
│   └── 03_Zewnetrze\               # Teren i ogród E6: teren.yaml, STATUS.md, 01_funkcja\, 02_zielen\ (+ wizualizacje), 03_instalacje\
├── 03_Projekt_Techniczny_Domu\     # SCALONY PROJEKT TECHNICZNY CAŁEGO DOMU (dla ekip i uzgodnień)
│   ├── 01_…06_                    # Powstaną przy scaleniu; dziś resztki PT02 z 18.12.2026 (zob. README.md w katalogu)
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

Arkusze i pętle każdego pokoju: [Komplet_instalacji](02_Kondygnacje/Komplet_instalacji.md).

### Parter (`02_Kondygnacje/01_Parter/`)

| Kod | Pomieszczenie | Status bieżący | Plik statusu |
|---|---|---|---|
| **1.01** | Wiatrołap | Zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.01_Wiatrolap/STATUS.md) |
| **1.02** | Komunikacja | K1 do akceptacji | [`STATUS.md`](02_Kondygnacje/01_Parter/1.02_Komunikacja/STATUS.md) |
| **1.03** | Pralnia | W7, zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.03_Pralnia/STATUS.md) |
| **1.04** | Gabinet / pokój gościnny | Rev. 4, zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.04_Gabinet/STATUS.md) |
| **1.05** | Łazienka rodziców | W5, zatwierdzona | [`STATUS.md`](02_Kondygnacje/01_Parter/1.05_Lazienka_rodzicow/STATUS.md) |
| **1.06** | Garderoba rodziców | Koncepcja do akceptacji, D1 przyjęta | [`STATUS.md`](02_Kondygnacje/01_Parter/1.06_Garderoba_rodzicow/STATUS.md) |
| **1.07** | Sypialnia rodziców | Rev. 4 do akceptacji, D1 i D2 przyjęte | [`STATUS.md`](02_Kondygnacje/01_Parter/1.07_Sypialnia_master/STATUS.md) |
| **1.08** | WC gościnne | W1 do akceptacji | [`STATUS.md`](02_Kondygnacje/01_Parter/1.08_WC_goscinne/STATUS.md) |
| **1.09** | Salon | S1, zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.09_Salon/STATUS.md) |
| **1.10** | Jadalnia i schody | P4 F, zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.10_Jadalnia_schody/STATUS.md) |
| **1.11** | Kuchnia | P4 F, zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.11_Kuchnia/STATUS.md) |
| **1.12** | Garderoba wejściowa (śluza) | Zatwierdzona funkcja i wnętrze | [`STATUS.md`](02_Kondygnacje/01_Parter/1.12_Garderoba_wejsciowa/STATUS.md) |
| **1.13** | Spiżarnia | V4 do akceptacji | [`STATUS.md`](02_Kondygnacje/01_Parter/1.13_Spizarnia/STATUS.md) |
| **1.14** | Pomieszczenie techniczne | T1 do uzgodnienia | [`STATUS.md`](02_Kondygnacje/01_Parter/1.14_Pomieszczenie_techniczne/STATUS.md) |
| **1.15** | Garaż dwustanowiskowy | G3 do uzgodnienia | [`STATUS.md`](02_Kondygnacje/01_Parter/1.15_Garaz/STATUS.md) |

### Poddasze (`02_Kondygnacje/02_Poddasze/`)

| Kod | Pomieszczenie | Status bieżący | Plik statusu |
|---|---|---|---|
| **2.01** | Hol i schody | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.01_Komunikacja/STATUS.md) |
| **2.02** | Pokój córki • rysunek | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.02_Pokoj_dziecka_1/STATUS.md) |
| **2.03** | Łazienka z sauną | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.03_Lazienka_sauna/STATUS.md) |
| **2.04** | Pokój syna • konstrukcje | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.04_Pokoj_dziecka_2/STATUS.md) |
| **2.05** | Pokój syna • zabawa | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.05_Pokoj_dziecka_3/STATUS.md) |
| **2.06** | Siłownia i gry | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.06_Silownia/STATUS.md) |
| **2.07** | Strych techniczny | PD10 i PD11 do akceptacji | [`STATUS.md`](02_Kondygnacje/02_Poddasze/2.07_Strych_techniczny/STATUS.md) |

### Teren i ogród (`02_Kondygnacje/03_Zewnetrze/`)

| Kod | Strefa | Status bieżący | Plik statusu |
|---|---|---|---|
| **ZEW** | Teren i ogród (E6 rev. J z 2026-12-18) | Rev. J do akceptacji — koordynacja z domem: [`wyciag_instalacji.md`](02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md) | [`STATUS.md`](02_Kondygnacje/03_Zewnetrze/STATUS.md) |

---

## Podłączenie do GitHub (repozytorium prywatne + Git LFS)

Duże pliki (`.blend`, `.ifc`, `.pdf`, `.png`, `.jpg`, `.dwg`, `.step`, `.FCStd`, `.xlsx`) są śledzone przez **Git LFS** ([`.gitattributes`](.gitattributes)).

```powershell
git remote add origin https://github.com/<twoj-login>/bagnowka.git
git push -u origin main --tags
```
