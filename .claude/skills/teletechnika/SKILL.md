---
name: teletechnika
description: Instalacje teletechniczne w domu — LAN i Wi-Fi, PoE, szafa RACK, VLAN, kamery, SSWiN SATEL, czujki dymu/CO/zalania, kontrola dostępu, audio strefowe, RTV. Używaj przy gnieździe RJ45, punkcie dostępowym, przełączniku, alarmie, kamerze, domofonie, głośniku w suficie, czujce oraz przy planowaniu tras słaboprądowych.
---

# Instalacje teletechniczne

## Dane wejściowe
- `instalacje.yaml` (`br`: lan, sswin, hvac, sterowanie), rev2 (spis kabli, przydział stref SATEL, VLAN), położenie RACK (1.14).
- Karty urządzeń: klasa PoE, kąt i zasięg czujki, średnica otworu głośnika.

## Procedura
1. Stacjonarne urządzenia po kablu (TV, biurko, panele, kamery); Wi-Fi dla mobilnych. AP na suficie, poza metalem i nad strefą przebywania.
2. Każda linia w gwiazdę do RACK, U/UTP lub U/FTP kat. 6, ≤ 90 m; przy RTV dwa osobne kable.
3. Czujki: PIR nie na okno, kominek ani nawiew; dym ≥ 1 m od nawiewu i z dala od kuchni; w kuchni czujka ciepła ≥ 1,5 m od płyty; CO w pomieszczeniu z paleniskiem wg instrukcji producenta; zalanie w najniższym punkcie przy przyłączu.
4. Oddziel SELV/teletechnikę od 230 V: osobne puszki i rury; skrzyżowania pod kątem prostym (PN-EN 50174-2).
5. `python .claude/skills/teletechnika/scripts/okablowanie.py`, `kontroluj.py` (odstępy czujek), przebudowa P-T-01.

## Kryteria odbioru
- Każdy punkt ma ID, kabel, długość, port lub strefę; spis = plan (`spojnosc.py`).
- Budżet PoE z zapasem ≥ 25 %; wolne porty i rezerwa w rurach.
- Zadziałanie bezpieczeństwa (alarm, zalanie, dym) nie zależy od HA ani Wi-Fi.
- Położenie czujek oznaczone „do sprawdzenia z kartą producenta”, dopóki model nie jest wybrany.

## Dokumentacja
- [references/teletechnika.md](references/teletechnika.md) — VLAN-y, strefy, odległości, spis strefy dziennej.
