# -*- coding: utf-8 -*-
"""DXF arkuszy Rys → DWG + PDF przez serwer MCP CADCraft (1:1, fit: false). cadcraft_arkusze.py plik.dxf … ; wynik obok pliku DXF."""
import asyncio
import re
import sys
from pathlib import Path

import ezdxf
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CADCRAFT = r"C:\Program Files\ArtCraft\CADCraft\cadcraft-cli.exe"
PAPIER = {841: "ISO A1 (594.00 x 841.00 MM)", 594: "ISO A2 (420.00 x 594.00 MM)", 420: "ISO A3 (297.00 x 420.00 MM)"}


async def drukuj(pliki):
    async with stdio_client(StdioServerParameters(command=CADCRAFT, args=["mcp"])) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for f in pliki:
                lay = next(q for q in ezdxf.readfile(f).layouts if q.name != "Model")
                dwg, pdf = f.with_suffix(".dwg"), f.with_suffix(".pdf")
                bak = f.with_suffix(".bak")
                byl = bak.exists()
                for n, a in (("execute", {"command": "closeall"}), ("open", {"path": str(f)}), ("save", {"path": str(dwg)}),
                             ("execute", {"command": "plot", "params": {"path": str(pdf), "layout": lay.name, "device": "CADCraft PDF", "paper": PAPIER[round(lay.dxf.paper_width)], "landscape": True,
                                                                           "scale": "1:1", "fit": False, "lineweights": True, "plotArea": "layout"}})):
                    o = await s.call_tool(n, a)
                    if o.isError:
                        raise RuntimeError(f"{f.name}: {n} {o.content}")
                if bak.exists() and not byl:
                    bak.unlink()
                if not (dwg.stat().st_mtime >= f.stat().st_mtime and pdf.stat().st_mtime >= f.stat().st_mtime):
                    raise RuntimeError(f"{f.name}: brak nowego DWG lub PDF")
                m = re.search(rb"/MediaBox\s*\[([^\]]+)\]", pdf.read_bytes())
                print(f.stem, dwg.stat().st_size // 1024, "KB DWG", pdf.stat().st_size // 1024, "KB PDF", m.group(1).decode() if m else "", flush=True)


if __name__ == "__main__":
    asyncio.run(drukuj([Path(q).resolve() for q in sys.argv[1:]]))
