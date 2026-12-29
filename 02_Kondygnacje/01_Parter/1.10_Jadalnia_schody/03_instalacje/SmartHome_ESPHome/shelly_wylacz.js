// shelly_wylacz.js — wgrać do DIM1, DIM2, DIM3 (Shelly Pro Dimmer 2PM), włączyć „uruchom przy starcie”. Działa w urządzeniu, bez sieci i bez HA.
// Wejścia w trybie „dim”: 1 impuls = przełącz, przytrzymanie = ściemnianie. Dwa impulsy = zawsze wyłącz (P-331).
// Numer wejścia → numer lampy sprawdzić na urządzeniu. Funkcję dwukliku wbudowaną w Shelly, jeśli jest czynna, trzeba nadpisać tym skryptem.
let LAMPA = {"input:0": 0, "input:1": 0, "input:2": 1, "input:3": 1};
Shelly.addEventHandler(function (e) {
  if (e.component in LAMPA && e.info && e.info.event === "double_push") {
    let id = LAMPA[e.component];
    Timer.set(150, false, function () { Shelly.call("Light.Set", {id: id, on: false}); });
  }
});
