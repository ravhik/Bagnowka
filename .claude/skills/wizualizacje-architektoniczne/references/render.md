# Ustawienia i lista kontrolna

| Pora | Ekspozycja (EV) | Balans bieli | Światło |
|---|---|---|---|
| dzień | −0,95 + korekta widoku | 5450 K, tint 17 | słońce 5200 K + HDRI |
| wieczór | +2,15 | 3700 K, tint ujemny | tylko oprawy projektu, poziomy ze sceny |
| spiżarnia (sztuczne) | +1,0 | 4500 K | Sp1, Sp2 |
| makieta z góry | −0,35 | 5450 K | miękkie słońce |

Widoki V01–V10 i GORA są zdefiniowane w `render.py` (`WIDOKI`).

**Oceń wzrokowo:** czy piony są pionowe · czy fugi, uchwyty i szczeliny są widoczne · czy drewno ma skalę usłojenia (nie powtarza się, biegnie wzdłuż elementu) · czy cień i światło mają źródło · czy przedmioty stoją, a nie wiszą · czy tło za oknem nie wygląda jak makieta · czy czerń nie jest dziurą, a biel plamą.

**Znane poprawki z pilotażu:** zielona dominanta od ogrodu → tint 17; pomarańczowy wieczór → balans 3700 K; żywopłot z bryły wyglądał sztucznie → osobne liście; membrana głośnika zasłonięta krążkiem → pierścień z otworem.

**Sprzęt:** GTX 1660 Ti 6 GB. CUDA działa; OptiX odmawia kompilacji ze sterownikiem 561.17 (aktualizacja sterownika to decyzja użytkownika). Widok 1920 px / 220 próbek: ok. 2–5 min.
