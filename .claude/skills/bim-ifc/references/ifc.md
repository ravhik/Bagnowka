# Struktura modelu

`IfcProject → IfcSite → IfcBuilding → IfcBuildingStorey „Parter” → IfcSpace (1.09, 1.10, 1.11, 1.13)`; elementy z `Tag` = identyfikator z danych, typy (`IfcXxxType`) z geometrią mapowaną, systemy `IfcDistributionSystem` = obwody i instalacje, otwory `IfcOpeningElement` z wypełnieniem okien i drzwi.

| Dane | Klasa |
|---|---|
| ściany / strop / posadzka | IfcWall / IfcSlab / IfcCovering |
| okna, przeszklenia / drzwi | IfcWindow / IfcDoor |
| meble, zabudowy | IfcFurniture |
| AGD | IfcElectricAppliance |
| gniazda, RJ45 | IfcOutlet |
| przyciski | IfcSwitchingDevice |
| oprawy, profile LED | IfcLightFixture |
| napędy żaluzji i karniszy | IfcActuator |
| czujniki, czujki | IfcSensor |
| panele, termostaty | IfcController |
| głośniki, TV, amplituner | IfcAudioVisualAppliance |
| AP, koordynator | IfcCommunicationsAppliance |
| karnisze, żaluzje | IfcShadingDevice |
| nawiewniki | IfcAirTerminal |
| zlew, zawory | IfcSanitaryTerminal, IfcValve |

**Właściwości:** `BAG_Dane` (Id, pomieszczenie, rewizja, źródło, obwód, kabel, rozdzielnica, sterowanie), `BAG_Biblioteka` na typach (producent, model, wymiary, weryfikacja), `BAG_Obwod` na systemach, `Pset_WallCommon`, `Qto_SpaceBaseQuantities`. Brak odniesienia geodezyjnego (IfcProjectedCRS) — układ lokalny osi 1/A.

**Wersje:** Blender 5.2 LTS + Bonsai 0.9.0 (Bonsai nie wspierał jeszcze 5.3 w dniu instalacji), IfcOpenShell 0.9.0 w `Srodowisko/.venv`. Reguły EXPRESS wymagają pakietu `pytest`.

**Blender MCP (oficjalny, 1.0.3):** działa tylko z uruchomionym Blenderem: `blender --online-mode --background --command blender_mcp --port 9876`. Test ścieżki: `python Srodowisko/testy/test_blender_mcp.py`. Do powtarzalnych zadań używaj skryptów w tle; MCP — do oglądania i prób.

**Pułapka testu:** `object.bound_box` obróconego obiektu jest większy niż jego gabaryt — licz z wierzchołków.
