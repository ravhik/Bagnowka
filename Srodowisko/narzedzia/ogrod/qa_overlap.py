# -*- coding: utf-8 -*-
"""Kontrola kolizji: tekst/tekst i tekst/symbol (INSERT) w arkuszach DXF.

Prostokąty tekstów z metryk Arial (bglib.text_width) z uwzględnieniem wyrównania, obrotu (0/90/180/270)
i współczynnika szerokości. Litery wewnątrz symboli (środek tekstu w obrysie symbolu) są pomijane.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import ezdxf
from ezdxf import bbox

import wlib as L

SHRINK = 0.12  # część wysokości odejmowana z każdej strony (styk ≠ kolizja)
# rev. I: DXF mają warstwy wg standard.yaml (wlib.WARSTWY_STD) — kontrola działa na nazwach roboczych (odwrotne przypisanie)
_INV = {}
for _old, _new in L.WARSTWY_STD.items():
    _INV.setdefault(_new, _old)


def _lay(e):
    return _INV.get(e.dxf.layer, e.dxf.layer)


def text_box(t):
    s = t.dxf.text
    h = t.dxf.height
    style = "OPIS-B" if t.dxf.style.upper().endswith("-B") else "OPIS"
    w = L.text_width(s, h, style) * (t.dxf.width if t.dxf.hasattr("width") else 1.0)
    ha, va = t.dxf.halign, t.dxf.valign
    if ha == 0 and va == 0:
        px, py = t.dxf.insert.x, t.dxf.insert.y
    else:
        ap = t.dxf.align_point if t.dxf.hasattr("align_point") else t.dxf.insert
        px, py = ap.x, ap.y
    # lokalny prostokąt względem punktu odniesienia (oś x wzdłuż tekstu)
    if ha in (1, 4):
        x0 = -w / 2
    elif ha == 2:
        x0 = -w
    else:
        x0 = 0.0
    if va == 2 or ha == 4:
        y0, y1 = -h / 2, h / 2
    elif va == 3:
        y0, y1 = -h, 0.0
    elif va == 1:
        y0, y1 = 0.0, h * 1.2
    else:
        y0, y1 = -0.2 * h, h
    x1 = x0 + w
    a = math.radians(t.dxf.rotation or 0.0)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(px + x * ca - y * sa, py + x * sa + y * ca) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    d = SHRINK * h
    return (min(xs) + d, min(ys) + d, max(xs) - d, max(ys) - d)


_BLK = {}


def block_local_extent(doc, name):
    if name in _BLK:
        return _BLK[name]
    blk = doc.blocks.get(name)
    ents = [e for e in blk if e.dxftype() not in ("ATTDEF", "TEXT", "MTEXT")]
    ext = bbox.extents(ents) if ents else None
    _BLK[name] = ext
    return ext


def insert_box(doc, ins):
    ext = block_local_extent(doc, ins.dxf.name)
    if ext is None or not ext.has_data:
        return None
    sx, sy = ins.dxf.xscale, ins.dxf.yscale
    a = math.radians(ins.dxf.rotation or 0.0)
    ca, sa = math.cos(a), math.sin(a)
    ip = ins.dxf.insert
    pts = []
    for x, y in ((ext.extmin.x, ext.extmin.y), (ext.extmax.x, ext.extmin.y), (ext.extmax.x, ext.extmax.y), (ext.extmin.x, ext.extmax.y)):
        x, y = x * sx, y * sy
        pts.append((ip.x + x * ca - y * sa, ip.y + x * sa + y * ca))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def inter(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def check(path, skip_layers=("A_", "W_", "K_", "REF")):
    _BLK.clear()
    doc = ezdxf.readfile(str(path))
    msp = doc.modelspace()
    texts = []
    for t in msp.query("TEXT"):
        if _lay(t).startswith(skip_layers) or not t.dxf.text.strip():
            continue
        texts.append((text_box(t), t))
    syms = []
    for i in msp.query("INSERT"):
        if _lay(i).startswith(skip_layers) or i.dxf.name.startswith(("BASE_", "W1", "_")):
            continue
        b = insert_box(doc, i)
        if b:
            syms.append((b, i))
    # siatka przestrzenna
    cell = 600.0 if any(t[0][2] - t[0][0] > 50 for t in texts) else 20.0
    grid = defaultdict(list)
    for k, (b, t) in enumerate(texts):
        for gx in range(int(b[0] // cell), int(b[2] // cell) + 1):
            for gy in range(int(b[1] // cell), int(b[3] // cell) + 1):
                grid[(gx, gy)].append(k)
    tt = set()
    for cellk, ids in grid.items():
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                if (a, b) in tt:
                    continue
                if inter(texts[a][0], texts[b][0]):
                    tt.add((a, b))
    ts = []
    for sb, ins in syms:
        for gx in range(int(sb[0] // cell), int(sb[2] // cell) + 1):
            for gy in range(int(sb[1] // cell), int(sb[3] // cell) + 1):
                for k in grid.get((gx, gy), []):
                    tb = texts[k][0]
                    if inter(tb, sb):
                        cx, cy = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
                        if sb[0] <= cx <= sb[2] and sb[1] <= cy <= sb[3]:
                            continue  # litera wewnątrz symbolu
                        ts.append((k, ins.dxf.name, ins.dxf.handle))
    ts = list({(k, n, h) for k, n, h in ts})
    # tekst / linia (odnośniki, strzałki, mostki) na warstwach E-* (bez ramek i tabel)
    tl = []
    segs = []
    for e in msp.query("LINE LWPOLYLINE"):
        lay = _lay(e)
        if not lay.startswith(("E-", "S-", "W-")) or lay.startswith(("S-RAMKA", "S-TABELA", "S-RAMKI")):
            continue
        if e.dxftype() == "LINE":
            segs.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y), e))
        else:
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed and pts:
                pts.append(pts[0])
            segs += [(a, b, e) for a, b in zip(pts[:-1], pts[1:])]
    seen = set()
    for a, b, e in segs:
        x1, y1, x2, y2 = min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])
        for gx in range(int(x1 // cell), int(x2 // cell) + 1):
            for gy in range(int(y1 // cell), int(y2 // cell) + 1):
                for k in grid.get((gx, gy), []):
                    if (k, e.dxf.handle) in seen:
                        continue
                    tb = texts[k][0]
                    if L.Placer.seg_hits_box((a[0], a[1], b[0], b[1], 0.0), tb, 0.0):
                        seen.add((k, e.dxf.handle))
                        tl.append((k, e.dxf.layer, e.dxf.handle))
    return texts, sorted(tt), ts, tl


def frame_check(path, skip_layers=("A_", "W_", "K_", "REF", "S-RAMKA")):
    """Teksty poza ramką arkusza lub na tabelce rysunkowej (ramka = zewnętrzny prostokąt E-RAMKA, tabelka = prostokąt
    E-RAMKA w prawym dolnym narożniku ramki). Zwraca listę (tekst, powód)."""
    doc = ezdxf.readfile(str(path))
    msp = doc.modelspace()
    rects = []
    for e in msp.query("LWPOLYLINE"):
        if _lay(e) != "S-RAMKA" or not e.closed:
            continue
        pts = [(p[0], p[1]) for p in e.get_points()]
        if len(pts) != 4:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        rects.append((min(xs), min(ys), max(xs), max(ys)))
    def inside(a, b, eps=1e-6):
        return b[0] - eps <= a[0] and a[2] <= b[2] + eps and b[1] - eps <= a[1] and a[3] <= b[3] + eps
    frames = [r for r in rects if not any(o != r and inside(r, o) for o in rects)]
    tol = max(1e-6, 1e-4 * max((f[2] - f[0] for f in frames), default=1.0))
    tbs = [r for r in rects if r not in frames and any(abs(r[2] - f[2]) < tol and abs(r[1] - f[1]) < tol for f in frames)]
    out = []
    for t in msp.query("TEXT"):
        if _lay(t).startswith(skip_layers) or not t.dxf.text.strip():
            continue
        b = text_box(t)
        if not any(inside(b, f) for f in frames):
            out.append((t, "poza ramką arkusza"))
        elif any(inter(b, tb) for tb in tbs):
            out.append((t, "na tabelce rysunkowej"))
    return out


def report(path, show=12, lines=False):
    texts, tt, ts, tl = check(path)
    tf = frame_check(path)
    print(f"{Path(path).name}: tekstów {len(texts)}, kolizji tekst/tekst {len(tt)}, tekst/symbol {len(ts)}, tekst/linia {len(tl)}, tekst/ramka {len(tf)}")
    for t, why in tf[:show]:
        print(f"   TF  '{t.dxf.text[:50]}' ({t.dxf.insert.x:.0f},{t.dxf.insert.y:.0f})  {why}")
    for a, b in tt[:show]:
        ta, tb = texts[a][1], texts[b][1]
        print(f"   TT  '{ta.dxf.text[:40]}' ({ta.dxf.insert.x:.0f},{ta.dxf.insert.y:.0f})  x  '{tb.dxf.text[:40]}'")
    for k, n, h in ts[:show]:
        t = texts[k][1]
        print(f"   TS  '{t.dxf.text[:40]}' ({t.dxf.insert.x:.0f},{t.dxf.insert.y:.0f})  x  symbol {n}")
    if lines:
        for k, lay, h in tl[:show]:
            t = texts[k][1]
            print(f"   TL  '{t.dxf.text[:40]}' ({t.dxf.insert.x:.0f},{t.dxf.insert.y:.0f})  x  linia {lay} #{h}")
    return len(tt) + len(ts) + len(tf) + (len(tl) if lines else 0)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lines = "--lines" in sys.argv
    files = args or sorted(str(p) for p in (L.OUT).glob("*.dxf") if not p.stem.endswith("_print") and not p.stem.startswith("_"))
    tot = 0
    for f in files:
        tot += report(f, lines=lines)
    print("RAZEM kolizji:", tot)
