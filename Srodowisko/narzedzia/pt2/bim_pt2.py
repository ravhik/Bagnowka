# -*- coding: utf-8 -*-
"""Model BIM IFC4 całego budynku ze szczegółowym parterem PT02 (1.01–1.15) + walidacja EXPRESS=0 i 12/12 reguł IDS."""
import sys, urllib.request as ur
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ifcopenshell as I
import ifcopenshell.validate as va
from ifctester import ids

import elewacja_ifc
import rekuperacja_ifc
from bagnowka import sciezki as S
from bagnowka.ifc_budynek import IfcBudynek
from bagnowka.ifc import guid
from bagnowka.ksztalt import pudlo, walec
from model_pt2 import Y, B, m, O, SRC_DIR, KONT_DIR, rooms, M, V, pts, oprawy_pt2, build_joinery_panels, save_json

B.migracja_instalacji = [k for k in rooms if k not in m.pom]
B.zawory_aktualne = True          # P-325: zawory z bazy, nie z PW IS
IFC_OUT = SRC_DIR / 'IFC/Bagnowka_PT02.ifc'


def build():
    f = IfcBudynek(m, B)
    existing_tags = {e.Tag for e in f.f.by_type('IfcElement') if e.Tag}
    systems = defaultdict(list)
    runs, _ = build_joinery_panels()

    # 1. Wyposażenie, zabudowy, rozdzielnice i armatura PT02
    for k, a in M.items():
        if k in existing_tags:
            continue
        pom, t, x, y, w0, d0, h, fr, opis, etap, prod_id = a
        cc = runs.get(k) or [pudlo(x, x + w0, y, y + d0, 0, h, 'dab', nazwa=k)]
        cl, pr = {
            'wc': ('IfcSanitaryTerminal', 'TOILETPAN'),
            'umyw_podw': ('IfcSanitaryTerminal', 'WASHHANDBASIN'),
            'umyw_wc': ('IfcSanitaryTerminal', 'WASHHANDBASIN'),
            'kabina': ('IfcSanitaryTerminal', 'SHOWER'),
            'zlew_gosp': ('IfcSanitaryTerminal', 'SINK'),
            'zlew_gar': ('IfcSanitaryTerminal', 'SINK'),
            'pralka_susz': ('IfcElectricAppliance', 'WASHINGMACHINE'),
            'okladzina': ('IfcCovering', 'CLADDING'),
            'obudowa_ks': ('IfcCovering', 'CLADDING'),
            'przedscianka_co': ('IfcCovering', 'CLADDING'),
            'szafa_el_zab': ('IfcElectricDistributionBoard', 'DISTRIBUTIONBOARD'),
            'szafa_raut': ('IfcElectricDistributionBoard', 'DISTRIBUTIONBOARD'),
            'szafa_rge': ('IfcElectricDistributionBoard', 'DISTRIBUTIONBOARD'),
            'szafa_rga': ('IfcElectricDistributionBoard', 'DISTRIBUTIONBOARD'),
            'szafka_sat': ('IfcCommunicationsAppliance', 'NETWORKAPPLIANCE'),
            'szafa_rack': ('IfcCommunicationsAppliance', 'NETWORKAPPLIANCE'),
            'falownik': ('IfcElectricGenerator', 'USERDEFINED'),
            'bess': ('IfcElectricFlowStorageDevice', 'BATTERY'),
            'wallbox': ('IfcElectricDistributionBoard', 'USERDEFINED'),
        }.get(t, ('IfcFurniture', 'USERDEFINED'))
        p_info = Y['produkty'].get(prod_id, {})
        e = f.element(
            cl, pr, k, str(opis), f.rep(cc), pom=pom,
            dane=dict(
                Zrodlo=p_info.get('zrodlo', 'PT02'),
                Producent=p_info.get('prod', 'na wymiar'),
                Model=p_info.get('model', t),
                Status=p_info.get('status', 'projekt'),
                Etap=str(etap), Rewizja='PT02',
            ),
        )
        existing_tags.add(k)
        if cl == 'IfcSanitaryTerminal':
            systems['KS'].append(e)
        elif cl in ('IfcElectricDistributionBoard', 'IfcElectricGenerator', 'IfcElectricFlowStorageDevice'):
            systems['EL'].append(e)

    # 2. Karnisze poza P4
    for k, kv in Y['karnisze_extra'].items():
        if k in existing_tags:
            continue
        x0, y0, x1, y1 = kv['rect']
        z0, z1 = kv['z']
        cz = [pudlo(x0, x1, y0, y1, z0, z1, 'tynk', nazwa=k)]
        f.element('IfcCovering', 'CEILING', k, f"Karnisz {k}", f.rep(cz), pom=kv['pom'], dane=dict(Zrodlo='PT02', LED=kv['led'], Rewizja='PT02'))
        existing_tags.add(k)

    # 3. Anemostaty rekuperacji (14 pkt parteru)
    for k, a in V.items():
        if k in existing_tags:
            continue
        x, y, z = a['xy'][0], a['xy'][1], a['z']
        cz = [walec(x, y, z - 30, z, 82, 'biel', nazwa=k)]
        e = f.element(
            'IfcAirTerminal', 'DIFFUSER', k, f"{a['rodzaj']} {a['q']} m3/h",
            f.rep(cz), pom=a['pom'],
            dane=dict(Strumien_m3h=int(a['q']), Rury=int(a['rury']), Kanal=a['typ'], Zrodlo='PW IS + PT02', Rewizja='PT02'),
        )
        existing_tags.add(k)
        systems['WM'].append(e)

    # 4. Punkty sanitarne dodatkowe (WP1/WP2/ZS1/BD1)
    for k in ('WP1', 'WP2', 'ZS1', 'BD1'):
        if k in existing_tags or k not in Y['sanitarne']:
            continue
        v = Y['sanitarne'][k]
        x, y, z = v['xy'][0], v['xy'][1], v['h']
        cz = [walec(x, y, z, z + 15, 70, 'stal', nazwa=k)] if k.startswith('WP') else [pudlo(x - 35, x + 35, y - 35, y + 35, z - 35, z + 35, 'chrom_cz', nazwa=k)]
        cl, pr = ('IfcWasteTerminal', 'FLOORTRAP') if k.startswith('WP') else ('IfcValve', 'FAUCET')
        e = f.element(cl, pr, k, v['opis'], f.rep(cz), pom=v['pom'], dane=dict(Zrodlo=v['zrodlo'], DN=int(v['dn']), Rewizja='PT02'))
        existing_tags.add(k)
        systems['KS'].append(e)

    # 5. Punkty elektryczne, oświetlenie, sterowanie i Smart Home spoza P4
    for k, a in pts.items():
        if k in existing_tags:
            continue
        pom, gr, x, y, z, ster, obw, kab, opis, rozdz, zrodlo, uw = (list(a) + [''] * 12)[:12]
        cl = {'L': 'IfcLightFixture', 'K': 'IfcSensor', 'G': 'IfcOutlet', 'T': 'IfcCommunicationsAppliance', 'H': 'IfcSensor'}.get(gr, 'IfcSensor')
        if k.startswith('KL'):
            cl = 'IfcSwitchingDevice'
        elif k.startswith(('W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8', 'W9', 'W10', 'W11', 'W12', 'W19', 'W20', 'HD', 'KN-1.11')):
            cl = 'IfcJunctionBox'
        elif k.startswith(('PIR', 'DET', 'KT', 'ZA', 'MW', 'CZ', 'PNO', 'TS', 'TH', 'TP', 'BR', 'TK')):
            cl = 'IfcSensor'
        cc = [walec(x, y, max(0, z - 12), max(16, z + 12), 20, 'osprzet', nazwa=k)]
        meta = dict(Zrodlo=zrodlo or 'PT02', Adres=ster or '—', Obwod=obw or '—', Kabel=kab or '—', Rozdzielnica=rozdz or '—', Sterowanie=ster or '—', Rewizja='PT02')
        if k in oprawy_pt2:
            meta['Model_ref'] = oprawy_pt2[k][6]
        e = f.element(cl, 'USERDEFINED', k, opis or k, f.rep(cc), pom=pom, dane=meta)
        existing_tags.add(k)
        systems[gr].append(e)

    # 6. Lamele elewacji, ocieplenie 25 cm i trzy jednostki zewnętrzne (P-319, P-320, P-322)
    systems['KLIMATYZACJA'] += elewacja_ifc.dodaj(f)
    systems['WM'] += rekuperacja_ifc.dodaj(f)

    for g_name, els in systems.items():
        if not els:
            continue
        sys_ent = f.run('system.add_system', f.f, ifc_class='IfcDistributionSystem')
        sys_ent.Name = 'PT02 / ' + g_name
        sys_ent.GlobalId = guid('sys', sys_ent.Name)
        f.run('system.assign_system', f.f, products=els, system=sys_ent)

    IFC_OUT.parent.mkdir(parents=True, exist_ok=True)
    f.zapisz(IFC_OUT)
    print(f"IFC PT02 zapisane: {IFC_OUT.name} ({IFC_OUT.stat().st_size // 1024} KB)", flush=True)


def check():
    f = I.open(str(IFC_OUT))
    tags = [e.Tag for e in f.by_type('IfcElement')]
    cnt = Counter(tags)
    a = va.json_logger()
    va.validate(f, a, express_rules=True)
    err = [str(b['message'])[:360] for b in a.statements]

    op = ur.OpenerDirector()
    for h in (ur.FileHandler(), ur.UnknownHandler()):
        op.add_handler(h)
    ur.install_opener(op)
    spec = ids.open(str(S.SZABL / 'bagnowka.ids'))
    spec.validate(f)
    ids_res = {s.name: bool(s.status) for s in spec.specifications}

    powtorzone = sorted([k for k, n in cnt.items() if k and n > 1])
    rep = dict(
        rewizja='PT02',
        EXPRESS=len(err), bledy=err[:10],
        IDS=ids_res, IDS_ok=sum(ids_res.values()), IDS_total=len(ids_res),
        elementy=len(tags), pomieszczenia=len(f.by_type('IfcSpace')),
        braki=[], powtorzone=powtorzone,
    )
    save_json('IFC_PT02', rep, KONT_DIR)
    print(f"IFC PT02 CHECK: EXPRESS={len(err)} | IDS={rep['IDS_ok']}/{rep['IDS_total']} | elementy={len(tags)} | powtorzone={len(powtorzone)}", flush=True)
    assert len(err) == 0, f"EXPRESS errors: {err[:3]}"
    assert all(ids_res.values()), f"IDS failed: {[k for k, v in ids_res.items() if not v]}"


if __name__ == '__main__':
    build()
    check()
