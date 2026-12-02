# Evidencias de MCP Inspector (E3)

Comando: `npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/citasalud_mcp.py`

Se necesitan **tres capturas comentadas**. Guarde las imágenes en `pruebas/img/` y complete cada comentario.

| # | Captura | Qué hacer en Inspector | Qué debe verse | Comentario del grupo |
|---|---|---|---|---|
| 1 | Catálogo | Pestaña *Tools* → *List Tools* | 3 herramientas con su descripción y esquema; `reservar_cita_borrador` sin la marca de solo lectura | [COMPLETAR] |
| 2 | Llamada correcta | `cupos_disponibles` con `especialidad = PEDIATRIA`, `sede = CLINICA` | `total: 1` y el cupo `C4` con el Dr. Condori, 2026-10-27T11:00; contenido estructurado | [COMPLETAR] |
| 3 | Llamada con error | `citas_del_dia` con `fecha = 27/10/2026` (o `cupos_disponibles` con `ODONTOLOGIA`) | resultado con `isError: true` y mensaje que explica el formato o los valores válidos | [COMPLETAR] |

Verificaciones adicionales pedidas por la guía:

- [ ] Cada descripción se entiende sin leer el código.
- [ ] Un argumento inválido devuelve un error útil.
- [ ] El recurso `citasalud://adr/{numero}` acepta `005` y rechaza `../../secretos`.
