# P3 — rozwiązania projektanta (koncepcja, 2026-12-13)
Zlecenie inwestora: `brief_P3.md`. Dane nadrzędne = **W2**; nakładki: `wariant_W3.yaml` (witryna w ścianie), `wariant_B.yaml` (kaszmir + dąb), `wariant_L.yaml` (lodówka w ściance działowej, do uzgodnienia). Składanie: `Model(wariant="W3+B")`.

**Dlaczego tak**
- Drzwi spiżarni: lico frontów y −9615, ściana y −8975 → tunel 64 cm. Skrzydło w licu, zawias przy lodówce, otwierane do środka → 0 cm w kuchni, 4 cm w spiżarni, światło 73,5 cm; z otworem D4 84 cm (`wariant_D.yaml`, do uzgodnienia) 75,1 cm — dopiero wtedy scenariusz 2 przechodzi. Siedem sposobów policzonych: `narzedzia/analiza_p3.py`.
- Piekarnik x 5880–6480, drzwi chowane. Ze zwykłą klapą i osobą przy niej zostaje 37 cm — nie proponować bez tej informacji.
- Stół +15 cm (x), −8 cm (y). Półwysep zostaje w x 4558–5558: przesunięcia 2 i 5 cm na zach. nic nie dawały, a psuły zmywarkę i lodówkę.
- Robot x 6480–7080: za x 6455 wnęka ma 104 cm głębokości (stacja z robotem ok. 73), przed nią pas między hokerami a stołem.
- Skos: z(x) = 2470 − 0,730769 (x − 6160), ucięty na 2780 → początek skosu x 5736, bez uskoku.
- Linia +0,90: frez 890–910 we wszystkich frontach od x 5520; tam, gdzie to prawdziwa szczelina, zamyka ją listwa `_dno_frezu`.
- W3: zasłona chowa się za płaszczyzną y −12965, x 5368–5820; blat ma tam niewidoczne wycięcie 19 × 22.
- Haier HTW7720DNGB: ≥ 10 cm z każdej strony → wnęka 90 nie do zwężenia.
- Sterowanie: Ku2 → PWM1.CH6, Ku4 → PWM1.CH8 (24 V), k4 równolegle na IO1 i PWM1 — działa bez sieci. Moc LZ2 do sprawdzenia w rev3.

**Po wyborze inwestora**: scalić wybraną nakładkę z danymi nadrzędnymi, uzupełnić `instalacje.yaml` (moduly_io, podlaczenia, obwody pod KL25/KL26, Ku2, Ku4), odświeżyć `automatyka.py`, zestawienia, IFC, `zmiany_el.py`, `buduj.py`, `komplet.py`.
