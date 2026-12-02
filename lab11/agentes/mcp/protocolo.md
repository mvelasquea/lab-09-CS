# Análisis del protocolo y del costo de contexto (E6)

## 1. Cómo se genera la evidencia

    python agentes/mcp/analista_mcp.py          # deja trazas/mcp_trafico.jsonl (tráfico real) y trazas/analista.jsonl
    python agentes/mcp/cliente/traza_mcp.py     # genera trazas/mcp_trafico.mmd y las métricas
    npx @mermaid-js/mermaid-cli -i agentes/mcp/trazas/mcp_trafico.mmd -o agentes/mcp/trazas/secuencia.png
    python agentes/mcp/cliente/medir_catalogo.py --comparar agentes/mcp/trazas/catalogo_v1.json agentes/mcp/trazas/catalogo_v2.json

## 2. Métricas del tráfico (a completar con la corrida real)

| Pregunta | Respuesta según la traza |
|---|---|
| ¿Cuántos mensajes? | [COMPLETAR: `mensajes` y `bytes` de traza_mcp.py] |
| ¿Dónde se va el tiempo? | [COMPLETAR: latencia de `server/discover` (incluye el arranque) frente a `tools/call`] |
| ¿Hubo errores? | Se espera 1 error de negocio: `cupos_disponibles("Pediatría")` rechazado; el agente se corrige solo en el paso 3 [CONFIRMAR con la traza] |
| ¿Qué secuencia de métodos aparece? | [COMPLETAR: `server/discover` → `tools/list` → `resources/read` → `tools/call` …] |

## 3. Costo de contexto del catálogo y optimización medida

Cada herramienta ocupa contexto en cada llamada al modelo. Se midió con `cliente/medir_catalogo.py`
(caracteres de nombre + descripción + esquema, divididos por 4), antes y después de acortar las descripciones.

| Herramienta | Antes (v1) | Después (v2) |
|---|---|---|
| `cupos_disponibles` | ~186 tokens | ~132 tokens |
| `citas_del_dia` | ~172 tokens | ~122 tokens |
| `reservar_cita_borrador` | ~268 tokens | ~229 tokens |
| **Total** | **~626 tokens** | **~483 tokens (-23 %)** |

**Qué se cambió:** se quitó lo que ya dicen las anotaciones (`readOnlyHint` ya indica «solo lectura»; antes se repetía en el texto),
se eliminaron frases de relleno («Consulta en la agenda de una sede los cupos médicos que están libres…») y se compactaron las listas de valores válidos.
Se conservaron los formatos (`AAAA-MM-DD`), los valores válidos, los límites (10 y 20 resultados) y la advertencia de que el borrador **no confirma** la cita.

**Cuidado con la lectura:** las cifras salen de un listado en proceso; con el SDK real el esquema incluye campos adicionales y los totales cambian un poco.
Vuelva a medir con el SDK real y actualice la tabla.

**¿Siguió el agente eligiendo bien las herramientas?** [COMPLETAR: repetir `analista_mcp.py` con el catálogo v2 y comprobar que las acciones elegidas son las mismas que con v1.
La trayectoria grabada usa las mismas herramientas en el mismo orden, pero la decisión de un modelo real con v2 solo se confirma ejecutándola.]
