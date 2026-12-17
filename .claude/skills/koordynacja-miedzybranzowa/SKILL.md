---
name: koordynacja-miedzybranzowa
description: Koordynacja międzybranżowa — kolizje 3D, strefy serwisowe, przebicia, sufit (oprawy, nawiewy, czujki), zgodność rysunków, IFC i zestawień, przekazywanie zmian między architekturą, konstrukcją, sanitarną, elektryką i stolarką. Używaj po każdej zmianie, która dotyczy więcej niż jednej branży, przed wydaniem rewizji oraz przy każdym „czy to się nie gryzie z…”.
---

# Koordynacja międzybranżowa

Kolizja znaleziona na ekranie kosztuje minutę, na budowie — tydzień. Koordynuj w danych, nie na wydrukach.

## Dane wejściowe
- Wszystkie pliki `Srodowisko/dane`, strefy serwisowe z katalogu, dokumenty branż spoza zakresu (rev2, PW IS, PW K) — tylko do odczytu.
- `zrodla.lock.json` — skróty SHA-256 dokumentów wejściowych; zmiana pliku = ponowne sprawdzenie migracji.

## Procedura
1. Wypisz branże dotknięte zmianą (macierz w [references/macierz.md](references/macierz.md)).
2. `python Srodowisko/narzedzia/kontroluj.py -v` — kolizje twarde, strefy, odstępy, gniazda za urządzeniami, oświetlenie.
3. Przejrzyj rzut koordynacyjny P-K-01 i przekroje: pod belkami, pod schodami, za zabudową, nad sufitem.
4. Rozstrzygnij kolizję według pierwszeństwa: konstrukcja → kominy i piony → spadki kanalizacji → kanały wentylacji → meble stałe → trasy elektryczne → osprzęt.
5. Wprowadź zmianę, przebuduj całość (`buduj.py`), uruchom `spojnosc.py`.
6. Wpisz do rejestru: było, jest, dlaczego, status, adresat. Zmiany w dokumentach przyjętych wymagają zgody inwestora — przygotuj propozycję, nie poprawiaj sam.

7. Sprawdź światło drzwi: piony i obudowy z `budynek.yaml` nie mogą wchodzić w pas 60 cm przed otworem (reguła `swiatlo_drzwi`; w PW IS pion S1 stał w otworze D4 i nikt tego nie zauważył przez pięć etapów).

## Kryteria odbioru
- 0 kolizji twardych; każda kolizja strefy serwisowej usunięta albo przyjęta z podaniem sposobu dostępu.
- `spojnosc.py`: dane = IFC = Bonsai = DXF = scena = zestawienia, odchyłka ≤ 2 mm.
- Każda rozbieżność z dokumentem branży ma numer P-xx, adresata i status; nic nie „zniknęło” po cichu.

## Dokumentacja
- [references/macierz.md](references/macierz.md) — kto na kogo wpływa i najczęstsze kolizje w domu.
