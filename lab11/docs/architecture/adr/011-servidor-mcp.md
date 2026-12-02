# ADR-011: Exposición de CitaSalud mediante un servidor MCP

- **Estado:** Aceptado (noviembre de 2026)
- **Decisores:** Grupo XX (CitaSalud Arequipa), Construcción de Software 2026B
- **Relacionado:** ADR-005 (patrones de diseño, Lab 07), prompts del Lab 09, agente del Lab 10

## Contexto

El agente del Lab 10 tenía sus herramientas escritas dentro de su propio código. Si el equipo quiere consultar cupos y
citas desde VS Code con Copilot, desde Claude Code o desde el agente propio, cada host necesitaría su propio envoltorio:
con 3 hosts y 3 capacidades serían 9 adaptadores (N × M) en lugar de 3 + 3. Además, la consulta de agenda toca datos de
salud (DNI, celular, motivo de consulta) y una reserva real bloquea un cupo en la agenda de la clínica u hospital.

## Decisión

Publicar el sistema **una sola vez** como el servidor MCP `citasalud`, implementado con el SDK oficial de Python
(`mcp>=2`), protocolo **2026-07-28** (sin sesión; el servidor sigue aceptando hosts antiguos con `initialize`).

**Qué se expone**

| Primitiva | Elementos |
|---|---|
| Herramientas (3) | `cupos_disponibles` y `citas_del_dia` (solo lectura); `reservar_cita_borrador` (única escritura, solo crea) |
| Recursos (4) | `citasalud://agents-md`, `citasalud://reglas-reserva`, `citasalud://estados-cita`, `citasalud://adr/{numero}` |
| Prompts (2) | `resumen_del_dia`, `criterios_de_aceptacion` (prompt v3 del Lab 09) |

**Qué NO se expone:** confirmar, cancelar ni atender citas; bloquear cupos en las agendas externas; cualquier operación
de borrado o edición; el DNI, el nombre y el celular de los pacientes en las consultas de lectura (solo alias); la
sugerencia de especialidad por IA (el LLM sigue detrás de `ProveedorLLM`).

**Transporte:** stdio (el host lanza el servidor como subproceso; no requiere red ni autenticación). Streamable HTTP queda
para cuando el servidor se comparta entre equipos, con OAuth 2.1.

**Controles de seguridad**

1. Mínimo privilegio: una sola herramienta de escritura, que únicamente crea archivos nuevos en modo exclusivo y **no llama a `agenda.reservar()`**.
2. Contratos: salida estructurada (`outputSchema`), `maxLength` en todo texto libre y errores de negocio con `ToolError` que explican cómo corregir.
3. Validación con el dominio del Lab 07 (cadena de validaciones); el servidor no reimplementa reglas.
4. Recurso plantilla con número validado por `\d{3}`; rutas como `../../secretos` se rechazan.
5. DNI y celular enmascarados en el borrador; datos del servidor ficticios o anonimizados.
6. Aprobación humana de la escritura (política del agente `requieren_aprobacion`, derivada de las anotaciones).
7. Auditoría del catálogo de cualquier servidor ajeno antes de conectarlo (`cliente/auditar.py`, reglas R1 a R6) y lista de servidores aprobados con versión fija.
8. Ninguna clave de API en el código ni en la configuración del host.

**Alternativas descartadas**

| Alternativa | Motivo |
|---|---|
| API REST directa | Cada host tendría que escribir su propio cliente y su propio esquema de herramientas; no hay descubrimiento dinámico ni anotaciones de riesgo estándar. |
| Function calling dentro del agente (Lab 10) | Las herramientas quedan acopladas a un solo agente; VS Code, Claude Code o Gemini CLI no podrían reutilizarlas. |
| Exponer la reserva completa (`solicitar_cita`) | Una llamada equivocada del modelo bloquearía cupos reales y emitiría avisos por WhatsApp; se limitó a un borrador revisable. |
| Transporte HTTP desde el inicio | Obliga a resolver autenticación y despliegue sin que exista aún un requisito de uso compartido. |

## Consecuencias

- (+) Las herramientas se publican una vez y las consumen el agente del Lab 10 y los hosts reales sin reescribirlas (N + M).
- (+) El contrato se verifica sin LLM ni red con pruebas de contrato en proceso, y el catálogo ocupa poco contexto (3 herramientas; ~626 → ~483 tokens estimados tras optimizar las descripciones).
- (+) El agente no cambió su núcleo: el adaptador `HerramientasMCP` (patrón Adapter) conserva la interfaz de las herramientas locales.
- (−) Las anotaciones (`readOnlyHint`, etc.) son pistas del servidor, no garantías: la política las usa solo porque el servidor es propio.
- (−) Los argumentos de las llamadas (incluido el DNI de una reserva) viajan en JSON-RPC y quedan en `trazas/`; en el laboratorio se usan solo datos ficticios.
- (−) `citas_del_dia` usa un conjunto de datos ficticio; conectar la agenda real exige definir permisos y retención.
- (−) El auditor por patrones no es infalible: un atacante puede reescribir la instrucción; se combina con revisión humana.
