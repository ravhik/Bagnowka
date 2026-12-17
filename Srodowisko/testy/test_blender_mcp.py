# -*- coding: utf-8 -*-
"""Test Blender MCP (oficjalny serwer Blender Lab 1.0.3) pełną ścieżką: klient MCP (stdio) → blender-mcp → gniazdo TCP → Blender w tle.
Pracuje wyłącznie na pliku testowym w katalogu tymczasowym; uruchomiony proces Blendera jest na końcu zamykany."""
import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SROD = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get("BLENDER_PATH", r"C:\Users\dutki\AppData\Local\Programs\Blender 5.2 LTS\blender-5.2.5-windows-x64\blender.exe")
PORT = 9899


def czekaj(port, t=90):
    k = time.time() + t
    while time.time() < k:
        with socket.socket() as s:
            s.settimeout(1)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return True
        time.sleep(1)
    return False


async def klient(tmp):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    env = {**os.environ, "BLENDER_MCP_PORT": str(PORT), "BLENDER_MCP_HOST": "127.0.0.1", "BLENDER_PATH": BLENDER}
    par = StdioServerParameters(command=str(SROD / ".venv" / "Scripts" / "blender-mcp.exe"), args=[], env=env)
    wyn = {}
    async with stdio_client(par) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            t = await s.list_tools()
            wyn["narzedzia"] = [x.name for x in t.tools]
            kod = ("import bpy\nbpy.ops.mesh.primitive_cube_add(size=2, location=(1, 2, 3))\no = bpy.context.object\no.name = 'TestMCP'\n"
                   "import importlib\nb = [m for m in bpy.context.preferences.addons.keys() if 'bonsai' in m]\n"
                   f"bpy.ops.wm.save_as_mainfile(filepath=r'{tmp / 'mcp_test.blend'}')\n"
                   "result = {'wersja': bpy.app.version_string, 'obiekty': [x.name for x in bpy.data.objects], 'poz': list(o.location), 'bonsai': b}")
            a = await s.call_tool("execute_blender_code", {"code": kod})
            wyn["execute_blender_code"] = a.content[0].text[:600]
            a = await s.call_tool("get_objects_summary", {})
            wyn["get_objects_summary"] = a.content[0].text[:400]
            a = await s.call_tool("search_api_docs", {"query": "bevel modifier"})
            wyn["search_api_docs"] = a.content[0].text[:200]
    return wyn


def main():
    tmp = Path(tempfile.mkdtemp(prefix="bag_mcp_"))
    log = open(tmp / "blender.log", "w")
    p = subprocess.Popen([BLENDER, "--online-mode", "--background", "--command", "blender_mcp", "--port", str(PORT)], stdout=log, stderr=subprocess.STDOUT)
    try:
        if not czekaj(PORT):
            print("BŁĄD: serwer w Blenderze nie wystartował\n", (tmp / "blender.log").read_text(errors="replace")[-1500:])
            return 1
        w = asyncio.run(asyncio.wait_for(klient(tmp), 120))
        print(json.dumps(w, ensure_ascii=False, indent=1))
        ok = "TestMCP" in w["execute_blender_code"] and (tmp / "mcp_test.blend").exists()
        print("WYNIK:", "OK" if ok else "BŁĄD")
        return 0 if ok else 1
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()


if __name__ == "__main__":
    sys.exit(main())
