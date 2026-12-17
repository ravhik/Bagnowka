---
name: oswietlenie
description: Projektowanie oświetlenia wnętrz — dobór i rozmieszczenie opraw względem mebli i osi, obliczenia natężenia i równomierności, sceny, barwa i CRI, olśnienie, LED, zgodność ze ściemnianiem i sterowaniem. Używaj przy każdej oprawie, taśmie LED, scenie świetlnej, luksach, „za ciemno/za jasno” oraz przy zmianie ustawienia mebli, bo oprawy idą za meblami.
---

# Projektowanie oświetlenia

## Dane wejściowe
- Układ mebli i czynności (gdzie się czyta, kroi, siedzi), wysokości blatów; sufit: nawiewy, czujki, belki, strop bez sufitu podwieszanego.
- `instalacje.yaml`: `oprawy`, `led`, `sceny`, `moduly_io`; `wymagania.yaml`: cele i odstępy.
- Karty opraw (lm, rozsył, UGR, CRI, ściemnianie) albo oznaczenie „parametry wymagane, model do wyboru”.

## Procedura
1. Przypisz światło do czynności: zadaniowe (blat, stół), ogólne (komunikacja), akcent (kominek, witryna), nocne (cokół, stopnie).
2. Ustaw oprawy na osiach mebli i w jednym rytmie; symetria względem stołu, zlewu, TV. Nie nad głową siedzącego (promień 60 cm).
3. Skoordynuj sufit: ≥ 40 cm od nawiewu, ≥ 50 cm od czujki, poza nadciągiem.
4. Policz: `python .claude/skills/oswietlenie/scripts/obliczenia.py` (Em, U0 w strefach i scenach).
5. Sprawdź, czy **sceny da się wykonać**: jeden kanał = jeden poziom, przekaźnik nie ściemnia, regulacja barwy wymaga dwóch kanałów. Robi to `Srodowisko/narzedzia/automatyka.py --bez-esphome`. W zaakceptowanym E4B trzy sceny były niewykonalne.
6. Sprawdź wieczorny render każdej sceny.

## Kryteria odbioru
- Cele z `wymagania.yaml` spełnione w każdej scenie; podany współczynnik utrzymania i odbicia.
- Każda oprawa ma: lm, K, CRI, rozsył, sterowanie, obwód i **uzasadnienie położenia**.
- 0 błędów wykonalności scen; oprawy ściemniane fazowo mają zgodność z opadającym zboczem (TE).
- Norma PN-EN 12464-1 przywołana jako zalecenie — dotyczy miejsc pracy, nie mieszkań.

## Dokumentacja
- [references/standard.md](references/standard.md) — standard przyjęty przez inwestora, wzory obliczeń, ograniczenia metody.
