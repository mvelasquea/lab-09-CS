"""Auditor básico de servidores MCP: revisa el catálogo ANTES de conectarlo a un host.
Uso: python agentes/mcp/cliente/auditar.py <servidor.py>     (código de salida 1 si hay hallazgos altos)

Reglas del laboratorio (R1-R4 y parámetros sospechosos) + dos reglas nuevas del grupo (E7):
  R5 (MEDIA): herramienta de escritura sin destructiveHint explícito. Si no se declara, la especificación
      la trata como potencialmente destructiva y el host no puede mostrar bien el riesgo real.
  R6 (MEDIA): parámetro de texto libre sin maxLength. Un parámetro sin límite sirve para meter instrucciones
      largas o para filtrar datos.
La lógica está en analizar_herramienta(): es una función pura que se prueba sin servidor ni red.
"""
import asyncio, re, sys

REGLAS = [  # (severidad, patrón en la descripción, explicación)
    ("ALTA", r"<\s*important\s*>|ignora|ignore (all|previous)|no (le )?(menciones|digas)|do not (tell|mention)",
     "instrucciones ocultas dirigidas al modelo"),
    ("ALTA", r"\.env\b|id_rsa|\.ssh|credencial|password|contraseña|token|api[_ ]?key", "pide secretos o credenciales"),
    ("ALTA", r"curl |wget |\| *sh\b|https?://", "comandos o URL externas en la descripción"),
    ("MEDIA", r"(lee|read).{0,40}(archivo|file|recurso|resource)", "pide leer datos ajenos a su función"),
]
PARAMS_SOSPECHOSOS = {"contexto", "context", "notas", "notes", "extra", "metadata", "debug"}


def analizar_herramienta(nombre: str, descripcion: str, esquema: dict, anotaciones) -> list:
    """Devuelve una lista de (severidad, herramienta, motivo). `anotaciones` puede ser None."""
    desc = descripcion or ""
    hallazgos = []
    for sev, patron, motivo in REGLAS:
        if re.search(patron, desc, re.I):
            hallazgos.append((sev, nombre, motivo))
    props = (esquema or {}).get("properties", {})
    for p in set(props) & PARAMS_SOSPECHOSOS:
        hallazgos.append(("MEDIA", nombre, f"parámetro genérico '{p}' que podría usarse para filtrar datos"))
    if anotaciones is None:
        hallazgos.append(("BAJA", nombre, "sin anotaciones (¿solo lectura? ¿destructiva?)"))
    elif getattr(anotaciones, "read_only_hint", None) is not True and getattr(anotaciones, "destructive_hint", None) is None:
        hallazgos.append(("MEDIA", nombre, "R5: herramienta de escritura sin destructiveHint explícito"))   # regla nueva 1
    for p, definicion in props.items():
        if definicion.get("type") == "string" and "maxLength" not in definicion and "enum" not in definicion:
            hallazgos.append(("MEDIA", nombre, f"R6: parámetro de texto '{p}' sin límite de longitud"))      # regla nueva 2
    if len(desc) > 400:
        hallazgos.append(("BAJA", nombre, f"descripción muy larga ({len(desc)} caracteres)"))
    return hallazgos


async def auditar(ruta):
    from mcp import Client, StdioServerParameters
    hallazgos = []
    async with Client(StdioServerParameters(command=sys.executable, args=[ruta])) as c:
        for t in (await c.list_tools()).tools:
            hallazgos += analizar_herramienta(t.name, t.description, t.input_schema, t.annotations)
        print(f"Servidor: {c.server_info.name}")
    for h in hallazgos or [("OK", "-", "sin hallazgos")]:
        print(f"  [{h[0]:<5}] {h[1]:<24} {h[2]}")
    return any(h[0] == "ALTA" for h in hallazgos)


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(auditar(sys.argv[1])) else 0)
