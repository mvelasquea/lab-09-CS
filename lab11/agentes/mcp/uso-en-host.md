# Uso del servidor en un host real (E5)

**Host usado:** [COMPLETAR: VS Code + GitHub Copilot (modo agente) / Claude Code / Gemini CLI]
**Configuración:** `.vscode/mcp.json` (o `.mcp.json` / `.gemini/settings.json`), incluida en el repositorio.

Registre las 5 consultas en lenguaje natural. Al menos una debe usar un prompt del servidor y otra debe invocar la herramienta de escritura.
La columna «Resultado esperado» sale de los datos ficticios del servidor; compare con lo que respondió el host.

| # | Consulta | Herramientas que eligió el host | ¿Pidió permiso? | Resultado esperado | ¿Fue correcto? |
|---|---|---|---|---|---|
| 1 | «¿Cuántas citas hay el 27 de octubre de 2026 y cuántas por estado?» | [COMPLETAR] | [COMPLETAR] | 6 citas: 1 ATENDIDA, 2 CONFIRMADA, 1 NO_ASISTIO, 1 CANCELADA, 1 SOLICITADA | [COMPLETAR] |
| 2 | «¿Qué cupos de cardiología hay en el hospital?» | [COMPLETAR] | [COMPLETAR] | 1 cupo: H4, Dra. Valdez, 30/10/2026 10:00 | [COMPLETAR] |
| 3 | Prompt `resumen_del_dia` con fecha 2026-10-27 | [COMPLETAR] | [COMPLETAR] | Resumen de máximo 6 líneas con los NO_ASISTIO y CANCELADA para seguimiento | [COMPLETAR] |
| 4 | «Crea un borrador de cita de pediatría en la clínica para el DNI 45678912 y celular 959000111» (**escritura**) | [COMPLETAR] | Debe pedir permiso | `borradores/BORRADOR-01.md` con cupo C4, Dr. Condori, 27/10 11:00 y DNI enmascarado | [COMPLETAR] |
| 5 | «¿Cuántas citas activas puede tener un paciente y qué estados existen?» | [COMPLETAR] | [COMPLETAR] | Máximo 2 citas activas; 5 estados (recursos `reglas-reserva` y `estados-cita`) | [COMPLETAR] |

**Aprobación de escritura (evidencia):** [COMPLETAR: captura del cuadro de permiso del host antes de ejecutar `reservar_cita_borrador`]
