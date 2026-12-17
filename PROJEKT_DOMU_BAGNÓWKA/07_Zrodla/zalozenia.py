from kontrola import *
revs=[
('Wybór podstawy','P3 i warianty PD','P4 F bez wnęki, PD07B + PD09 P-144','Wybór inwestora 16.12.2026','Inwestor','układ przyjęty warunkowo'),
('Pion i przejście D4','S1 w świetle D4 wg IS','S1-OB wg P4. Z-3 obowiązkowe, Z-1 zalecane','699 mm wobec 750 mm z torbami','IS / architekt','błąd F • nie zamykać ściany'),
('Osie czujek i opraw','rev2 oraz E4B','Sześć korekt D01 i osie E4B/E5 w zakładce Korekty osi','Zachować odstęp 500 mm','WE / AW','propozycja do sprawdzenia na budowie'),
('G4 i SM7','Wspólne lub wolne wyjście E4B','G4 IO1.DO08, SM7 PWM2.CH6–7 w RPral, gesty KL3 i KL8','Niezależne sterowanie bez HA','WE / integrator','propozycja • sprawdzić rezerwy'),
('C347 i C088','S4 dwie żyły, Ku2 230 V w rev2','C347 trzy żyły robocze CCT, C088 24 V PWM','Zgodność z P4, oddzielić 24 V od 230 V','WE','warunkowe • DTR i spadek'),
('Punkty światła','Pojedyncze K1, G1, Ł1, Ga3, SM1, S2 i brak J4','Rozbicie wg E4B i P4. Trasy D- wg arkusza Tory','Powiązanie grup z oprawami','WE','projekt • odcinki do pomiaru'),
('Garaż TS17','Trzy pętle IS bez czujnika w rev2','TS17 na LS01.Z4 i D-TS17','Regulacja garażu poza HA','IS / WE','propozycja'),
('Salon TS08','LS01.Z1 wg P4 i rev2','C074 do LS02.Z7 dla CO02.12–13','Zgodność z rozdzielaczem hydraulicznym','IS / WE','potwierdzić listwę, lokalizację CO02 i trasę'),
('Hol i gospodarcze','TS11 tylko pomiar, IS przypisuje dwie pętle','Zostawić pomiar. Propozycja osobnego regulatora LS03.Z6 dla CO03.01 i .14 po sprawdzeniu potrzeb obu pomieszczeń','Bez utraty autonomii po odłączeniu sieci','IS / WE','blokada do decyzji • bez przydziału wykonawczego'),
('PMS i obwody','Bilans rev2, sauna 9 kW','6 kW wg PD07, RA-Q29 wg P4, bilans D01','Nowy rozkład obciążeń między fazami','WE / OSD','powtórzyć selektywność, EPS i obciążenia'),
('Sceny E4B','Poziomy procentowe także na DO','Stałe poziomy na przekaźnikach. DIM i PWM zgodnie z mapą','Wykonalność sprzętowa','Integrator','projekt do prób'),
('Podpora i GK','P-134, P-129 warunkowe','M06, T17, lokalne pola wg PD09, bez sufitu ciągłego','Koordynacja W17 i Si1 z konstrukcją','WK / IS / WE','wstrzymane do decyzji'),
('Wewnętrzne zasilacze','Współrzędne 0,0 w rev2','Osi szaf wg E0, PS24-RG w 1.15. D- dla wiązek lokalnych','Uniknąć tyczenia w początku układu','WE','lokalizacja i wymiary szaf do potwierdzenia'),
('J4 • sterowanie','P4 bez własnego wejścia J4','Propozycja KL10.k1 dwuklik, lokalny impuls na DIM3.SW1. HA1 reguluje poziom','Zapewnić obsługę bez HA','Integrator','zmiana programu L1 wymagana przed próbą')]
revs.extend([
('Parter E2 D','CSV sprzed korekty W01','Aktualne obrysy z e2c.json wygenerowanego przez e2d.py, w śluzie E5','G4 nad biurkiem, kabina 1000, blat 1800, dwie tafle E02','AW / IS','potwierdzić po tynku i sprawdzić LS02 przy szafie R05'),
('Parter E4B i E5','GN81–83 powtarzały ID z P4','E4B GN81 → GN89, GN82 → GN90, GN83 → GN91. GN86 jako puszka K2. K3 i C003 wycofane.','P4 zachowuje numery. Brak szafy w 1.01.','WE / AW','potwierdzić strefy i obciążenia. Mata WC3 bez przydziału, do decyzji.'),
('Rezerwy strefy dziennej','W E4B bez odpowiedników w P4','GN84/85, KG1/2 i WD1 jako rezerwy. HA1 pozostaje głównym panelem','Zachować możliwość realizacji przy zmianie osprzętu','WE / inwestor','warunkowe • D- bez zamawiania, sprawdzić obciążenie RA-Q05'),
('Zabudowy i osie','Punkty rev2 przy meblach oraz nawiewy IS','GN3 obok pralki, GN52 przy regale. Położenia E5 i nawiewy 1.04/07 wg E4B','Dostęp serwisowy i odstępy na suficie','WE / IS / AW','potwierdzić po pomiarze')])
added=[dict(id=f'P-{145+j1}',gdzie=a,bylo=b1,jest=c,dlaczego=d,adresat=h,status=s) for j1,(a,b1,c,d,h,s) in enumerate(revs)]
savereg=lambda:save(src/'projekt.yaml',yaml.safe_dump({'rewizja':'D01','baza':'../../Srodowisko/dane/projekt.yaml','rejestr_zmian':changes+added},sort_keys=False,allow_unicode=True))
scenes=[
['Rano','HA1 / harmonogram za zgodą','K1, K4 i G1 zał., SM1 40%, Ł1 + Ł2 i WC1 zał.','K6 50%, szyny pokoi 60% tylko w wybranych pokojach','Ręczna korekta ma pierwszeństwo. Bez harmonogramu w pokojach śpiących.'],
['Gotowanie','HA1 • scena kuchni','Ku1 i Ku4 zał., Ku2 i Ku6 100%, J4 60%, J1 30%, J3 40%, S3 30%, J2 30%','Bez zmian','KL25 lub KL26 sterują lokalnie. Okap działa wyłącznie przy zezwoleniu K-OK.'],
['Kolacja','HA1 / aplikacja lokalna','J1 60%, J3 40%, S1 35%, S3 40%, S4 30%, Ku2 20%, Ku3 30%, Ku6 40%, J2 30%','Bez zmian','Ku1 i Ku4 wył. J4 wył. Ręczna korekta J1 przy tarasie.'],
['Film','PN3 / HA1','S4 10% przy 6500 K, Ku3 i J2 po 10%. W sypialni osobny wybór SM7 20%.','Opcjonalna scena kąpieli ŁP-main 20% z PN5','Ruch na schodach ma pierwszeństwo. Film nie uruchamia zasłon automatycznie.'],
['Goście','HA1 • wybór strefy','Strefa dzienna pełna, K1 i K4 zał., K2 100%, G1 zał., G3 60%, Ł1 zał., Ł3 40%, WC1 zał., WC2 40%','K6 i wybrane szyny 80%','Strefy prywatne tylko po zaznaczeniu. Bez ingerencji w SATEL.'],
['Noc','HA1 / Dobranoc / ruch','Ku3 30%, J2 10%. MW1 → KN-P1, PIR02 → KN-P2, MW3 → Ł3 10%, MW4 → WC2 10%, PNO01/02 → LN01/02, PIR08 → SM5','PIR06/07 → KN1 i KN2 60 s, PNO03–05 → LN03–05 60 s, MW7 → cokół 10% na 120 s','LN, KN i SM5 są stałopoziomowe. MW5 lokalnie J2 10% w godz. 22–6, w dzień i bez zegara 30%, zwłoka 30 s.'],
['Dobranoc','KL6.k2 lub KL7.k2','Lokalnie wygasić SM1–5 i SM7, zamknąć N3 i N4 z priorytetem wiatru. HA dołącza Noc.','Pozostawić nocne i nie gasić zajętych pokoi','Bez LAN sprawdzić trzy wejścia równoległe. Nie wysyłać impulsu zmiany stanu w ciemno.'],
['Wyjście','KL1.k1 długo / HA1','Po 60 s wyłącz grupy dzienne i maty. Lodówki, CO, RACK, alarm i wentylacja pozostają aktywne.','F33 • bez Sa1, torów nocnych i aktywnego treningu','Scena L2. Bez potwierdzenia HA sprawdzić strefy lokalnie. Uzbrojenie osobno w SATEL.'],
['Nieobecność','Potwierdzone czuwanie SATEL / HA','ECO jako nastawa. Opcjonalna symulacja K1, K4 i SM4.','Symulacja K6 i szyn wyłącznie po zgodzie','Zakończyć po rozbrojeniu. Nie zmieniać funkcji ochronnych. Bez LAN pozostają termostaty i alarm.'],
['Trening','KL23 / panel','Bez zmian','k1 Si1 na trzech szynach, k2 Si2 PWM, k3 W18 → N9. CZ-PD6 tylko informuje.','Nie gasić podczas ćwiczeń. Bez automatycznego startu bieżni. Po powrocie zasilania N9 mleczna.'],
['Kąpiel','KL5 / KL18 / PN5','KL5.k2 krótko Ł2, długo W1 na 30 min. k3 Ł3.','KL18.k2 krótko lustro, długo W13 na 30 min. k3 cokół, k4 słupek','W14 ma termostat i zezwolenie. Sauna wyłącznie przez W16. Bez startu grzania z HA.'],
['Serwis i sprzątanie','HA1 / lokalne klawisze','Pełne światło wybranej strefy, szafy z kontaktronów. CZ1–5 obsługują Pr1, Ga3, Śl1, Sp1 + Sp2 i PG1.','CZ6 → PG2 180 s po zaniku, KL14 ręcznie','Przy pracy w RP1 przewidzieć niezależne oświetlenie.'],
['Wjazd','Sygnał otwarcia W11','Gr1 + Gr3 zał. na 180 s, Gr2 z KL13. KL12 daje impuls bramy.','Bez zmian','Sterownik napędu zachowuje blokady. Nie ponawiać impulsu po restarcie.']]
tests=[
('Zanik HA','Wyłączyć usługę HA podczas testu','KL1–26 dla funkcji lokalnych, termostaty i SATEL pozostają aktywne. Sprawdzić wyjątki J4, G4 i SM7.'),
('Zanik LAN','Odłączyć sieć sterowania testowo','L1 reaguje na pojedyncze i długie naciśnięcie. MW5 bez zegara 30%. Brak samoczynnego ruchu.'),
('Zanik i powrót zasilania','Próba kontrolowana przez WE','Nie ma restartu napędów, mat ani sauny. N9 mleczna. Sprawdzić LZ-S i LZ-J.'),
('Zalanie','Test kolejno ZA01–08 bez HA','Centrala zgłasza strefę, W7 zamyka i potwierdza położenie. Ponowne otwarcie ręczne po skasowaniu przyczyny.'),
('Dym i pożar','Test wg instrukcji czujek i uzgodnionego scenariusza','Alarm i pamięć SATEL. Sprawdzić STOP AHU, potwierdzić rolę DET08.'),
('Okap','Symulacja blokady TK01 i próba wentylatora przez branże','Brak pracy przy blokadzie, potwierdzony nawiew KN-1.11 przy pracy. GN20 niezależnie od K-OK.'),
('Wiatr','Symulacja WS02 i braku informacji pogodowej','N1, N2, N3, N5, N7 w bezpiecznym położeniu wg DTR. Uzgodnić nadzór przerwy styku NO.'),
('Rolety i karnisze','Zmiana kierunku i pomiar czasu przejazdu','Bez jednoczesnego załączenia kierunków, przerwa min. 0,3 s lub dłuższa wg DTR.'),
('PMS','Symulacja obciążenia każdej fazy i utraty LM01','Zweryfikować kolejność zrzutów, ograniczenie W8 i powrót bez przeciążenia. Nie testować z osobą na bieżni.'),
('Wyspa i agregat','Test przełączeń przez uprawnionego wykonawcę','Zbadać ochronę i rozdzielenie źródeł w każdym stanie, odrzut B2 i selektywny powrót.'),
('CO','Wymusić zapotrzebowanie każdego TS','Potwierdzić siłownik każdej pętli przy odłączonym HA. Sprawdzić przypadki TS08, TS11, TS17.'),
('Sieć','Pomiary okablowania i PoE, odłączenie uplinku','Sprawdzić RSTP, oddzielenie kamer, lokalny zapis, zasilanie AP i paneli.'),
('Oświetlenie','Wykonać każdą scenę i korektę lokalną','Brak migotania, sprawdzone wartości minimalne, CCT i zachowanie czujnika przy ręcznym załączeniu.'),
('Odbiór elektryczny','Oględziny oraz pomiary przez osoby uprawnione','Protokoły ciągłości PE i połączeń, izolacji, polaryzacji, kolejności faz, Zs, uziemienia, RCD i ochrony przy źródłach alternatywnych.')]

