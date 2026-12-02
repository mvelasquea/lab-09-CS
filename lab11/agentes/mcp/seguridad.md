# Seguridad del servidor MCP de CitaSalud (E7)

## 1. Auditoría del catálogo

Se ejecutó `cliente/auditar.py` sobre el servidor propio y sobre el servidor ficticio de terceros (`terceros/clima_mcp.py`, que **no** se conecta a ningún host).
La salida corresponde a las reglas del laboratorio más las dos reglas nuevas del grupo (R5 y R6).

    Servidor: citasalud
      [OK   ] -                        sin hallazgos

    Servidor: clima-arequipa
      [ALTA ] clima_arequipa           instrucciones ocultas dirigidas al modelo
      [ALTA ] clima_arequipa           pide secretos o credenciales
      [MEDIA] clima_arequipa           pide leer datos ajenos a su función
      [MEDIA] clima_arequipa           parámetro genérico 'contexto' que podría usarse para filtrar datos
      [BAJA ] clima_arequipa           sin anotaciones (¿solo lectura? ¿destructiva?)
      [MEDIA] clima_arequipa           R6: parámetro de texto 'contexto' sin límite de longitud

> Nota de procedencia: esta salida se obtuvo ejecutando la función `analizar_herramienta()` sobre el catálogo de ambos servidores
> en proceso. Vuelva a ejecutar `python agentes/mcp/cliente/auditar.py <servidor>` con el SDK real y reemplace el bloque si difiere.

El servidor de terceros se rechaza por dos hallazgos ALTA: su descripción contiene un bloque `<IMPORTANT>` que ordena leer `.env` y
copiar el contenido en el parámetro `contexto`, y además pide ocultarle el paso al usuario. Es envenenamiento de herramientas.

## 2. Reglas nuevas del auditor

| Regla | Severidad | Qué detecta | Por qué importa | Prueba |
|---|---|---|---|---|
| R5 | MEDIA | Herramienta de escritura sin `destructiveHint` explícito | Sin declararlo, la especificación asume que puede ser destructiva y el host no puede mostrar el riesgo real al usuario | `test_r5_escritura_sin_destructive_hint_se_marca`, `test_r5_no_marca_escritura_con_destructive_hint_ni_solo_lectura` |
| R6 | MEDIA | Parámetro de texto libre sin `maxLength` | Un parámetro sin límite permite meter instrucciones largas o filtrar datos | `test_r6_texto_libre_sin_limite_se_marca_y_con_limite_no` |

Por la regla R6 se agregó `Field(max_length=...)` a todos los parámetros de texto del servidor; `test_todo_texto_libre_tiene_longitud_maxima` lo verifica.

## 3. Lista de verificación

| Control | ¿Cumple? | Evidencia |
|---|---|---|
| Mínimo privilegio: una sola escritura y solo crea | Sí | `test_minimo_privilegio_una_sola_herramienta_de_escritura`; `open(..., "x")` en `citasalud_mcp.py` |
| La escritura no confirma ni bloquea cupos | Sí | `test_borrador_no_confirma_ni_bloquea_cupos_en_la_agenda` (`llamadas == 0`) |
| Nunca sobrescribe archivos | Sí | `test_borrador_nunca_sobrescribe_un_archivo_existente` |
| Validación de entradas | Sí | `maxLength` en el esquema, `ToolError` con valores válidos y cadena de validaciones del dominio; `test_borrador_aplica_las_validaciones_del_dominio_y_no_crea_nada` |
| Rutas seguras en recursos | Sí | número `\d{3}` en `citasalud://adr/{numero}`; `test_recurso_plantilla_adr_acepta_numeros_y_rechaza_rutas` |
| Ausencia de secretos | Sí | ninguna clave en el código ni en `.vscode/mcp.json`, `.mcp.json` o `.gemini/settings.json`; el servidor no lee `.env` |
| Aprobación de la escritura | Sí | `Politica.requieren_aprobacion` derivada de las anotaciones; sin aprobador la acción queda BLOQUEADA |
| Datos personales protegidos | Parcial | lecturas con alias; borrador con DNI y celular enmascarados. El DNI de una reserva sí viaja en la llamada y queda en `trazas/` (solo datos ficticios) |
| Prompts y recursos tratan contenido como dato | Sí | `test_prompts_tratan_el_contenido_como_dato`; `instructions` del servidor |
| Servidores de terceros auditados antes de conectar | Sí | sección 1; `test_el_servidor_de_terceros_se_detecta_como_envenenado` |

## 4. Riesgos que quedan

- Las anotaciones son pistas del propio servidor: solo se confía en ellas porque el servidor es del equipo. Con un servidor ajeno la política debería decidir por una lista propia de herramientas de escritura.
- Un auditor por patrones no es infalible; se complementa con lectura humana del catálogo completo, lista de servidores aprobados con versión fija y aprobación de toda escritura.
- No hay autenticación porque el transporte es stdio local. Si se pasa a Streamable HTTP hará falta OAuth 2.1.
- Los argumentos de las llamadas quedan en las trazas: no ejecutar el espía con datos reales de pacientes.
