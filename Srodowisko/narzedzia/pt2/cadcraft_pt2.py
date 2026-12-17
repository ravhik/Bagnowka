# -*- coding: utf-8 -*-
"""Eksporter DXF → DWG + PDF dla 18 arkuszy Parter PT02 przez serwer MCP CADCraft (fit: false, scale 1:1)."""
import asyncio, shutil, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CADCRAFT = r'C:\Program Files\ArtCraft\CADCraft\cadcraft-cli.exe'
O = Path(r'C:\Projects\Bagnowka\Srodowisko\_build\parter')
SRC = O / '18_Modele_i_Pliki_Zrodlowe_PT02'
DXF_WORK = O / '_robocze' / 'dxf'
DXF_OUT = SRC / 'DXF'
DWG_DIR = SRC / 'DWG'
PDF_DIR = SRC / 'PDF'
PAPER_A2 = 'ISO A2 (420.00 x 594.00 MM)'


async def export_all(names=None):
    DXF_OUT.mkdir(parents=True, exist_ok=True)
    DWG_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(DXF_WORK.glob('PT02-*.dxf'))
    if names:
        files = [f for f in files if f.stem in names]
    par = StdioServerParameters(command=CADCRAFT, args=['mcp'])
    async with stdio_client(par) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for f in files:
                stem = f.stem
                shutil.copy2(f, DXF_OUT / f.name)
                dwg = DWG_DIR / f'{stem}.dwg'
                pdf = PDF_DIR / f'{stem}.pdf'
                await s.call_tool('execute', {'command': 'closeall'})
                await s.call_tool('open', {'path': str(f)})
                await s.call_tool('save', {'path': str(dwg)})
                await s.call_tool('execute', {
                    'command': 'plot',
                    'params': {
                        'path': str(pdf),
                        'layout': stem,
                        'device': 'CADCraft PDF',
                        'paper': PAPER_A2,
                        'landscape': True,
                        'scale': '1:1',
                        'fit': False,
                        'lineweights': True,
                        'plotArea': 'layout',
                    },
                })
                bak = DWG_DIR / f'{stem}.bak'
                if bak.exists():
                    bak.unlink()
                print(f"CADCraft PT02 OK: {stem} → DWG ({dwg.stat().st_size//1024} KB), PDF ({pdf.stat().st_size//1024} KB)", flush=True)


if __name__ == '__main__':
    asyncio.run(export_all(sys.argv[1:] or None))
