---
name: kontrola-jakosci
description: Niezależna kontrola jakości dokumentacji — sprawdzenie kompletu, aktualności plików, zgodności z briefem, obliczeń, rysunków, IFC, renderów i raportu przed przekazaniem inwestorowi. Używaj zawsze przed stwierdzeniem, że coś jest gotowe, przed wydaniem rewizji, po większej zmianie oraz gdy ktoś pyta „czy na pewno wszystko jest dobrze”.
---

# Niezależna kontrola jakości

Kontroler szuka powodów, żeby **nie** wydać dokumentu. Autor widzi to, co zamierzał narysować; kontroler patrzy na to, co jest na papierze. Jeżeli to ta sama sesja — zacznij od plików wynikowych, a nie od kodu, i czytaj je jak wykonawca.

## Dane wejściowe
- Treść zlecenia inwestora (dosłowna), brief, poprzednie uwagi.
- Pliki wynikowe z katalogu strefy; wyniki `Kontrola/*.csv`; rejestr zmian.

## Procedura
1. Rozpisz zlecenie na punkty. Każdy punkt: dowód (plik, wynik skryptu) albo „niewykonane”.
2. `python Srodowisko/narzedzia/buduj.py` — pełna przebudowa i 20 kroków kontroli.
3. `python .claude/skills/kontrola-jakosci/scripts/komplet.py` — czy wszystkie pliki istnieją, są nowsze niż dane, mają właściwy format.
4. Obejrzyj **każdy** arkusz PDF i render: całość, potem zbliżenia. Użyj listy z [references/lista.md](references/lista.md).
5. Sprawdź wyrywkowo 10 liczb niezależną drogą: wymiar z PDF skalą, powierzchnię ręcznie, kabel z Kable.csv rev2, kartę producenta.
6. Sprawdź sam sprawdzian: czy kontrola wykrywa błąd? `testy/test_kontroli.py` wstawia celowe błędy; dopisz przypadek, gdy dodajesz regułę.
7. Spisz ustalenia: waga, dowód, kto poprawia. Po poprawkach powtórz całość, nie tylko poprawiony fragment.

## Kryteria odbioru
- Wszystkie skrypty kod 0 na aktualnych danych; `komplet.py` bez braków.
- Każdy punkt zlecenia ma dowód; niewykonane są nazwane wprost w raporcie, razem z powodem.
- Liczby w raporcie pochodzą z plików wynikowych z tej samej przebudowy.
- Założenia, źródła wtórne i wartości nieobliczone są oznaczone.

## Dokumentacja
- [references/lista.md](references/lista.md) — lista kontrolna arkuszy, danych i raportu wraz z błędami, które już się zdarzyły.
