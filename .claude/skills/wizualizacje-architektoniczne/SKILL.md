---
name: wizualizacje-architektoniczne
description: Fotorealistyczne wizualizacje architektoniczne w Blenderze (Cycles GPU) — kadry wnętrz na poziomie profesjonalnego biura architektury wnętrz, prawdziwe materiały PBR 2K, szczegółowe modelowanie detali, światło dzienne z roślinnością 3D za oknem i sceny wieczorne zgodne z projektem. Używaj przy każdym renderze, wizualizacji, „pokaż jak to będzie wyglądać”, porównaniu wariantów oraz audycie jakości.
---

# Wizualizacje architektoniczne (Standard Fotorealistyczny)

Wizualizacja ma wyglądać jak **prawdziwa fotografia architektoniczna zrealizowanego wnętrza**, a jednocześnie w 100% wiernie odzwierciedlać projekt (geometria, oprawy, punkty instalacyjne, wymiary z SSOT). Nie dostawiaj mebli i świateł niezgodnych z projektem; światło pomocnicze wolno stosować wyłącznie w strefach serwisowych z wyraźnym oznaczeniem.

## 1. Bezwzględne zasady jakości i detalu (ZERO uproszczonych brył!)
1. **Zakaz „pudełek” jako wyposażenia, ubrań i rekwizytów:**
   - **Meble i zabudowy:** obowiązkowe realne podziały frontów ze szczelinami `2–3 mm`, cofnięte cokoły, widoczne krawędzie płyt, fazy (`bevel 1–2 mm`), realistyczne uchwyty/frezowania, widoczne półki i prowadnice w widokach otwartych.
   - **Tkaniny, ubrania, kosze, deska do prasowania:** ZAKAZ kanciastych prostopadłościanów! Ręczniki, ubrania na wieszakach, pranie w koszach i pokrowce wyłącznie jako miękko modelowane siatki z fałdami (`bmesh` + `Solidify` + `Subsurf`), kosze z widoczną fakturą splotu/ażuru i uchwytami, deska do prasowania z realnym wyprofilowanym blatem (zwężany nosek), podstawką pod żelazko i rozkładanym stelażem krzyżowym ze stalowych rur z gumowymi stopkami.
   - **AGD (pralki, suszarki, piekarniki, lodówki):** głęboko osadzony bęben z uszczelką gumową, przezroczystą/przyciemnianą szybą (bez efektu wypukłego lustra!), widocznym perforowanym bębnem wewnątrz, szufladą na detergenty, pokrętłem z podziałką i realistycznym panelem (tekstura z ikonami lub czytelny OLED).
   - **Rozdzielnice i szafki techniczne (`RPral`, `CO02`, `RG`, `RACK`):** rzeczywiste obudowy z ramką montażową, maskownicami, kanałami grzebieniowymi, wiązkami przewodów/peszli, aparatami z dźwigienkami i etykietami, rotametrami, siłownikami, zaworami kulowymi, odpowietrznikami i giętymi rurami PEX wychodzącymi z posadzki.
   - **Stolarka okienna i drzwiowa:** wielostopniowy profil ramy i skrzydła, ciemne uszczelki EPDM na styku ze szkłem, rzeczywista klamka z rozetą, listwy przypodłogowe z zaokrągloną fazą i cieniem przy posadzce.

## 2. Materiały PBR wysokiej jakości i cienie kontaktowe
1. **Prawdziwe mapy PBR 2K (Diffuse + Normal + Roughness) zamiast płaskich kolorów:**
   - Dla drewna (dąb `F2`, `Woodec` okien): używać tekstur z `Srodowisko/biblioteka/zewnetrzne/polyhaven/oak_veneer_01/` (albo innych lokalnych map CC0) z **poprawnym kierunkiem usłojenia wzdłuż każdego elementu** (osobne mapowanie dla elementów pionowych i poziomych — ZAKAZ poprzecznych pasów „zebry”!).
   - Dla tynku, płytek, frontów matowych, stali szczotkowanej i tkanin: obowiązkowe połączenie **delikatnej wariacji koloru + mapy chropowatości (`Roughness`) + mikro-bumpu** oraz węzła **`ShaderNodeAmbientOcclusion` (AO)** wpiętego lekko w `Base Color` (mnożenie ~0,15–0,25), żeby narożniki, cokoły i szczeliny między frontami miały naturalny cień kontaktowy!
   - Dla metalu szczotkowanego: drobna anizotropia / kierunkowe rysy szczotkowania (`Roughness 0.20–0.28`, `Metallic 0.95`), nigdy płaski chrom ani plastikowa szarość.
   - Dla gresu/płytek: wyraźna geometria lub mapa Normal+Roughness odróżniająca matową, lekko zagłębioną fugę od satynowej powierzchni płytki.

## 3. Światło fotograficzne, kolor i widok za oknem
1. **Brak przepaleń i płaskiego „mlecznego” światła:**
   - Silnik `CYCLES` (`GPU CUDA` na GTX 1660 Ti — nigdy OptiX!), `AgX` (`AgX - Medium High Contrast`), `OPENIMAGEDENOISE`.
   - Kontrolować ekspozycję tak, by jasne ściany i białe/kaszmirowe fronty zachowały fakturę, półcienie i wyraźny kontrast brył (ZERO wypalonej białej plamy na posadzce i ścianach!).
   - W dzień: naturalne światło kierunkowe przez okno (słońce + `Portal` na oknie + zróżnicowane HDRI) — NIE zalewać wnętrza sztucznym płaskim panelem zasłaniającym cienie!
   - **Realny widok za oknem:** zamiast rozmytego losowego kadru HDRI (np. ścieżki/mostku), ustawić za oknem prawdziwe modele zieleni 3D z `Srodowisko/biblioteka/zewnetrzne/polyhaven/` (`tree_small_02`, `shrub_04`) na trawniku w naturalnym świetle słonecznym!
   - W scenach wieczornych: realistyczne rozsyły opraw z projektu (kąt, barwa K, miękkie cienie) + kierunkowe profile LED podszafkowe/wnękowe bez prześwietlania sąsiednich powierzchni.

## 4. Kadrowanie i procedura realizacji
1. **Kadrowanie:** kamera na wysokości `1,25–1,55 m`, obiektyw `20–28 mm` (tylko w ciasnych pomieszczeniach technicznych `18–19 mm`), absolutnie pionowe linie (`shift_y` zamiast pochylenia), pełna czytelność kluczowych stref i żadnych elementów wchodzących bokiem w obiektyw.
2. **Obowiązkowe ujęcia:** widok ogólny od wejścia (dzienny), widoki otwartych zabudów i wnętrz szaf, widoki otwartych szaf technicznych (`CO`, rozdzielnice), ujęcia detali kluczowych stref (wieczorne).
3. **Próbka przed pełnym renderem:** najpierw szybki podgląd (np. `48–64 spp`, `1200 px`) i **krytyczny audyt wizualny** pod kątem realizmu; dopiero po usunięciu wszelkich sztucznych brył, błędów UV, przepaleń i kolizji — render końcowy (`1920 px`, `128–220 spp`).
4. **Bramka odbioru (obowiązkowy ogląd w pełnej rozdzielczości przez `read_file`):**
   - Sprawdź każdy kadr krytycznym okiem fotografa wnętrz:
     - Czy jakikolwiek element wygląda jak prosta bryła / klocek? → **PRZEBUDOWAĆ!**
     - Czy materiały mają fakturę, odbicia i cienie kontaktowe? → jeśli są płaskie/przepalone, **POPRAWIĆ!**
     - Czy tło za oknem jest naturalne i spójne z domem jednorodzinnym? → **POPRAWIĆ!**
     - Czy wszystkie decyzje inwestora i dane z SSOT są w 100% widoczne na kadrze?

## Dokumentacja
- [references/render.md](references/render.md) — ustawienia ekspozycji, mapy PBR, lista kontrolna i ograniczenia sprzętu.
