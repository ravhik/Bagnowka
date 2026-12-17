---
name: automatyka-boneio
description: Automatyka domowa boneIO / ESPHome / Home Assistant — moduły wejść i wyjść, przydział adresów, logika lokalna, ściemniacze, żaluzje, czujniki obecności, sceny, walidacja konfiguracji YAML. Używaj przy każdym module boneIO, pliku ESPHome, scenie lub automatyzacji HA, klawiszu 24 V, czujniku, napędzie rolet oraz gdy trzeba sprawdzić, czy sterowanie zadziała bez sieci.
---

# Automatyka boneIO / ESPHome / Home Assistant

## Dane wejściowe
- `instalacje.yaml`: `moduly_io`, `punkty[].ster`, `oprawy[].ster`, `led[].ster`, `napedy`, `sceny`; `sprzet_automatyki.yaml` — mapa zacisków z konfiguracji producenta.
- Dokumentacja i repozytorium boneIO dla **sprzedawanej** wersji płytki.

## Zasady projektu
- **L0** bezpieczeństwo sprzętowo (blokada okapu, zalanie → SATEL → zawór, zrzuty mocy). ESPHome tylko odczytuje stan.
- **L1** sterowanie podstawowe w module: klawisz i wyjście w tej samej rozdzielnicy, działa bez HA i bez LAN.
- **L2** Home Assistant: sceny, harmonogramy, nastawy.

## Procedura
1. Zmień przydział w danych, nie w YAML ESPHome — pliki w `Automatyka/` są generowane.
2. `python Srodowisko/narzedzia/automatyka.py` — adresy, wykonalność scen, prądy wyjść, potem `esphome config` na oficjalnych paczkach boneIO.
3. Nowa logika: dopisz w generatorze, zachowaj blokady kierunku (kierunek → 0,3 s → załączenie), stan po zaniku zasilania (`restore_mode`) i działanie bez czasu z HA.
4. Pełna kompilacja (wykrywa błędy w lambdach C++, których `config` nie sprawdza): patrz [references/boneio.md](references/boneio.md).
5. Przygotuj protokół uruchomienia: czasy przejazdu napędów, kierunki, próg czujników, test bez LAN i bez HA.

## Kryteria odbioru
- `automatyka.py`: 0 błędów, wszystkie konfiguracje „valid”; zmiana lambdy — także kompilacja.
- Każdy klawisz działa z odłączonym LAN; wyjątki wypisane.
- Wyjście przekaźnikowe ≤ prąd styku i zabezpieczenie obwodu ≤ prąd styku; sterownik jest w sprzedaży w dniu projektu.
- Brak haseł i kluczy w plikach projektu (`!secret`, wzór w `secrets.przyklad.yaml`).

## Dokumentacja
- [references/boneio.md](references/boneio.md) — sprzęt, dostępność, kompilacja w Windows, przydział R-AUT.
