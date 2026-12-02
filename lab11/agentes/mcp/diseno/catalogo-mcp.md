# Catálogo MCP de CitaSalud Arequipa (E1)

Servidor `citasalud` (SDK oficial de Python, protocolo 2026-07-28, transporte stdio). El servidor **no duplica reglas**:
las herramientas llaman al dominio del Lab 07 (`src/citas/despues`: fábrica de agendas, políticas, validaciones, estados).

## Qué se expone y con qué primitiva

| Capacidad | Primitiva | ¿Escribe? | Justificación |
|---|---|---|---|
| Cupos libres de una especialidad en una sede | Herramienta `cupos_disponibles` | No | Consulta con parámetros que el modelo debe elegir (especialidad y sede). Máximo 10 cupos para no saturar el contexto. |
| Citas de una fecha, con filtro por estado | Herramienta `citas_del_dia` | No | Consulta filtrada; devuelve alias del paciente (nunca DNI ni nombre). Máximo 20 citas. |
| Solicitar una cita (solo borrador) | Herramienta `reservar_cita_borrador` | Sí, solo crea | Única escritura: crea un archivo `borradores/BORRADOR-NN.md`. No confirma la cita ni bloquea el cupo. |
| AGENTS.md | Recurso `citasalud://agents-md` | No | Contexto estable de reglas para agentes; lo decide el host. |
| Reglas de reserva | Recurso `citasalud://reglas-reserva` | No | Máximo de citas activas, especialidades, sedes y políticas; salen del dominio. |
| Estados y transiciones de la cita | Recurso `citasalud://estados-cita` | No | Máquina de estados del Lab 05. |
| ADR por número | Recurso plantilla `citasalud://adr/{numero}` | No | Decisiones de arquitectura; el número se valida con `\d{3}`. |
| Resumen del día | Prompt `resumen_del_dia(fecha)` | No | Plantilla que el usuario invoca; usa `citas_del_dia`. |
| Criterios de aceptación | Prompt `criterios_de_aceptacion(historia)` | No | Prompt v3 del Lab 09 reutilizado tal cual. |

Totales: 3 herramientas, 4 recursos (3 fijos y 1 plantilla) y 2 prompts.

## Descripciones escritas antes de programar (resumen)

- `cupos_disponibles(especialidad, sede="CLINICA")`: devuelve hasta 10 cupos libres (id, médico, inicio ISO y carga). Especialidad: MEDICINA_GENERAL, PEDIATRIA, CARDIOLOGIA o DERMATOLOGIA. Sede: CLINICA u HOSPITAL.
- `citas_del_dia(fecha, estado="")`: fecha `AAAA-MM-DD`; estado opcional entre los cinco del dominio. Hasta 20 citas.
- `reservar_cita_borrador(dni, celular, especialidad, sede="CLINICA", politica="PROXIMO")`: DNI de 8 dígitos y celular de 9 dígitos que empieza con 9; política PROXIMO, CARGA o PREFERIDO.

## Por qué la escritura no puede causar daño irreversible

1. Solo **crea** archivos nuevos, en modo exclusivo (`open(..., "x")`): no puede sobrescribir ni borrar uno existente.
2. No llama a `agenda.reservar()`: **no confirma la cita ni bloquea el cupo** en la agenda de la clínica u hospital. Un borrador equivocado se ignora y no deja efectos en el sistema externo.
3. Aplica las mismas validaciones del dominio (DNI, celular, especialidad, límite de 2 citas activas) antes de escribir.
4. Guarda el DNI y el celular **enmascarados** (`****8912`), de modo que el archivo no contiene el dato completo.
5. Declara `readOnlyHint=false`, `destructiveHint=false`, `idempotentHint=false`; el agente exige aprobación humana para ella.
