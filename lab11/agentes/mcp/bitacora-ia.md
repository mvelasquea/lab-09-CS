# Bitácora de uso de IA, Lab 11 (E7)

Registro de las interacciones con el asistente de IA (Claude) durante el laboratorio. Cada integrante debe **revisar, completar y firmar** su parte
con sus propias interacciones: esta bitácora solo es válida si refleja lo que el grupo realmente hizo y decidió.

| # | Qué se pidió | Qué propuso el asistente | Qué se hizo con la propuesta | Evidencia |
|---|---|---|---|---|
| 1 | Diseñar el catálogo MCP de CitaSalud a partir de la Tabla 14 y del código del Lab 07 | 3 herramientas (`cupos_disponibles`, `citas_del_dia`, `reservar_cita_borrador`), 4 recursos y 2 prompts | **Aceptada con un ajuste:** el dominio no tiene un repositorio de citas, así que `citas_del_dia` se apoya en un conjunto de datos ficticio con alias de paciente | `diseno/catalogo-mcp.md`, `servidor_mcp/datos_citas.py` |
| 2 | Decidir qué hace la herramienta de escritura | Crear un borrador de cita y **no** llamar a `agenda.reservar()` | **Aceptada:** una reserva real bloquea un cupo externo y envía avisos; el borrador es revisable | `test_borrador_no_confirma_ni_bloquea_cupos_en_la_agenda` |
| 3 | Escribir la herramienta de escritura tomando como plantilla `registrar_incidencia` | El código modelo usa `write_text`, que puede sobrescribir si dos llamadas calculan el mismo número | **Corregida:** se cambió a apertura exclusiva (`open(..., "x")`) con reintento del número | `test_borrador_nunca_sobrescribe_un_archivo_existente` |
| 4 | Redactar las descripciones de las herramientas | Una primera versión larga, con frases repetidas y la aclaración «solo lectura» dentro del texto | **Corregida tras medir:** el catálogo ocupaba ~626 tokens; al acortar descripciones y apoyarse en las anotaciones bajó a ~483 (-23 %) | `trazas/catalogo_v1.json`, `trazas/catalogo_v2.json`, `protocolo.md` |
| 5 | Agregar dos reglas nuevas al auditor | R5 (escritura sin `destructiveHint`) y R6 (texto libre sin `maxLength`) | **Aceptada, y con efecto en el servidor:** R6 hizo agregar `Field(max_length=...)` a todos los parámetros de texto | `cliente/auditar.py`, `pruebas/test_auditor.py` |
| 6 | Verificar el código sin acceso a red ni al SDK | Probar la lógica contra un sustituto local mínimo de `mcp` y de `pytest` | **Aceptada con límite:** sirve para comprobar reglas del dominio y de los tests, pero **no reemplaza** correr las pruebas con el SDK real | sección «Verificación» del informe |

## Qué NO hizo el asistente por nosotros

- Conectar el servidor a un host real, abrir MCP Inspector y generar la traza JSON-RPC real: esos pasos deben ejecutarse en la máquina del grupo (`uso-en-host.md`, `pruebas/inspector.md`, `protocolo.md`).
- La trayectoria `trayectorias/analista.json` contiene decisiones redactadas por el asistente; las observaciones saldrán reales al ejecutar `analista_mcp.py`. Para decidir con su propio asistente, use `ModeloInteractivo`.
