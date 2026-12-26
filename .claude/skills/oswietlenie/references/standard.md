# Standard oświetlenia Bagnówki (E4B, zaakceptowany)

- Bez sufitów podwieszanych. Lampy i czujniki tylko natynkowe, bez puszek w betonie (inwestor, 26.12.2026, P-229). Wyjątek: sufit GK w 1.05.
- Tuba wystaje ok. 120 mm: sprawdź skrzydła szaf, klapy i drzwi sięgające powyżej +2,65.
- LED tylko w maskownicach karniszy (D1 15 × 15), zabudowie TV, witrynie, cokole, pod półkami i noskami stopni.
- Barwa: strefa dzienna 2700–3000 K (J1, S1a, S2 dim-to-warm do 1800 K), spiżarnia 4000 K; CRI ≥ 90 (blat, stół ≥ 95).
- Profil opal, brak widocznych punktów.

| Strefa | Em [lx] | U0 |
|---|---|---|
| blat roboczy | 500 | 0,6 |
| półwysep | 300 | 0,4 |
| stół | 200 | 0,4 |
| oś komunikacji | 100 | 0,4 |
| stolik kawowy | 200 | 0,4 |
| Kolacja: stół / oś | 150 / 20 | 0,3 |

**Metoda:** E = I(γ)·cosθ/d² z rozsyłem cos^n dobranym do kąta połówkowego, MF 0,8; składowa odbita z równania ρ·Φ/((1 − ρ)·A), ρ = 0,5. Dokładność wystarcza do rozmieszczenia; wykonawczo potrzebne są pliki LDT wybranych opraw i DIALux/Relux.

**Grupy i kanały:** Ku1 przekaźnik; Ku2 DIM2.O2; Ku4 + J4 DIM3.O1; J1 DIM2.O1; S1 DIM1.O1; S2 DIM1.O2; J2, J3, Ku3, Ku5 PWM1; S3, S4 PWM2 (po dwa kanały CCT).
