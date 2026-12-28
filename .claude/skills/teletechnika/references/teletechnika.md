# Ustalenia z PW rev2

**VLAN** (Specyfikacja v1, rozdz. sieci): 10 MGMT (przełączniki, UPS, AP), 20 LAN (komputery, TV, telefony), 30 IoT (ESPHome, Shelly, ZB01, falownik — bez internetu, dostęp tylko z HA), 40 CCTV (kamery, NVR — bez internetu), 50 GUEST, 60 SERW (HA, NAS, MQTT). AP01: trunk 10/20/30/50. Moduły ESPHome — adresy z rezerwacji DHCP.

**PoE:** SW-A PoE+ (AP, panele, kamery, koordynator Zigbee), SW-B bez PoE (gniazda). Panele PN3, PN4, HA1 mają drugi przewód 230 V jako rezerwę — w danych każdy punkt ma **wszystkie** swoje kable (przy migracji pominięto drugi; wykryła to kontrola obwodów).

**SATEL — strefy w pilotażu:** KT08 Z08, KT09 Z09, KT10 Z10, KT11 Z11, PIR03 Z24, PIR04 Z25, DET03 Z30, DET04 Z31, DET06 Z33 (dym), DET14 Z60 (czad), ZA04 Z37, ZA05 Z38.

**Odstępy:** oprawa–czujka ≥ 0,5 m; czujka–nawiew ≥ 1,0 m; czujka–wywiew ≥ 0,5 m; DET04–płyta ≥ 1,5 m; DET06–kominek ≥ 2,5 m; PIR03 na ścianie przy kominku, 300 mm od obudowy, wkład poza polem 81° (P-299); DET14 (czad) 1–3 m od kominka, H 1500 (wartości projektu, potwierdzić kartą).

**Normy:** PN-EN 14604 (dym), PN-EN 50291-1 (CO), PN-EN 50174-2 (okablowanie), PN-EN 50131 (alarm). Brzmienia norm nie ma w repozytorium.

**Audio:** AU01, AU02 Ø 200 w stropie kuchni — wymiary otworów i puszek przed betonowaniem; OFC 2 × 1,5 do wzmacniacza strefowego w 1.14.
