# Sprzęt i środowisko (stan 2026-12-13)

| Typ w projekcie | Urządzenie | Uwagi |
|---|---|---|
| M-IO | boneIO ESP 32x10A | 35 wejść (32 w konfiguracji producenta), 32 wyj. 10 A, 12 DIN; 1999 zł brutto w sklepie producenta |
| M-PWM | boneIO ESP Dimmer LED gen2 | 8 kanałów PWM (po 10 A na stronę), 8 wejść, Ethernet W5500, 7 DIN |
| M-DIM | Shelly Pro Dimmer 2PM | 2 kanały TE; sterowany „lustrem” klawisza na SW |

**P-19:** moduł z rev2 (boneIO ESP 24x16A) został wycofany ze sprzedaży — repozytorium producenta, commit 88825c1b z 2026-10-29, brak w sklepie. Dotyczy 10 modułów w czterech rozdzielnicach. Wyjścia > 10 A (gniazda ogrodowe, maty grzejne) wymagają stycznika albo innego modułu.

**Konfiguracje producenta:** github.com/boneIO-eu/esphome; używamy `packages-v2.1.0` i mapy wejść z pliku płytki. Przed wgraniem porównaj wersję płytki na urządzeniu.

**Kompilacja w Windows — warunki, które zadziałały:**
- `uvx` z Pythonem systemowym (Python z `uv` pada przez monitorowanie TLS w AVG),
- `--with pip-system-certs`, `UV_NATIVE_TLS=1`, git z `http.sslBackend=schannel`,
- krótka ścieżka narzędzi `ESPHOME_ESP_IDF_PREFIX` (np. `C:\ei\i`) i krótki katalog projektu,
- uruchomienie z PowerShell lub z usuniętymi zmiennymi `MSYS*` (ESP-IDF odrzuca Git Bash).

**Logika R-AUT:** jeden moduł IO1, PWM1 i PWM2 (P-285); klawisze, gesty i blokady strefy dziennej: `01_Baza_Domu/instalacje/sterowanie_dzienna.yaml`, generator `narzedzia/automatyka.py` (P-331). LZ-S/LZ-J załączone po starcie, żeby klawisze PWM działały bez sieci. J2 od MW5: noc 22–6 10 %, inaczej 30 %. Żaluzje N5, N7: wiatr → podnieś i blokuj 15 min; zjazd tylko przy zamkniętych drzwiach (KT08, KT09). Wyłączenie lampy na Shelly: dwa impulsy na wejście i skrypt `shelly_wylacz.js`.

**Poziomy scen:** `gamma_correct: 1.0` — wartość sceny = ułamek strumienia z obliczeń.
