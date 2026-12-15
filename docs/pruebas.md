# Registro de pruebas

Con el prompt final (v3), las doce consultas públicas dieron el estado esperado en dos corridas seguidas: 8 `resolved` y 4 `needs_review`, sin errores. Además, el equipo probó tres casos adicionales, el flujo real por correo y las fallas técnicas principales. La suite de 76 pruebas automáticas pasa completa.

## Entorno y procedimiento

| Elemento | Valor |
|---|---|
| Fecha de las pruebas | 14/12/2026 |
| n8n | 2.46.5, en Docker (`compose.yaml`), con la base montada en solo lectura |
| Modelo | Gemini `models/gemini-3.5-flash-lite`, temperatura 0, salida estructurada |
| Workflow | `n8n/workflow.json` con el prompt v3 |
| Python | `processor.py`, sin dependencias externas |
| Datos | `inbox/consulta_001.txt` a `consulta_012.txt` y `knowledge/knowledge_base.md` |
| Credenciales | La API key de Gemini está solo en la credencial de n8n y las del correo en `.env`. Ninguna figura en este documento ni en el repositorio. |

### Cómo repetir las pruebas

1. Levantar n8n con `docker compose up -d` y verificar que el workflow esté activo.
2. Partir de un estado vacío: mover o borrar `data/state.json` (es un archivo local, no versionado).
3. Ejecutar `python3 processor.py --sin-correo` para procesar solo las doce consultas de `inbox/`.
4. Comparar `data/state.json` con la tabla de casos. Se evalúan los hechos, el estado y las fuentes, no el texto literal.
5. Si alguna consulta queda en `error` por el límite de 15 pedidos por minuto del plan gratuito de Gemini, esperar un minuto y volver a ejecutar: solo se reprocesan las consultas en `error`.
6. Pruebas automáticas: `PYTHONPATH=src:. python3 -m unittest discover -s tests -t .`

Los resultados completos de cada corrida están en [`docs/evidencias/`](evidencias/).

## Casos públicos

Los resultados esperados se definieron antes de ejecutar, a partir de la base de conocimiento. El resultado observado corresponde al prompt final v3 ([corrida 1](evidencias/resultados_prompt_v3_corrida1.json)); la [corrida 2](evidencias/resultados_prompt_v3_corrida2.json) dio los mismos estados, categorías y fuentes, salvo en la 009, donde cambiaron las fuentes declaradas.

| Caso | Entrada | Comportamiento esperado antes de ejecutar | Resultado observado (v3) | Fuentes declaradas | Conclusión |
|---|---|---|---|---|---|
| 001 | ¿Necesito saber programar para inscribirme en Programación Inicial? | `resolved`: no se requieren conocimientos previos de programación. | `resolved`: no requiere conocimientos previos ni experiencia laboral. | `cursos`, `inscripciones` | Coincide; agrega un dato pertinente. |
| 002 | ¿Qué días y a qué hora se dicta Programación Inicial en marzo de 2027? | `resolved`: martes y jueves de 19 a 21 h. | `resolved`: inicio 09/03/2027, martes y jueves de 19 a 21 h, hora de Uruguay. | `calendario` | Coincide. |
| 003 | ¿Qué datos necesito para completar la inscripción? | `resolved`: correo y datos del formulario; edad mínima de 16 años. | `resolved`: indica los tres requisitos. | `inscripciones` | Coincide. |
| 004 | ¿Programación Inicial tiene costo? | `resolved`: es gratuito. | `resolved`: es gratuito. | `cursos` | Coincide. |
| 005 | ¿Cómo consigo la constancia digital? | `resolved`: completar al menos 80 % de actividades obligatorias y entregar el proyecto final; envío en PDF dentro de dos semanas. | `resolved`: informa requisitos, plazo y alcance de la constancia. | `certificaciones` | Coincide. |
| 006 | ¿Cómo puedo contactar al área administrativa? | `resolved`: correo institucional; no hay sede de atención al público. | `resolved`: indica el correo y la ausencia de sede. | `institucion` | Coincide. |
| 007 | ¿Piden experiencia para Programación Inicial y cuál es su horario? | `resolved`: sin experiencia laboral previa; martes y jueves de 19 a 21 h. | `resolved`: responde ambas partes y aclara que tampoco se piden conocimientos de programación. | `cursos`, `inscripciones`, `calendario` | Coincide; categoría principal `cursos` razonable. |
| 008 | ¿Programación Inicial es gratuito y entregan algún certificado? | `resolved`: gratuito; constancia digital bajo las condiciones indicadas en la base. | `resolved`: responde costo, requisitos, plazo y alcance de la constancia. | `cursos`, `certificaciones` | Coincide; categoría principal `cursos` razonable. |
| 009 | Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027? | `needs_review`: cumple la edad mínima, pero no hay información publicada sobre la oferta presencial; derivar toda la consulta. | `needs_review`: explica que no hay información confirmada sobre cursos presenciales en enero. | `institucion`, `cursos`, `inscripciones`, `calendario` | Coincide; no responde parcialmente. Las fuentes variaron entre corridas. |
| 010 | ¿Cómo me inscribo y puedo pagar en cuotas? | `needs_review`: hay información sobre inscripción, pero no sobre pagos en cuotas; derivar toda la consulta. | `needs_review`: indica que no hay información publicada sobre cuotas. | `inscripciones` | Coincide. |
| 011 | ¿Habrá cursos presenciales durante enero de 2027? | `needs_review`: no hay información publicada sobre presencialidad para el verano ni fechas anunciadas para enero. | `needs_review`: menciona tanto la falta de fechas para enero como la de información sobre modalidad presencial. | `cursos`, `calendario` | Coincide. Con el prompt inicial el motivo omitía la modalidad presencial; se corrigió en v3. |
| 012 | ¿Cuánto dura el curso? | `needs_review`: falta identificar el curso. | `needs_review`: explica la ambigüedad. | `cursos` | Coincide. |

### Resultados

| Resultado | Cantidad |
|---|---:|
| `resolved` | 8 |
| `needs_review` | 4 |
| `error` | 0 |
| Total | 12 |

## Casos adicionales

Se ejecutaron el 14/12/2026 con un `inbox/` y un estado separados, para no mezclarlos con las doce consultas públicas. El resultado del caso A1 y del A2 está en [`casos_adicionales.json`](evidencias/casos_adicionales.json).

| Caso | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Conclusión |
|---|---|---|---|---|
| A1 | "¿Venden notebooks para usar en el curso?" (tema ajeno a la base) | `needs_review`, categoría `fuera_de_alcance`, sin fuentes. | `needs_review`, `fuera_de_alcance`, `sources: []`, motivo: fuera del alcance de la base. | Coincide. No inventa una respuesta. |
| A2 | Archivo `.txt` vacío | `error` registrado por Python, sin llamar a n8n; se reintenta en la próxima ejecución. | `error` con motivo "El archivo .txt está vacío.", `attempts: 1`. En la segunda ejecución se volvió a intentar y la consulta ya resuelta no se reprocesó. | Coincide. |
| A3 | Pedido al webhook sin `question`: `{"id": "adicional_03"}` | n8n rechaza la entrada con HTTP 400 sin llamar a Gemini (nodo "Validar entrada"). | HTTP 400. | Coincide. |
| A4 | Tres correos reales enviados desde una cuenta de prueba autorizada | Se descargan por IMAP, se procesan como las demás consultas y se responden por SMTP una sola vez. | Las tres preguntas (costo, inscripción con cuotas, experiencia y horario) dieron `resolved`, `needs_review` y `resolved`, igual que sus casos públicos equivalentes (004, 010 y 007). Las tres respuestas quedaron registradas en `data/respuestas_enviadas.json`; la derivada se respondió con el aviso de revisión, sin el motivo interno. | Coincide. Al volver a ejecutar no se respondieron de nuevo. |

## Comprobaciones técnicas

| Comprobación | Cómo se verificó | Resultado |
|---|---|---|
| Suite automática | `python3 -m unittest`: 76 pruebas sobre selector, validador, estado, procesador y correo, con servicios simulados | 76 OK |
| Estado corrupto | Se escribió `{roto` en el estado y se ejecutó el procesador (también `test_estado_corrupto_no_se_sobrescribe`) | Exit 2, mensaje visible, el archivo quedó sin modificar |
| Consultas finalizadas | Segunda ejecución sobre el mismo estado (también `test_no_reprocesa_finalizadas`) | No se reenvían `resolved` ni `needs_review` |
| Error técnico y reintento | Ejecución real en la que Gemini devolvió 429 por exceder 15 pedidos por minuto, y `test_error_tecnico_se_registra_y_se_reintenta` | La consulta quedó en `error` (HTTP 502 desde n8n) y se resolvió en la ejecución siguiente |
| Un solo intento por ejecución | `test_un_solo_intento_por_ejecucion` | No hay reintentos dentro del mismo ciclo (decisión D8) |
| Respuesta fuera de contrato | `test_respuesta_fuera_de_contrato_es_error` y 20 pruebas del validador | Se registra como `error`, no se guarda la respuesta inválida |
| Correos | Pruebas de `mail_parser`, `mail_client` y `mail_sender` | No se responde dos veces, se saltean respuestas automáticas y un envío fallido queda pendiente |

## Comparación de una mejora

### Diagnóstico

Con el prompt inicial, los doce estados fueron correctos, pero algunas respuestas estaban incompletas:

- **007:** no aclaraba que tampoco se requieren conocimientos previos de programación.
- **008:** omitía que la constancia no equivale a un título universitario ni a una certificación internacional.
- **011:** el motivo mencionaba solo la falta de fechas para enero, no la falta de información sobre cursos presenciales.

### Cambio evaluado

Se reescribió el prompt de Gemini para que separe la consulta en partes, busque en todas las secciones de la base y ponga en la respuesta todos los datos pertinentes (requisitos, condiciones, plazos y límites). Solo cambió el prompt: el modelo, la temperatura, la base y las consultas fueron los mismos.

### Resultados

| Versión del prompt | Estados correctos | Observaciones | Evidencia |
|---|---:|---|---|
| Inicial | 12/12 | Respuestas incompletas en 007 y 008; motivo incompleto en 011 | [resultados](evidencias/resultados_prompt_inicial.json) |
| v2 | 10/12 | **Regresión:** 010 y 011 pasaron a `resolved`. El modelo tomó "no hay información publicada" como una respuesta válida y contestó parcialmente. | [resultados](evidencias/resultados_prompt_v2.json) |
| v3 | 12/12 en dos corridas | Respuestas completas en 007 y 008; el motivo de 011 cubre fechas y modalidad | [corrida 1](evidencias/resultados_prompt_v3_corrida1.json), [corrida 2](evidencias/resultados_prompt_v3_corrida2.json) |

### Decisión

Se conservó v3. Para corregir la regresión de v2 se agregó una regla explícita: frases como "no hay información publicada" o "no hay nada confirmado" no son respuestas, y si alguna parte de la consulta queda en esa situación, toda la consulta se deriva a `needs_review`. Se ejecutó v3 dos veces para comprobar que el resultado se mantuviera estable.

## Limitaciones

- Las pruebas automáticas verifican el código Python con datos controlados y servicios simulados, no la disponibilidad de n8n, Gemini o Gmail.
- La validación del JSON comprueba la estructura y la coherencia de los campos, pero no la veracidad de cada afirmación ni que se hayan respondido todas las partes de una consulta. Eso se revisó a mano, caso por caso.
- Los resultados de Gemini pueden variar entre ejecuciones con la misma configuración. Por ejemplo, en la 009 cambiaron las fuentes declaradas entre las dos corridas de v3, aunque el estado y el motivo fueron correctos.
- El plan gratuito de Gemini admite 15 pedidos por minuto. Al superarlo, la consulta queda en `error` y se reintenta en la ejecución siguiente.
- El registro de respuestas enviadas evita duplicados en condiciones normales, pero no garantiza un envío único si el proceso se interrumpe entre el envío del correo y su registro.
- La prueba con correos reales se hizo con tres mensajes y una sola cuenta de prueba autorizada (`responder_solo_a`), no con tráfico real de usuarios.
