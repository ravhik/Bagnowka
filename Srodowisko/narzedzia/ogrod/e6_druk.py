# -*- coding: utf-8 -*-
"""DXF arkuszy E6 → DWG + PDF przez serwer MCP CADCraft: okno = obrys arkusza w modelu, fit: false. Arkusze z wlib.DRUK_A0 drukowane na A0 (2 × skala rysunku), pozostałe na A2.
Uruchomienie: e6_druk.py [E6-01 …]; bez argumentów wszystkie."""
import asyncio
import re
import sys
from pathlib import Path

import ezdxf
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import src
import wlib as L

CADCRAFT = r"C:\Program Files\ArtCraft\CADCraft\cadcraft-cli.exe"
PAPIER = {"A0": "ISO A0 (841.00 x 1189.00 MM)", "A2": "ISO A2 (420.00 x 594.00 MM)"}


def nazwy():
    t = (Path(__file__).parent / "e6_doc.py").read_text("utf8")
    return dict(re.findall(r'\("(E6-\d\d)", "(E6-\d\d_[^"]+)"', t))


def okno(f):
    ms = ezdxf.readfile(f).modelspace()
    b = [[q[:2] for q in e.get_points()] for e in ms.query("LWPOLYLINE") if e.dxf.layer in ("S-RAMKA-CIENKA", "X-TABELA") and len(e) == 4]
    p = max(b, key=lambda q: max(x for x, _ in q) - min(x for x, _ in q) + max(y for _, y in q) - min(y for _, y in q))
    xs, ys = [float(q[0]) for q in p], [float(q[1]) for q in p]
    return [[min(xs), min(ys)], [max(xs), max(ys)]]


async def drukuj(nr):
    N, out = nazwy(), src.OUTP
    async with stdio_client(StdioServerParameters(command=CADCRAFT, args=["mcp"])) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for n in nr:
                f = src.OUT / f"{n}.dxf"
                dwg, pdf = out / "DWG" / f"{N[n]}.dwg", out / "PDF" / f"{N[n]}.pdf"
                o = okno(f)
                a, b = o[1][0] - o[0][0], o[1][1] - o[0][1]
                S = max(a, b) / 594                                    # skala geometrii A2
                fmt = "A0" if n in L.DRUK_A0 else "A2"
                sk = S / 2 if fmt == "A0" else S
                for k, p in (("execute", {"command": "closeall"}), ("open", {"path": str(f)}), ("save", {"path": str(dwg)}),
                             ("execute", {"command": "plot", "params": {"path": str(pdf), "layout": "Model", "device": "CADCraft PDF", "paper": PAPIER[fmt], "landscape": a > b,
                                                                       "scale": f"1:{sk:g}", "fit": False, "center": True, "lineweights": True, "plotArea": "window", "window": o}})):
                    q = await s.call_tool(k, p)
                    if q.isError:
                        raise RuntimeError(f"{n}: {k} {q.content}")
                bak = dwg.with_suffix(".bak")
                if bak.exists():
                    bak.unlink()
                print(n, fmt, f"1:{sk:g}", dwg.stat().st_size // 1024, "KB DWG", pdf.stat().st_size // 1024, "KB PDF", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    asyncio.run(drukuj(sys.argv[1:] or sorted(nazwy())))
