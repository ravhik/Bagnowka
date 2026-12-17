# -*- coding: utf-8 -*-
"""Test FreeCAD MCP Bridge przez pośrednik stdio (Srodowisko/mcp/freecad_stdio.py). --wykonaj: bryła testowa + zapis FCStd/STEP do katalogu tymczasowego
(FreeCAD pyta użytkownika o zgodę w swoim oknie). Token z .mcp.json nie jest wypisywany."""
import asyncio, json, os, sys, tempfile
from pathlib import Path
P = Path(__file__).resolve().parents[2]
K = json.loads((P / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["freecad"]
TOK = K.get("env", {}).get("FREECAD_MCP_TOKEN") or K.get("headers", {}).get("Authorization", "")
async def main():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    par = StdioServerParameters(command=sys.executable, args=[str(P / "Srodowisko/mcp/freecad_stdio.py")], env={**os.environ, "FREECAD_MCP_TOKEN": TOK})
    async with stdio_client(par) as (r, w):
        async with ClientSession(r, w) as s:
            i = await s.initialize(); t = await s.list_tools()
            print("serwer:", i.serverInfo.name, i.serverInfo.version, "| narzędzia:", [x.name for x in t.tools])
            if "--wykonaj" in sys.argv:
                d = Path(tempfile.mkdtemp(prefix="bag_fc_")).as_posix()
                kod = (f"import Part, os\nd = App.newDocument('BagTest')\no = d.addObject('Part::Box', 'Plyta'); o.Length, o.Width, o.Height = 600, 560, 18\nd.recompute()\n"
                       f"d.saveAs('{d}/t.FCStd'); Part.export([o], '{d}/t.step')\nx = Part.Shape(); x.read('{d}/t.step')\nprint('OBJ', round(x.Volume), len(x.Solids))\nApp.closeDocument(d.Name)")
                a = await s.call_tool("execute_python", {"code": kod}); print(a.content[0].text[:600])
                print("WYNIK:", "OK" if "OBJ 6048000 1" in a.content[0].text else "BRAK ZGODY / BŁĄD")
asyncio.run(asyncio.wait_for(main(), 90))
