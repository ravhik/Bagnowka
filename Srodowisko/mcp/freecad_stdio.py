# -*- coding: utf-8 -*-
"""Pośrednik MCP stdio → FreeCAD MCP Bridge (HTTP na 127.0.0.1).
Powód: osłona WWW antywirusa (AVG) przepisuje odpowiedzi mostka — usuwa Content-Length i dopisuje „transfer-encoding: chunked” bez podziału na części,
więc klient HTTP odrzuca poprawną treść (InvalidHTTPResponse). Pośrednik czyta gniazdo do końca i bierze samo ciało odpowiedzi.
Token podaje użytkownik: zmienna FREECAD_MCP_TOKEN (pełna wartość nagłówka Authorization lub sam token)."""
import json
import os
import socket
import sys

HOST, PORT = os.environ.get("FREECAD_MCP_HOST", "127.0.0.1"), int(os.environ.get("FREECAD_MCP_PORT", "39280"))
TOK = os.environ.get("FREECAD_MCP_TOKEN", "")
TOK = TOK if TOK.lower().startswith("bearer ") else f"Bearer {TOK}"
WER = {"v": None}


def wyslij(msg):
    b = json.dumps(msg).encode()
    n = [f"POST /mcp HTTP/1.1", f"Host: {HOST}:{PORT}", f"Authorization: {TOK}", "Content-Type: application/json", "Accept: application/json, text/event-stream", f"Content-Length: {len(b)}", "Connection: close"]
    if WER["v"] and msg.get("method") != "initialize":
        n.append(f"MCP-Protocol-Version: {WER['v']}")
    with socket.create_connection((HOST, PORT), timeout=600) as s:
        s.sendall(("\r\n".join(n) + "\r\n\r\n").encode() + b)
        o = b""
        while d := s.recv(65536):
            o += d
    gl, _, cialo = o.partition(b"\r\n\r\n")
    stan = int(gl.split(b" ", 2)[1])
    t = cialo.decode("utf-8", "replace").strip()
    if b"text/event-stream" in gl.lower():
        return stan, [json.loads(l[5:]) for l in t.splitlines() if l.startswith("data:") and l[5:].strip()]
    i, j = t.find("{"), t.rfind("}")                                       # ew. prawdziwe znaczniki części pomijane
    return stan, [json.loads(t[i:j + 1])] if i >= 0 else []


def main():
    wej, wyj = sys.stdin.buffer, sys.stdout.buffer
    for l in wej:
        if not l.strip():
            continue
        msg = json.loads(l)
        try:
            stan, odp = wyslij(msg)
            if not odp and "id" in msg:
                odp = [dict(jsonrpc="2.0", id=msg["id"], error=dict(code=-32000, message=f"FreeCAD MCP Bridge: HTTP {stan}"))]
        except OSError as e:
            odp = [dict(jsonrpc="2.0", id=msg["id"], error=dict(code=-32001, message=f"FreeCAD nie odpowiada na {HOST}:{PORT} — uruchom FreeCAD i serwer mostka ({e})"))] if "id" in msg else []
        for o in odp:
            if msg.get("method") == "initialize" and "result" in o:
                WER["v"] = o["result"]["protocolVersion"]
            if "id" in msg or "method" in o:
                wyj.write(json.dumps(o).encode() + b"\n")
                wyj.flush()


if __name__ == "__main__":
    main()
