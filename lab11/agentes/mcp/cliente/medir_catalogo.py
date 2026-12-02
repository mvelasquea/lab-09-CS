"""Mide cuánto contexto ocupa el catálogo de herramientas (E6).

El nombre, la descripción y el esquema de cada herramienta viajan al modelo en CADA llamada.
Se estima el costo como caracteres / 4 (aproximación usada en la guía del laboratorio).

Uso:
  python agentes/mcp/cliente/medir_catalogo.py                       # mide y muestra
  python agentes/mcp/cliente/medir_catalogo.py --guardar trazas/catalogo_v2.json
  python agentes/mcp/cliente/medir_catalogo.py --comparar trazas/catalogo_v1.json trazas/catalogo_v2.json

Se conecta al servidor en el mismo proceso (sin red ni LLM), igual que las pruebas de contrato.
"""
import argparse, asyncio, json, pathlib, sys

MCP_DIR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP_DIR / "servidor_mcp"))


def tokens(texto: str) -> int:
    return round(len(texto) / 4)


async def medir() -> dict:
    from mcp import Client
    import citasalud_mcp as srv
    async with Client(srv.mcp) as c:
        herramientas = (await c.list_tools()).tools
    out = {}
    for t in herramientas:
        definicion = json.dumps({"name": t.name, "description": t.description, "inputSchema": t.input_schema},
                                ensure_ascii=False)
        out[t.name] = {"descripcion": t.description, "caracteres": len(definicion), "tokens": tokens(definicion)}
    return out


def mostrar(m: dict) -> None:
    for n, v in m.items():
        print(f"  {n:<24} {v['caracteres']:>5} caracteres  ~{v['tokens']} tokens")
    print(f"  {'TOTAL':<24} {sum(v['caracteres'] for v in m.values()):>5} caracteres  ~{sum(v['tokens'] for v in m.values())} tokens")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--guardar")
    ap.add_argument("--comparar", nargs=2)
    a = ap.parse_args()
    if a.comparar:
        antes, despues = (json.load(open(f, encoding="utf-8")) for f in a.comparar)
        ta, td = (sum(v["tokens"] for v in d.values()) for d in (antes, despues))
        print(f"Antes: ~{ta} tokens | Después: ~{td} tokens | Reducción: {ta - td} ({(ta - td) / ta:.0%})")
    else:
        m = asyncio.run(medir())
        mostrar(m)
        if a.guardar:
            json.dump(m, open(a.guardar, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
