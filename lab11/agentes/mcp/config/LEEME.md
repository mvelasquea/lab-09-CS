# Conectar el servidor MCP de CitaSalud a un host real
| Host | Archivo | Ubicación |
|---|---|---|
| VS Code + GitHub Copilot (modo agente) | `.vscode/mcp.json` | raíz del repositorio (ya incluido) |
| Claude Code | `.mcp.json` | raíz del repositorio (ya incluido), o `claude mcp add citasalud -- python agentes/mcp/servidor_mcp/citasalud_mcp.py` |
| Gemini CLI | `.gemini/settings.json` | proyecto (ya incluido) |
| MCP Inspector | — | `npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/citasalud_mcp.py` |

Requisitos: `pip install "mcp>=2" pytest radon` y Python 3.10 o superior. Verifique la documentación vigente de cada host: los formatos cambian con frecuencia.
No coloque claves de API en estos archivos; si algún día hacen falta, use variables de entorno.
