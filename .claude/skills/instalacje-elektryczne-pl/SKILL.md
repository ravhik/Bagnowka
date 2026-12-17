---
name: instalacje-elektryczne-pl
description: Instalacje elektryczne w budynkach mieszkalnych w Polsce — gniazda, obwody, rozdzielnice, zabezpieczenia B/C, RCD/RCBO, SPD, przekroje przewodów, spadki napięć, strefy w łazience, PN-HD 60364 i N SEP-E-002. Używaj przy każdym gnieździe, obwodzie, kablu, rozdzielnicy, odbiorniku 230/400 V, zasilaniu awaryjnym, PV, ładowarce i pytaniu „jaki przewód / bezpiecznik”.
---

# Instalacje elektryczne (Polska)

Projekt wykonawczy podpisuje osoba z uprawnieniami. Twoim zadaniem jest przygotować rozwiązanie sprawdzone i udokumentowane tak, żeby mogła je zweryfikować. Nie projektuj omijania zabezpieczeń ani prac pod napięciem.

## Dane wejściowe
- `instalacje.yaml` (punkty, obwody, kable, napędy), `Projekt wykonawczy rev2` (cały dom: spec, zestawienia, schematy — tylko do odczytu).
- DTR urządzeń: moc, prąd, wymagane zabezpieczenie i typ RCD; miejsce montażu i strefa wodna.
- Moc przyłączeniowa 22 kW / 3 × 32 A, szyny N, B1, B2 (rezerwowane z BESS/agregatu).

## Procedura
1. Punkt ustal od czynności i mebla: gniazdo obok urządzenia, nie za nim; nad blatem h 110; ≥ 60 cm od komory zlewu; pod zlewem IP44 z dala od podejść.
2. Przypisz obwód: duże AGD osobno, blaty min. dwa obwody, lodówka z osobnym RCBO, oświetlenie oddzielnie od gniazd. Zaktualizuj opis `load` obwodu.
3. Sprawdź dobór: `python .claude/skills/instalacje-elektryczne-pl/scripts/obwody.py` (Ib ≤ In ≤ Iz, ΔU, pętla, RCD, liczba gniazd).
4. Sprawdź zgodność opisów i adresów: `python Srodowisko/narzedzia/automatyka.py --bez-esphome`; liczbę gniazd i wysokości: `kontroluj.py`.
5. Zaktualizuj P-E-01, P-E-02 i zestawienia przebudową; zmianę względem rev2 wpisz do rejestru z adresatem WE.
6. Wypisz, co ma zmierzyć wykonawca (pętla, RCD, izolacja, ciągłość PE) — PN-HD 60364-6.

## Kryteria odbioru
- `obwody.py` i kontrola adresów: 0 błędów; każde założenie obliczeń podane.
- Każdy punkt ma: ID, pomieszczenie, położenie, wysokość, obwód, przewód, długość; ID z rev2 bez zmian.
- RCD 30 mA na wszystkich obwodach gniazd i oświetlenia; typ RCD zgodny z DTR (EV, falowniki: B lub wykrywanie 6 mA DC).
- Norma przywołana z numerem i rokiem; treść normy niedostępna = napisz, że źródło jest wtórne.

## Dokumentacja
- [references/normy.md](references/normy.md) — normy, ich aktualność, wartości obciążalności i zasady liczby gniazd.
