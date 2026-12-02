# Diseño de la solución

> Estado: borrador para revisar en equipo. Todavía no hay nada implementado. Las decisiones D1–D9 son propuestas hasta que el equipo las confirme en la [bitácora](bitacora.md).

## Problema y alcance

Centro Horizonte (institución ficticia) recibe consultas de texto. El prototipo las clasifica y las responde solo con datos de `knowledge/knowledge_base.md`. Si no puede hacerlo, las deriva a una persona con un motivo.

**Incluye:**

- Leer los `.txt` de `inbox/`.
- Clasificar y responder citando fuentes, o derivar.
- Guardar los resultados en JSON, sin reprocesar las consultas finalizadas.
- Volver a intentar los fallos técnicos en una ejecución posterior.

**No incluye:**

- Enviar respuestas a las personas ni gestionar inscripciones.
- Usar información externa o conocimiento general del modelo.
- Mantener conversaciones o pedir aclaraciones: una consulta ambigua se deriva.
- Resolver las derivaciones: el sistema solo las registra.

## Recorrido de una consulta

```mermaid
flowchart TD
    A[Python: cargar configuración y estado] --> B{¿El estado existente es válido?}
    B -- No --> X[Mostrar el error y terminar<br/>sin modificar el archivo]
    B -- "Sí, o aún no existe" --> C[Tomar el siguiente .txt de inbox/<br/>id = nombre sin extensión]
    C --> D{¿Ya está en resolved<br/>o needs_review?}
    D -- Sí --> O[Omitir]
    D -- "No: es nueva o está en error" --> E[Python: leer la pregunta]
    E -- "Ilegible o vacía" --> R
    E -- Correcta --> F[Python: enviar id y question a n8n]
    F --> G[n8n: leer knowledge_base.md<br/>y armar el prompt]
    G --> H[Gemini: clasificar, y responder o derivar<br/>con un JSON estructurado]
    H --> I[n8n: agregar el id original<br/>y responder al Webhook]
    I --> J{Python: ¿cumple el contrato?}
    J -- Sí --> K[Registrar resolved o needs_review]
    J -- No --> R[Python: registrar error<br/>con id y motivo]
    F -. "Fallo de conexión, timeout o HTTP" .-> R
    G -. Fallo del workflow .-> R
    H -. "Fallo de Gemini, cuota o formato" .-> R
    K --> S[Python: guardar data/state.json]
    R --> S
    S --> T{¿Quedan archivos?}
    O --> T
    T -- Sí --> C
    T -- No --> Z[Mostrar un resumen y terminar]
```

Las líneas punteadas son fallos técnicos. Si el fallo ocurre en n8n o en Gemini, el workflow debe devolver un error HTTP. Quien registra el `error` es siempre Python.

### Ejemplo: `consulta_007`

1. Python lee `inbox/consulta_007.txt`, obtiene el id `consulta_007` y comprueba que no esté finalizada.
2. Envía `{"id": "consulta_007", "question": "¿Piden experiencia para Programación Inicial y cuál es su horario?"}`.
3. n8n lee la base completa y le pasa a Gemini la pregunta, la documentación y la política.
4. Gemini encuentra respaldo para las dos partes en `cursos`, `inscripciones` y `calendario`, y propone `resolved`.
5. n8n agrega el id recibido y devuelve los seis campos.
6. Python valida la respuesta y la guarda en `data/state.json`. En la próxima ejecución omite esta consulta.

### Responsabilidades

| Componente | Se encarga de | No se encarga de |
|---|---|---|
| **Python** (`processor.py`) | Leer los archivos y obtener el id. Decidir qué procesar según el estado. Llamar al Webhook con `call_n8n`. Validar el contrato. Registrar `error`. Guardar el estado. | Interpretar preguntas, redactar respuestas o convertir un fallo técnico en `needs_review`. |
| **n8n** (`workflow.json`) | Recibir la consulta. Leer `/files/knowledge/knowledge_base.md`. Armar el prompt y llamar a Gemini con su credencial. Devolver los seis campos con el id original, o un error HTTP si algo falla. | Guardar el estado, decidir reprocesamientos o inventar una respuesta cuando falla un nodo. |
| **Gemini** (`gemini-3.5-flash-lite`) | Interpretar todas las partes de la pregunta. Proponer `category`, `status`, `answer`, `reason` y `sources` según la base y la política. | Generar el id, usar conocimiento externo, leer o guardar archivos, o devolver el estado `error`. |

La validación de Python comprueba el **formato** de la respuesta, pero no que sea **verdadera**. Una cita puede ser válida y no respaldar lo que se afirma. Eso se revisa a mano en las pruebas, comparando cada respuesta con la base.

## Política de estados

`resolved` y `needs_review` son decisiones funcionales que propone Gemini. `error` es un fallo técnico que registra Python.

| Situación | Estado | Contenido | Próxima ejecución |
|---|---|---|---|
| Todo se puede responder | `resolved` | `answer` con texto, `reason: null`, al menos una fuente que respalde la respuesta | Se omite |
| Ambigua o sin información suficiente | `needs_review` | `answer: null`, `reason` concreto, fuentes que justifiquen la derivación | Se omite |
| Varias partes y alguna no se puede responder | `needs_review` para **toda** la consulta | `answer: null`, `reason` que indica qué parte requiere revisión, fuentes que lo justifiquen | Se omite |
| Fallo técnico | `error` | id y motivo útil; los demás resultados se conservan | Se reintenta |

### 1. La documentación permite responder

Una consulta es `resolved` solo si **todas** sus partes tienen respuesta explícita y la base no reserva la gestión a una persona.

- **Ejemplo (`consulta_004`):** "¿Programación Inicial tiene costo?" → "No, es gratuito", fuente `cursos`.
- **Una negación explícita también resuelve**, si el tema está dentro del alcance. Si preguntan si la constancia equivale a un título universitario, la respuesta es que no (`certificaciones`).
- **No se agregan datos.** En `consulta_003`, la base solo menciona tener al menos 16 años, informar un correo y completar los datos del formulario. No detalla los demás campos, así que no se puede agregar, por ejemplo, la cédula.

### 2. La consulta es ambigua o falta información

Se deriva sin adivinar, y `reason` explica qué falta.

- **Ambigua (`consulta_012`):** "¿Cuánto dura el curso?" no aclara cuál, y las duraciones son de 8, 6 y 4 semanas. Fuente: `cursos`.
- **Sin información (`consulta_011`):** la base no publica información sobre cursos presenciales en verano ni fechas de inicio para enero de 2027. Eso **no confirma que no vaya a haber cursos**, así que no se puede responder "no". Fuentes: `cursos` y `calendario`.
- **Reservada a una persona:** por ejemplo, un convenio empresarial. Se deriva aunque la base mencione el tema. Fuente: `institucion`.
- **Fuera de alcance:** se usa `fuera_de_alcance` y `needs_review`. `sources` puede quedar vacía si el tema no tiene relación con la base. Si la base excluye el tema, como los servicios bancarios, se deriva igual y se cita `institucion`.

### 3. La consulta tiene varias preguntas

Se evalúa cada parte. Si una requiere revisión, se deriva el conjunto y `answer` queda en `null`: no se responde una parte sola.

| Consulta | Parte con respaldo | Parte que requiere revisión | Resultado |
|---|---|---|---|
| `consulta_009` | Con 17 años cumple la edad mínima de 16. Eso no garantiza un lugar, y debe inscribirse en el período anunciado. | Cursos presenciales en enero de 2027 | `needs_review` |
| `consulta_010` | La inscripción se hace con el formulario electrónico, en el período anunciado. | No hay información publicada sobre cuotas, y la consulta no dice para qué curso es. | `needs_review` |
| `consulta_007` y `consulta_008` | Todas las partes | Ninguna | `resolved` |

Ejemplo propuesto para `consulta_010`:

```json
{
  "id": "consulta_010",
  "category": "inscripciones",
  "status": "needs_review",
  "answer": null,
  "reason": "La forma de inscripción está documentada, pero no hay información publicada sobre pagos en cuotas. Se deriva la consulta completa.",
  "sources": ["inscripciones"]
}
```

### 4. Ocurre un fallo técnico

Son fallos técnicos, por ejemplo: n8n apagado, timeout, respuesta HTTP de error, cuota de Gemini agotada, JSON inválido, respuesta que no cumple el contrato, o archivo `.txt` ilegible o vacío.

1. Python registra `error` con el id y un motivo útil, sin claves ni secretos.
2. Guarda el estado sin perder los resultados anteriores y sigue con el próximo archivo.
3. No reintenta en la misma ejecución. La consulta se intenta **una vez** en cada ejecución posterior hasta obtener un resultado válido.

Un fallo técnico **nunca** se guarda como `needs_review`: quedaría finalizado y no se volvería a intentar.

**Caso especial: `state.json` está corrupto.** No se puede registrar el error en ese archivo sin sobrescribirlo. Python muestra el problema, termina con un código distinto de cero y no envía consultas ni modifica el archivo. Si el archivo no existe, es la primera ejecución y se empieza con un diccionario vacío.

## Análisis previo de las consultas

Resultados esperados **antes de ejecutar el sistema**, obtenidos al comparar cada consulta con la base. El equipo debe revisarlos y pasarlos a `docs/pruebas.md` antes de la primera ejecución. En las consultas con varios temas puede haber otra categoría principal razonable.

| Consulta | Categoría propuesta | Estado | Fuentes esperadas | Fundamento |
|---|---|---|---|---|
| 001 | `cursos` | `resolved` | `cursos` | No requiere conocimientos previos de programación. |
| 002 | `horarios` | `resolved` | `calendario` | Martes y jueves de 19:00 a 21:00, hora de Uruguay, desde el 9 de marzo. |
| 003 | `inscripciones` | `resolved` | `inscripciones` | Correo y datos solicitados en el formulario; requisito: al menos 16 años. Sin inventar campos. |
| 004 | `cursos` | `resolved` | `cursos` | Es gratuito. |
| 005 | `certificaciones` | `resolved` | `certificaciones` | Completar al menos el 80 % de las actividades obligatorias **y** entregar el proyecto final. |
| 006 | `institucion` | `resolved` | `institucion` | Solo por correo, a consultas@centrohorizonte.example. |
| 007 | `cursos` | `resolved` | `cursos`, `inscripciones`, `calendario` | No se piden conocimientos previos de programación ni experiencia laboral. El horario está publicado. |
| 008 | `cursos` | `resolved` | `cursos`, `certificaciones` | Es gratuito. La constancia digital tiene condiciones y no equivale a un título universitario. |
| 009 | `cursos` | `needs_review` | `inscripciones`, `cursos`, `calendario` | No se puede confirmar ni descartar la oferta presencial. |
| 010 | `inscripciones` | `needs_review` | `inscripciones` | No hay información publicada sobre cuotas. |
| 011 | `cursos` | `needs_review` | `cursos`, `calendario` | Falta de información no significa que no vaya a haber cursos. |
| 012 | `cursos` | `needs_review` | `cursos` | No indica el curso. |

**Puntos a revisar:**

- **`consulta_007`:** "experiencia" puede referirse a programación o a trabajo. La base descarta ambas, así que se puede resolver si la respuesta aclara las dos.
- **`consulta_010`:** Programación Inicial es gratuito, pero la consulta no menciona ese curso. No se puede suponer que se refiere a él.
- **Casos sin cubrir:** ninguna de las doce trata un tema reservado a una persona, uno fuera de alcance o una negación explícita sobre un título universitario o una certificación internacional. Son buenas opciones para las tres pruebas adicionales.

## Decisiones

| # | Tema | Propuesta y motivo | Alternativa considerada |
|---|---|---|---|
| D1 | Estado | Usar un diccionario indexado por id. Permite encontrar una consulta directamente y evita duplicados. | Una lista: habría que recorrerla y podría repetir ids. |
| D2 | Persistencia | Guardar después de cada consulta. Si el programa se interrumpe, se conserva lo ya guardado. | Guardar al final: una interrupción perdería todos los resultados de la ejecución. |
| D3 | Escritura | Escribir un archivo temporal en `data/` y reemplazar `state.json` con `os.replace`. Reduce el riesgo de dejar el JSON a medio escribir. | Escribir directamente en `state.json`: una interrupción podría corromperlo. |
| D4 | Clasificación | Pedir clasificación y respuesta en una sola llamada a Gemini. Es más simple y consume menos cuota. | Una llamada para clasificar y otra para responder: más consumo y más puntos de fallo. |
| D5 | Fundamentación | Enviar la base completa en el prompt. Es breve (unos 3 KB) y así no se omiten secciones en consultas con varios temas. | RAG: agrega complejidad, podría omitir una sección necesaria y no suma puntos. |
| D6 | Identificador | n8n copia el id recibido y Python comprueba que coincida. Así no depende del modelo. | Pedirle el id a Gemini: podría modificarlo. |
| D7 | Contrato | Pedirle a Gemini una salida estructurada y validarla en Python: seis campos, valores permitidos, nulos según el estado, y fuentes válidas sin duplicados. Como regla propia, `fuera_de_alcance` con `resolved` se rechaza por contradecir la política. | Confiar en el modelo: podría guardarse un resultado inválido como finalizado. |
| D8 | Errores | Hacer un intento por consulta en cada ejecución, sin reintentos automáticos en n8n ni en Python. Evita ciclos y es fácil de comprobar. | Reintentos limitados en n8n: podrían superar fallos breves, pero usan más cuota y deben entrar en su límite de 60 s. Se pueden evaluar como mejora. |
| D9 | Consulta como dato | Separar en el prompt la pregunta de las instrucciones, e indicar que no se sigan órdenes incluidas en ella. Reduce el riesgo de que alteren la política, pero no lo elimina. | Unir todo sin separación: sería más fácil confundir la consulta con instrucciones. |

**Tiempos de espera:** n8n limita cada ejecución a 60 s y `call_n8n` espera 90 s. Conviene mantener ese orden para que Python no deje de esperar mientras n8n sigue trabajando.

**Configuración:** `call_n8n` no convierte en `WebhookError` todos los problemas de una URL mal escrita; por ejemplo, si falta `http://`. Python debe validar la configuración al inicio y detenerse antes de procesar consultas.

**Seguridad:** la clave de Gemini se guarda solo como credencial de n8n. No debe aparecer en el código, el prompt, los registros ni las capturas. También hay que revisar `workflow.json` antes de subirlo.

**Evidencias:** `.gitignore` excluye `data/*.json`, por lo que `state.json` no se sube al repositorio. Los resultados relevantes deben registrarse en `docs/pruebas.md`.

## Organización del trabajo

Las responsabilidades, la revisión entre pares y los acuerdos están en la [bitácora](bitacora.md#integrantes-y-acuerdos). Cada área tiene una persona responsable y otra que la revisa, pero todo el equipo debe poder explicar la solución completa.
