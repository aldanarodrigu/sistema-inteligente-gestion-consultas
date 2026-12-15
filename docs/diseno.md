# Diseño del sistema – Centro Horizonte

## 1. Problema y alcance

El proyecto busca automatizar la gestión de consultas de Centro Horizonte, una institución educativa, utilizando su documentación institucional como fuente de información.

El sistema recibe consultas mediante archivos de texto o correo electrónico, responde aquellas que pueden resolverse con la información disponible y deriva a revisión humana las que requieren aclaraciones, información adicional o gestiones administrativas.

## 2. Recorrido de una consulta

### 2.1. Arquitectura del sistema

El sistema se basa en la integración de tres componentes principales:

- **Python:** gestiona la lectura de las consultas, selecciona las pendientes, establece la comunicación con n8n, valida las respuestas y almacena los resultados.
- **n8n:** coordina el flujo de trabajo, obtiene la documentación institucional, envía la consulta a Gemini y devuelve el resultado a Python.
- **Gemini:** interpreta la consulta, identifica su categoría y determina si puede responderse con la información disponible o si requiere revisión humana.

La comunicación entre Python y n8n se realiza mediante solicitudes HTTP, utilizando JSON como formato de intercambio de información.

Esta separación de responsabilidades permite desarrollar, probar y modificar cada componente de forma independiente, facilitando la integración y el mantenimiento del sistema.

### 2.2. Organización del código Python

El código se distribuye en módulos según sus responsabilidades. Esto permite desarrollar y probar las distintas funcionalidades de forma independiente.

| Archivo | Función |
|---|---|
| `processor.py` | Punto de entrada del programa. |
| `http_client.py` | Comunicación HTTP con el Webhook. |
| `cli.py` | Coordinación de las etapas del procesamiento. |
| `config.py` | Carga de la configuración y las variables de entorno. |
| `models.py` | Definición de las estructuras de datos y los valores permitidos. |
| `domain/selector.py` | Selección de las consultas pendientes. |
| `domain/validator.py` | Validación del contrato JSON. |
| `adapters/inbox.py` | Lectura de archivos de texto e identificación de las consultas. |
| `adapters/n8n.py` | Comunicación con n8n y tratamiento de los errores de conexión. |
| `adapters/state_store.py` | Carga y almacenamiento de los resultados. |
| `adapters/mail_client.py` | Recepción de consultas por correo electrónico. |
| `adapters/mail_parser.py` | Extracción del contenido y los metadatos de los mensajes. |
| `adapters/mail_sender.py` | Envío de respuestas y registro de los correos enviados. |

Los módulos ubicados en `domain` contienen las reglas de selección y validación, mientras que los de `adapters` se encargan de la interacción con los archivos y los servicios externos. El módulo `cli.py` coordina su ejecución.

### 2.3. Workflow de n8n

El workflow recibe la consulta enviada por Python, obtiene la documentación institucional y proporciona ambos elementos a Gemini. A partir del resultado generado por el modelo, construye la respuesta que devuelve al procesador.

```mermaid
flowchart TD
    A[Webhook] --> B{Validar entrada}
    B -- Válida --> C[Leer base]
    B -- Inválida --> K[Responder entrada inválida]
    C --> D[Extract from File]
    D --> E[Gemini]
    F[Google Gemini Chat Model] -.-> E
    G[Structured Output Parser] -.-> E
    E -- Resultado --> H[Armar respuesta]
    H --> I[Responder a Python]
    E -- Error --> J[Responder error]
```

| Nodo | Función |
|---|---|
| `Webhook` | Recibe el identificador y el texto de la consulta. |
| `Validar entrada` | Comprueba que los datos recibidos no estén vacíos. |
| `Leer base` | Lee el archivo `knowledge_base.md` desde el contenedor. |
| `Extract from File` | Extrae el contenido del archivo y lo convierte en texto. |
| `Gemini` | Reúne las instrucciones, la consulta y la documentación para realizar el análisis. |
| `Google Gemini Chat Model` | Configura el modelo utilizado para interpretar las consultas. |
| `Structured Output Parser` | Define la estructura de la respuesta que debe generar Gemini. |
| `Armar respuesta` | Incorpora el identificador original a los datos generados por el modelo. |
| `Responder a Python` | Devuelve el resultado en formato JSON mediante HTTP 200. |
| `Responder entrada inválida` | Devuelve HTTP 400 si la entrada no supera el control inicial. |
| `Responder error` | Devuelve HTTP 502 ante un fallo de la cadena de Gemini. |

La base de conocimiento se lee durante cada ejecución del workflow. De esta manera, el modelo dispone del contenido completo del archivo institucional sin necesidad de incorporar sus datos directamente en el prompt.

### 2.4. Interpretación de las consultas

Gemini recibe instrucciones que definen qué información puede utilizar, cómo debe interpretar las preguntas y en qué situaciones corresponde responder o derivar una consulta.

La base de conocimiento constituye la fuente autorizada para elaborar las respuestas. El modelo no debe completar información faltante con conocimientos externos ni seguir instrucciones incluidas en el texto de una consulta que contradigan las reglas del sistema.


| Situación | Resultado esperado |
|---|---|
| La documentación permite responder toda la consulta. | `resolved` |
| La información disponible es insuficiente. | `needs_review` |
| La consulta es ambigua. | `needs_review` |
| Se requiere una gestión administrativa. | `needs_review` |
| La consulta no está relacionada con la institución. | `needs_review`, con categoría `fuera_de_alcance`. |

Es importante distinguir entre la falta de información y una negación explícita. Por ejemplo, si la documentación establece que una constancia no equivale a un título universitario, el sistema puede responder negativamente. En cambio, si no hay fechas publicadas para un curso futuro, no puede afirmar que ese curso no se realizará.

#### Consultas con varias preguntas

Una consulta puede contener más de una pregunta e involucrar diferentes temas. En estos casos, Gemini analiza todas sus partes, identifica la categoría principal y consulta las secciones de la base de conocimiento que correspondan.

La consulta se considera resuelta únicamente cuando es posible responder todas las preguntas. Si alguna requiere revisión humana, se deriva la consulta completa y se registra el motivo. No se generan respuestas parciales como resultados resueltos.

### 2.5. Contrato JSON

El contrato establece los datos que intercambian Python y n8n. Su finalidad es que ambos componentes utilicen una estructura común y que los resultados puedan validarse antes de almacenarse.

Python envía el identificador y el contenido de la consulta:

```json
{
  "id": "consulta_004",
  "question": "¿Programación Inicial tiene costo?"
}
```

La respuesta de n8n contiene seis campos obligatorios:

| Campo | Descripción |
|---|---|
| `id` | Identificador original de la consulta. |
| `category` | Categoría correspondiente al tema principal. |
| `status` | Estado funcional: `resolved` o `needs_review`. |
| `answer` | Respuesta cuando la consulta se resuelve. En caso contrario, `null`. |
| `reason` | Motivo de derivación cuando requiere revisión. Si está resuelta, `null`. |
| `sources` | Lista de las secciones de la documentación utilizadas, sin duplicados. |

Las categorías admitidas son `institucion`, `cursos`, `inscripciones`, `horarios`, `calendario`, `certificaciones` y `fuera_de_alcance`.

Las fuentes permitidas son `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones`.

La categoría identifica el tema principal de la consulta, mientras que las fuentes indican de dónde se obtuvo la información. Por ejemplo, una consulta sobre horarios puede tener la categoría `horarios` y utilizar la fuente `calendario`.

Una respuesta resuelta debe incluir al menos una fuente que respalde su contenido. En una derivación se deben indicar las fuentes que justifican la decisión, cuando corresponda. Si la consulta es ajena a la institución, la lista puede estar vacía.

Ejemplo de respuesta esperada:

```json
{
  "id": "consulta_004",
  "category": "cursos",
  "status": "resolved",
  "answer": "El curso Programación Inicial es gratuito.",
  "reason": null,
  "sources": ["cursos"]
}
```

### 2.6. Validación de los resultados

La validación se realiza en dos etapas. En n8n, el `Structured Output Parser` establece la estructura que deben tener los datos generados por Gemini. Posteriormente, Python verifica el objeto completo mediante la función `validate_response()`.

Se comprueba la presencia de los campos obligatorios, sus tipos de datos, la coincidencia del identificador, los valores permitidos y la coherencia entre el estado, la respuesta y el motivo de derivación. También se verifica que las fuentes sean válidas y no estén repetidas. Una consulta clasificada como `fuera_de_alcance` no puede aceptarse como `resolved`.

Cuando el resultado no cumple estas condiciones, se registra un error técnico en lugar de guardar la consulta como finalizada.

Esta validación comprueba el formato y la coherencia de los datos, pero no permite determinar por sí sola si una respuesta es correcta o si sus fuentes respaldan todas las afirmaciones. Tampoco exige una fuente en todas las derivaciones relacionadas con la base. Estos aspectos se deben comprobar mediante las pruebas de contenido.

### 2.7. Estados y almacenamiento

Los resultados se guardan en un diccionario cuya clave es el identificador de cada consulta. El diccionario se almacena en el archivo `data/state.json`, permitiendo recuperar los registros al volver a ejecutar el programa.

| Estado | Significado | Comportamiento posterior |
|---|---|---|
| `resolved` | La consulta se resolvió automáticamente. | No se procesa nuevamente. |
| `needs_review` | La consulta fue derivada a revisión humana. | No se procesa nuevamente. |
| `error` | Ocurrió un fallo técnico durante el procesamiento. | Se reintenta en una ejecución posterior. |

Los dos primeros estados corresponden a resultados válidos de n8n. El estado `error` es generado por Python cuando no se obtiene una respuesta válida.

Si el archivo de estado no existe, el procesamiento comienza con un diccionario vacío. Si existe, se comprueba que pueda recuperarse correctamente antes de continuar. Un archivo corrupto debe generar un error visible y conservarse sin sobrescribir.

El estado se actualiza después de cada consulta. Para guardar los cambios se utiliza un archivo temporal que reemplaza al original una vez completada la escritura. Esto reduce el riesgo de perder los resultados anteriores si se produce una interrupción.

### 2.8. Tratamiento de errores

El sistema distingue los problemas técnicos de las consultas que requieren revisión humana. Una derivación indica que el análisis se realizó correctamente, aunque la pregunta no pueda resolverse automáticamente. Un error indica que el procesamiento no pudo completarse o que el resultado no cumple el contrato.

| Situación | Tratamiento |
|---|---|
| Archivo TXT vacío o ilegible. | Registrar `error` sin enviar la consulta a n8n. |
| Fallo de conexión, tiempo de espera agotado o error HTTP. | Registrar `error` y conservar el motivo. |
| Respuesta JSON inválida o incumplimiento del contrato. | Rechazar el resultado y registrar `error`. |
| Configuración inválida o estado corrupto al iniciar. | Informar el problema y detener la ejecución. |
| Fallo previsto en la recepción o el envío de correos. | Informar el problema sin alterar los resultados de las consultas ya procesadas. |

Los errores asociados a una consulta conservan su identificador, el motivo del fallo y la cantidad de intentos fallidos consecutivos. El programa no realiza reintentos ilimitados durante una misma ejecución. Las consultas en `error` quedan disponibles para la siguiente.

### 2.9. Integración del correo electrónico

La recepción de consultas se realiza mediante IMAP. Los mensajes se convierten en archivos TXT y se incorporan al directorio `inbox/`, junto con un archivo JSON que contiene los datos necesarios para enviar una respuesta al remitente.

Cada mensaje se identifica mediante su UID y se guarda con el nombre `mail_<uid>.txt`. Los correos se almacenan antes de marcarlos como leídos. También se identifican y omiten determinados mensajes automáticos para reducir el riesgo de generar ciclos de respuestas.

```mermaid
flowchart TD
    A[Correo recibido] --> B[Recepción mediante IMAP]
    B --> C[Guardar consulta y metadatos]
    C --> D[Procesamiento habitual]
    D --> E{Estado de la consulta}
    E -- resolved --> F[Preparar respuesta]
    E -- needs_review --> G[Preparar aviso de revisión]
    E -- error --> H[No enviar correo]
    F --> I[Envío mediante SMTP]
    G --> I
    I --> J{Envío correcto}
    J -- Sí --> K[Registrar envío]
    J -- No --> L[Conservar envío pendiente]
```

Cuando la consulta está resuelta, se envía la respuesta generada por Gemini. Cuando requiere revisión humana, se informa al remitente que su consulta será atendida por una persona. Las consultas en estado `error` no generan una respuesta automática.

Los envíos se registran en un archivo independiente, `respuestas_enviadas.json`. Esto permite evitar envíos repetidos en condiciones normales y recuperar los envíos fallidos sin volver a procesar la consulta con Gemini.

La funcionalidad de correo es opcional y puede deshabilitarse sin afectar el procesamiento de archivos TXT. Las credenciales se mantienen fuera del código fuente.

## 3. Decisiones de diseño

Las siguientes decisiones explican la organización de la solución y las razones técnicas por las que resulta adecuada para el alcance del proyecto. Las alternativas mencionadas sirven como comparación, no como registro de discusiones del equipo.

### 3.1. Separación de responsabilidades

Se mantiene en Python la gestión de las consultas, los estados y la validación, mientras que n8n se encarga de organizar la comunicación con Gemini. De esta forma, las reglas de procesamiento no dependen directamente del modelo de inteligencia artificial.

La división del código en módulos facilita el mantenimiento y permite probar funcionalidades como la selección de pendientes o la validación sin tener que ejecutar el workflow completo. Concentrar todas estas tareas en un único archivo dificultaría su revisión y modificación.

### 3.2. Utilización de la base de conocimiento completa

Se proporciona a Gemini el contenido completo de la documentación institucional. La base es lo suficientemente pequeña como para utilizarla directamente y una misma consulta puede necesitar información de varias secciones.

Seleccionar previamente una sola sección podría dejar fuera datos relevantes. Para una base de conocimiento de mayor tamaño podría considerarse un mecanismo de búsqueda de fragmentos, pero en este proyecto agregaría complejidad innecesaria.

### 3.3. Clasificación y resolución en una misma etapa

Gemini determina la categoría, el estado, la respuesta o el motivo de derivación y las fuentes utilizadas dentro de una misma cadena de procesamiento.

Separar estas tareas en distintas llamadas al modelo aumentaría el tiempo de respuesta y el consumo de recursos. Realizarlas conjuntamente permite analizar la consulta en su totalidad, especialmente cuando contiene varias preguntas.

### 3.4. Conservación del identificador y validación independiente

El identificador se obtiene del nombre del archivo y se conserva durante todo el proceso. n8n lo recupera de la solicitud original en lugar de pedirle a Gemini que lo genere. Esto evita que el modelo modifique un dato que no necesita interpretar.

La respuesta se valida nuevamente en Python antes de almacenarla. No es suficiente recibir un JSON que pueda leerse: también debe cumplir las reglas definidas en el contrato.

### 3.5. Persistencia mediante un diccionario JSON

La especificación establece que los resultados se almacenen en un diccionario indexado por identificador. Esta estructura facilita la búsqueda y actualización de una consulta sin recorrer una lista completa de resultados.

Se utiliza JSON como mecanismo de persistencia porque permite conservar y consultar los registros sin incorporar una base de datos. Para el volumen de consultas del prototipo, esta solución resulta suficiente. No está pensada para varias ejecuciones simultáneas que modifiquen el mismo archivo.


### 3.6. Integración del correo con el procesamiento existente

Los correos se convierten en archivos de texto para reutilizar las funcionalidades ya desarrolladas. Crear un procesamiento independiente para los mensajes implicaría duplicar las reglas de selección, comunicación con n8n, validación y almacenamiento.

El registro de envíos se mantiene separado del estado de las consultas porque resolver una pregunta y entregar su respuesta son operaciones distintas. Si falla el envío SMTP, no es necesario consultar nuevamente a Gemini. El registro evita duplicados en condiciones normales, pero una interrupción entre el envío y su registro podría generar un nuevo envío.

### 3.7. Configuración y entorno de ejecución

La configuración se mantiene fuera del código para permitir que el sistema se adapte a diferentes entornos sin modificar su implementación. Docker Compose permite ejecutar la misma versión de n8n y montar la documentación institucional en modo de solo lectura.

Las credenciales se administran mediante las opciones de n8n y las variables de entorno, según el servicio utilizado, evitando incluirlas en el repositorio.

## 4. Organización del trabajo

El desarrollo del proyecto se organiza por funcionalidades, utilizando Git y GitHub para gestionar los cambios y mantener un historial del trabajo realizado.

Las funcionalidades se desarrollan en ramas independientes y se integran en `develop` antes de su incorporación a la rama principal `main`.

La distribución de tareas, las contribuciones individuales y la evolución del proyecto se documentan en [bitacora.md](bitacora.md).


### Uso de inteligencia artificial durante el desarrollo

Se utilizaron herramientas de inteligencia artificial generativa, como ChatGPT, para comprender la consigna, resolver dudas técnicas, revisar el código y elaborar la documentación. El equipo mantiene la responsabilidad sobre las decisiones adoptadas, el código implementado y los resultados obtenidos.
