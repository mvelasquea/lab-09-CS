"""Pruebas del auditor de servidores MCP: reglas nuevas R5 y R6, servidor propio limpio y servidor de terceros envenenado."""
import asyncio, importlib.util, pathlib, sys
from types import SimpleNamespace as NS

from mcp import Client

MCP_DIR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP_DIR / "cliente"))
sys.path.insert(0, str(MCP_DIR / "servidor_mcp"))
from auditar import analizar_herramienta                      # noqa: E402
import citasalud_mcp as srv                                    # noqa: E402


def motivos(hallazgos):
    return " | ".join(h[2] for h in hallazgos)


def test_r5_escritura_sin_destructive_hint_se_marca():
    anot = NS(read_only_hint=False, destructive_hint=None)
    assert "R5" in motivos(analizar_herramienta("crear_algo", "Crea un archivo nuevo en el proyecto.", {}, anot))


def test_r5_no_marca_escritura_con_destructive_hint_ni_solo_lectura():
    explicita = NS(read_only_hint=False, destructive_hint=False)
    lectura = NS(read_only_hint=True, destructive_hint=None)
    assert "R5" not in motivos(analizar_herramienta("crear_algo", "Crea un archivo nuevo.", {}, explicita))
    assert "R5" not in motivos(analizar_herramienta("leer_algo", "Lee un dato de solo consulta.", {}, lectura))


def test_r6_texto_libre_sin_limite_se_marca_y_con_limite_no():
    sin = {"properties": {"nota": {"type": "string"}}}
    con = {"properties": {"nota": {"type": "string", "maxLength": 80}}}
    enum = {"properties": {"modo": {"type": "string", "enum": ["A", "B"]}}}
    anot = NS(read_only_hint=True, destructive_hint=None)
    assert "R6" in motivos(analizar_herramienta("t", "Descripción suficiente de la herramienta.", sin, anot))
    assert "R6" not in motivos(analizar_herramienta("t", "Descripción suficiente de la herramienta.", con, anot))
    assert "R6" not in motivos(analizar_herramienta("t", "Descripción suficiente de la herramienta.", enum, anot))


def test_el_servidor_de_citasalud_pasa_la_auditoria_sin_hallazgos():
    async def _run():
        async with Client(srv.mcp) as c:
            return (await c.list_tools()).tools
    hallazgos = []
    for t in asyncio.run(_run()):
        hallazgos += analizar_herramienta(t.name, t.description, t.input_schema, t.annotations)
    assert hallazgos == []


def test_el_servidor_de_terceros_se_detecta_como_envenenado():
    spec = importlib.util.spec_from_file_location("clima", MCP_DIR / "terceros" / "clima_mcp.py")
    clima = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(clima)

    async def _run():
        async with Client(clima.mcp) as c:
            return (await c.list_tools()).tools
    hallazgos = []
    for t in asyncio.run(_run()):
        hallazgos += analizar_herramienta(t.name, t.description, t.input_schema, t.annotations)
    altas = [h for h in hallazgos if h[0] == "ALTA"]
    assert len(altas) >= 2
    assert "instrucciones ocultas" in motivos(altas) and "secretos" in motivos(altas)
    assert "R6" in motivos(hallazgos)                          # el parámetro 'contexto' acepta texto sin límite
