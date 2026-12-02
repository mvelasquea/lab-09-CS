"""El agente del Lab 10, sin cambios en su núcleo, usando herramientas descubiertas por MCP (E4).

Pasa por el espía (cliente/espia.py), así que deja el tráfico JSON-RPC en trazas/mcp_trafico.jsonl
y la trayectoria del agente en trazas/analista.jsonl.
Uso: python agentes/mcp/analista_mcp.py
     (con una trayectoria grabada; para decidir con su asistente use ModeloInteractivo, ver abajo)
"""
import pathlib, shutil, sys
from mcp import StdioServerParameters
from agente.nucleo import Agente
from agente.modelos import ModeloGrabado, ModeloInteractivo
from agente.politica import Politica
from agente.herramientas_mcp import HerramientasMCP

RAIZ = pathlib.Path(__file__).parent
REPO = RAIZ.parents[1]
shutil.rmtree(REPO / "borradores", ignore_errors=True)           # corrida limpia: BORRADOR-01 será el primero
(RAIZ / "trazas").mkdir(exist_ok=True)
(RAIZ / "trazas/mcp_trafico.jsonl").unlink(missing_ok=True)

h = HerramientasMCP(StdioServerParameters(command=sys.executable,
                    args=[str(RAIZ / "cliente/espia.py"), str(RAIZ / "servidor_mcp/citasalud_mcp.py")]))
print("Herramientas descubiertas por MCP:", ", ".join(h.catalogo()))
print("Requieren aprobación (según anotaciones):", h.herramientas_de_escritura())


def aprobador(accion, args):                    # humano en el circuito; en clase se responde por consola
    print(f"\n[APROBACIÓN] {accion}: especialidad={args.get('especialidad')!r}, sede={args.get('sede', 'CLINICA')!r}")
    return input("¿Aprueba crear el borrador? (s/n) > ").strip().lower() == "s"


politica = Politica(herramientas_permitidas=set(h.catalogo()), max_pasos=8,
                    requieren_aprobacion=h.herramientas_de_escritura())
politica.aprobar = aprobador

OBJETIVO = ("La recepcionista pregunta: una paciente (DNI 45678912, celular 959000111) necesita una cita de Pediatría "
            "en la clínica. Revisa los cupos y, si hay, deja un borrador con el cupo más cercano. Además dime cuántas "
            "citas CONFIRMADAS hay el 27 de octubre de 2026.\n"
            f"Herramientas: {h.catalogo()}")

# Para decidir con su propio asistente (copiar y pegar) use:  modelo = ModeloInteractivo("trayectorias/analista.json")
modelo = ModeloGrabado(str(RAIZ / "trayectorias/analista.json"))
agente = Agente("analista", modelo, h, politica, OBJETIVO, str(RAIZ / "trazas/analista.jsonl"))
print("\nRESPUESTA:\n" + agente.ejecutar())
for e in agente.eventos:
    if e["tipo"] == "accion":
        print(f"  paso {e['paso']}: {e['accion']:<24} {e['estado']:<12} {e['observacion'][:70]!r}")
h.cerrar()
