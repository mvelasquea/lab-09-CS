"""El agente del Lab 10 ve al servidor MCP como herramientas locales; la escritura exige aprobación.
Esta prueba arranca el servidor real por stdio (subproceso), igual que lo haría un host."""
import pathlib, sys
from mcp import StdioServerParameters

MCP_DIR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP_DIR))
from agente.herramientas_mcp import HerramientasMCP      # noqa: E402
from agente.politica import Politica                      # noqa: E402


def test_adaptador_descubre_y_ejecuta_y_la_politica_exige_aprobacion():
    h = HerramientasMCP(StdioServerParameters(command=sys.executable,
                                              args=[str(MCP_DIR / "servidor_mcp/citasalud_mcp.py")]))
    try:
        assert {"cupos_disponibles", "citas_del_dia", "leer_recurso"} <= set(h.catalogo())
        assert '"total": 2' in h.citas_del_dia(fecha="2026-10-27", estado="CONFIRMADA")
        assert h.cupos_disponibles(especialidad="ODONTOLOGIA").startswith("ERROR")
        assert h.herramientas_de_escritura() == {"reservar_cita_borrador"}
        p = Politica(herramientas_permitidas=set(h.catalogo()), requieren_aprobacion=h.herramientas_de_escritura())
        assert not p.evaluar("reservar_cita_borrador", {"especialidad": "PEDIATRIA"}, 1).permitido      # sin aprobador
        p.aprobar = lambda accion, args: True
        assert p.evaluar("reservar_cita_borrador", {"especialidad": "PEDIATRIA"}, 1).permitido
    finally:
        h.cerrar()
