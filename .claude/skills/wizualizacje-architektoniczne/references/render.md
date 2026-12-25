# Ustawienia, zasoby PBR i lista kontrolna realizmu

## 1. Ustawienia Cycles GPU (GTX 1660 Ti 6 GB)
- Urządzenie: **CUDA** (OptiX odrzucony na sterowniku 561.17).
- Zarządzanie kolorem: `AgX`, look `AgX - Medium High Contrast`, `OPENIMAGEDENOISE`.
- Próbki: podgląd roboczy `48–64 spp` (`1200 px`), finał `140–220 spp` (`1920 px`, `adaptive_threshold = 0.01`, `sample_clamp_indirect = 5.0`).

| Pora | Ekspozycja (EV) | Balans bieli | Światło i kontrast |
|---|---|---|---|
| dzień (okno) | `-0,65` .. `-0,35` | `5450 K`, tint `0..8` | Słońce kierunkowe (`SUN 5200K`) + `Portal` w oknie + HDRI z zielenią 3D za oknem; ZERO płaskich paneli zalewających cienie |
| wieczór | `-0,10` .. `+0,35` | `3800–4300 K` | Wyłącznie oprawy projektu i profile LED (kierunkowe `SPOT`/`AREA` o realnej szerokości), wyraźny kontrast światła i cienia |
| serwis (otwarte szafy) | `-0,30` .. `0,00` | `4800 K` | Światło dzienne + realne oprawy sufitowe pokoju |

## 2. Lokalne zasoby PBR i 3D CC0 (do wykorzystania w scenach)
- **Drewno PBR 2K:** `Srodowisko/biblioteka/zewnetrzne/polyhaven/oak_veneer_01/` (`oak_veneer_01_diff_2k.jpg`, `oak_veneer_01_nor_gl_2k.jpg`, `oak_veneer_01_rough_2k.jpg`) — używać z `Box`/`UV` mapowaniem zorientowanym wzdłuż słoja każdego elementu.
- **Zieleń 3D za oknem:** `Srodowisko/biblioteka/zewnetrzne/polyhaven/tree_small_02/`, `shrub_04/` (import `gltf` za szybą + płaszczyzna trawnika/ogrodu — eliminuje sztuczne tło z HDRI!).
- **Dekoracje CC0:** `potted_plant_04`, `ceramic_vase_02`, `wooden_cutting_board`.

## 3. Bezwzględna lista kontrolna przed oddaniem renderu
1. **Brak kanciastych brył:** ubrania, ręczniki, kosze, deski, żelazka, AGD, armatura, rozdzielnice i rozdzielacze CO mają realistyczny detal i fazy krawędzi.
2. **Głębia i cienie kontaktowe:** widoczny `Ambient Occlusion` w narożnikach ścian, przy cokole, pod szafkami i w szczelinach `2–3 mm` między frontami.
3. **Brak przepaleń:** białe/beżowe ściany i fronty nie zlewają się w jedną jasną plamę; widać fakturę tynku, fugi płytek i usłojenie drewna.
4. **Szkło i odbicia:** szyba pralki/suszarki pokazuje przyciemnione wnętrze bębna (nie odbija jak lustro!), szyby okienne mają uszczelki EPDM i naturalne odbicie.
5. **Kadrowanie:** pionowe piony, brak uciętych lub zasłaniających obiektyw drzwi/ścian, pełna widoczność pokazywanego rozwiązania.
6. **Zgodność 1:1 z SSOT i wymaganiami inwestora:** każdy mebel, punkt elektryczny, sanitarny i otwór dokładnie w pozycji z rysunków CAD.
