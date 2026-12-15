# Sistema Inteligente de Gestión de Consultas – Centro Horizonte

El proyecto consiste en el desarrollo de un sistema inteligente para automatizar la gestión de consultas de una institución educativa ficticia denominada Centro Horizonte, mediante la integración de Python, n8n y Gemini.

El sistema permite analizar consultas, generar respuestas fundamentadas en la documentación institucional y derivar a revisión humana aquellas que no pueden resolverse automáticamente.

## Integrantes del equipo

- Aldana Rodríguez.
- Valentina Martínez.
- Bruno Castro.

## Presentación

La presentación utilizada en la defensa del proyecto está disponible en [Canva](https://canva.link/ewd2uyhsf9tuf6o).

## Funcionalidades del sistema

- Lectura y procesamiento de consultas almacenadas en archivos de texto.
- Clasificación automática según la temática de la consulta.
- Generación de respuestas fundamentadas en la documentación institucional.
- Procesamiento de consultas que contienen múltiples preguntas.
- Derivación a revisión humana cuando la información disponible resulta insuficiente o se requiere intervención de una persona.
- Validación de las respuestas mediante un contrato JSON.
- Almacenamiento persistente de los resultados.
- Prevención del reprocesamiento de consultas finalizadas.
- Detección de errores técnicos y recuperación en ejecuciones posteriores.

### Funcionalidades complementarias

- Recepción automática de consultas por correo electrónico mediante IMAP.
- Envío de respuestas mediante SMTP.
- Registro de los correos enviados para evitar envíos duplicados.
- Reintento de envíos fallidos.
- Posibilidad de ejecutar el sistema sin utilizar el servicio de correo electrónico.

## Arquitectura del sistema

El sistema se organiza en una arquitectura modular que separa las responsabilidades de procesamiento, automatización, inteligencia artificial y almacenamiento.

| Componente | Responsabilidad |
|---|---|
| Python | Coordina el procesamiento de las consultas, valida las respuestas y administra la persistencia de los resultados. |
| n8n | Gestiona el flujo de trabajo, obtiene la documentación institucional y establece la comunicación con Gemini. |
| Gemini | Interpreta las consultas y determina si pueden resolverse a partir de la información disponible. |
| Docker | Proporciona un entorno aislado y reproducible para la ejecución de n8n. |
| JSON | Permite el intercambio de información entre los componentes y el almacenamiento de los resultados. |
| IMAP y SMTP | Permiten la recepción de consultas y el envío de respuestas mediante correo electrónico. |

### Flujo general del sistema

```mermaid
flowchart TD
    A[Archivos TXT] --> C[Procesador Python]
    B[Correo electrónico - IMAP] --> C
    C --> D[Selección de consultas pendientes]
    D --> E[Webhook de n8n]
    E --> F[Lectura de la documentación institucional]
    F --> G[Gemini]
    G --> H[Respuesta JSON de n8n]
    H --> I[Validación en Python]
    I --> J[Almacenamiento de resultados]
    J --> K[Envío de respuestas - SMTP]
```

La comunicación entre Python y n8n se realiza mediante solicitudes HTTP, utilizando JSON como formato de intercambio de datos.

La separación de responsabilidades facilita el mantenimiento, las pruebas independientes de cada componente y la incorporación de nuevas funcionalidades.

El diseño detallado y la justificación de las decisiones técnicas se encuentran en [docs/diseno.md](docs/diseno.md).

## Estructura del repositorio

```text
sistema-inteligente-gestion-consultas/
├── processor.py
├── http_client.py
├── compose.yaml
├── config.example.json
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── inbox/
├── knowledge/
│   └── knowledge_base.md
├── data/
├── n8n/
│   └── workflow.json
├── src/
│   └── consultas/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── config.py
│       ├── models.py
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── selector.py
│       │   └── validator.py
│       └── adapters/
│           ├── __init__.py
│           ├── inbox.py
│           ├── n8n.py
│           ├── state_store.py
│           ├── mail_client.py
│           ├── mail_parser.py
│           └── mail_sender.py
├── tests/
├── docs/
│   ├── diseno.md
│   ├── bitacora.md
│   └── pruebas.md
└── presentacion/
    └── README.md
```


## Requisitos previos

Para ejecutar el proyecto es necesario contar con:

- Python 3.11 o superior.
- Docker con Docker Compose v2 o superior.
- Git.
- Una clave de acceso a Gemini API, disponible en [Google AI Studio](https://aistudio.google.com/apikey).
- Conexión a Internet para utilizar Gemini.

El proyecto utiliza n8n en su versión 2.46.5 y el modelo `gemini-3.5-flash-lite`.

Para utilizar las funcionalidades complementarias de correo electrónico, se requiere además una cuenta de correo compatible con IMAP y SMTP.

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/aldanarodrigu/sistema-inteligente-gestion-consultas.git
cd sistema-inteligente-gestion-consultas
```

### 2. Verificar las herramientas instaladas

```bash
python3 --version
docker --version
docker compose version
```

En Windows, se puede utilizar `python --version` para comprobar la versión de Python.

El procesador utiliza la biblioteca estándar de Python, por lo que no requiere instalar dependencias externas.

### 3. Iniciar n8n

Con Docker en funcionamiento, ejecutar desde la raíz del repositorio:

```bash
docker compose up -d --wait
```

Comprobar que el servicio esté funcionando:

```bash
docker compose ps
```

### 4. Verificar la versión de n8n

```bash
docker compose exec n8n n8n --version
```

La versión esperada es `2.46.5`.

### 5. Verificar el acceso a la base de conocimiento

```bash
docker compose exec n8n ls -l /files/knowledge/knowledge_base.md
```

La carpeta `knowledge/` se encuentra montada dentro del contenedor en modo de solo lectura.

### 6. Acceder a n8n

Ingresar desde el navegador a:

[http://localhost:5678](http://localhost:5678)

Si es la primera ejecución, será necesario crear una cuenta local de n8n.

## Configuración de n8n y Gemini

### 1. Importar el workflow

Desde la interfaz de n8n:

1. Crear un nuevo workflow.
2. Acceder al menú de opciones y seleccionar `Import from File`.
3. Seleccionar el archivo `n8n/workflow.json` incluido en el repositorio.
4. Guardar el workflow importado.

El archivo contiene los nodos, las conexiones, el prompt y la configuración necesaria para el procesamiento de las consultas.

### 2. Configurar la credencial de Gemini

1. Acceder a [Google AI Studio](https://aistudio.google.com/apikey).
2. Generar una clave API.
3. Abrir el nodo `Google Gemini Chat Model` dentro del workflow.
4. Crear una nueva credencial e ingresar la clave obtenida.
5. Seleccionar el modelo `gemini-3.5-flash-lite`.
6. Guardar la configuración.

La clave API debe almacenarse únicamente en las credenciales de n8n. No debe incluirse en el código fuente ni publicarse en el repositorio.

### 3. Publicar el workflow

Una vez configurada la credencial de Gemini, seleccionar `Publish` para habilitar el workflow y permitir que reciba solicitudes desde Python.

La URL de producción del Webhook es:

```text
http://localhost:5678/webhook/consultas
```

### 4. Comprobar el funcionamiento del workflow

Antes de ejecutar el procesador Python, se puede comprobar el funcionamiento del workflow enviando una consulta desde la terminal.

```bash
curl -X POST http://localhost:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id":"prueba_001","question":"¿Programación Inicial tiene costo?"}'
```

El resultado esperado es una respuesta JSON similar a la siguiente:

```json
{
  "id": "prueba_001",
  "category": "cursos",
  "status": "resolved",
  "answer": "El curso Programación Inicial es gratuito.",
  "reason": null,
  "sources": ["cursos"]
}
```

Esta prueba permite verificar la recepción de la consulta, el acceso a la documentación institucional, la comunicación con Gemini y la devolución de una respuesta conforme al contrato JSON.

## Configuración del procesador Python

El archivo `config.example.json` contiene una configuración de ejemplo del sistema. Para personalizarla, se debe crear una copia denominada `config.json` en la raíz del repositorio.

En macOS o Linux:

```bash
cp config.example.json config.json
```

En Windows (PowerShell):

```powershell
Copy-Item config.example.json config.json
```

Los parámetros principales para el procesamiento de consultas son:

```json
{
  "webhook_url": "http://127.0.0.1:5678/webhook/consultas",
  "inbox_dir": "inbox",
  "state_file": "data/state.json"
}
```

| Parámetro | Descripción |
|---|---|
| `webhook_url` | URL de producción del workflow de n8n. |
| `inbox_dir` | Directorio donde se encuentran los archivos de texto con las consultas. |
| `state_file` | Ruta del archivo JSON donde se almacenan los resultados del procesamiento. |
| `timeout` | Tiempo máximo de espera de una respuesta de n8n. Si no se especifica, se utilizan 90 segundos. |

Si el archivo `config.json` no existe, el sistema utiliza `config.example.json` como configuración alternativa.

El archivo `config.json` se encuentra excluido del control de versiones mediante `.gitignore`, lo que permite que cada integrante configure su entorno local sin modificar la configuración compartida del proyecto.

Los parámetros correspondientes al correo electrónico se detallan en el siguiente apartado.

## Configuración del correo electrónico

El sistema permite recibir consultas por correo electrónico mediante el protocolo IMAP y enviar las respuestas correspondientes mediante SMTP.

Esta funcionalidad es opcional y puede deshabilitarse sin afectar el procesamiento de las consultas almacenadas en archivos de texto.

### 1. Configurar las credenciales

Crear una copia del archivo `.env.example` con el nombre `.env` en la raíz del repositorio.

En macOS o Linux:

```bash
cp .env.example .env
```

En Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

Completar las siguientes variables:

```env
IMAP_USER=correo@example.com
IMAP_PASSWORD=contraseña_de_aplicacion
```

Las mismas credenciales se utilizan para la recepción y el envío de correos electrónicos.

El archivo `.env` está excluido del control de versiones mediante `.gitignore`, evitando la publicación de credenciales en GitHub.

### 2. Configurar los parámetros de correo

En el archivo `config.json`, incorporar los siguientes parámetros, correspondientes a una configuración de ejemplo para Gmail:

```json
{
  "imap_host": "imap.gmail.com",
  "imap_mailbox": "INBOX",
  "leer_solo_de": ["remitente@example.com"],
  "responder_correos": true,
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 465
}
```

Estos parámetros deben incorporarse junto con los definidos anteriormente para el procesador Python, dentro del mismo objeto JSON.

| Parámetro | Descripción |
|---|---|
| `imap_host` | Servidor de recepción de correos electrónicos. |
| `imap_mailbox` | Carpeta del correo que se desea consultar. |
| `leer_solo_de` | Lista de direcciones de las que se descargan los mensajes no leídos. Los mensajes de otros remitentes no se descargan y quedan sin leer en el servidor. Si se omite, se descargan los mensajes de cualquier remitente; una lista vacía no descarga ninguno. |
| `imap_desde` | Opcional. Fecha a partir de la cual se descargan los mensajes no leídos, en formato AAAA-MM-DD. Si se omite, no se filtra por fecha. |
| `responder_correos` | Habilita o deshabilita el envío automático de respuestas. |
| `smtp_host` | Servidor de envío de correos electrónicos. |
| `smtp_port` | Puerto utilizado para la conexión SMTP mediante SSL. |

### 3. Comportamiento de las respuestas automáticas

El contenido del correo enviado depende del estado de la consulta.

| Estado | Comportamiento |
|---|---|
| `resolved` | Se envía la respuesta generada por Gemini. |
| `needs_review` | Se informa al remitente que su consulta será revisada por una persona. |
| `error` | No se envía ninguna respuesta hasta que la consulta pueda procesarse correctamente. |

Los envíos realizados se registran en `data/respuestas_enviadas.json` para evitar duplicados.

### 4. Ejecutar sin correo electrónico

Para utilizar el sistema sin descargar ni enviar correos electrónicos, ejecutar:

```bash
python3 processor.py --sin-correo
```

Esta modalidad permite realizar las pruebas del procesamiento de consultas sin utilizar cuentas de correo electrónico.

## Ejecución del sistema

Antes de ejecutar el procesador, verificar que Docker esté funcionando, que el workflow de n8n se encuentre publicado y que los archivos de configuración estén correctamente definidos.

Todos los comandos deben ejecutarse desde la raíz del repositorio.

### Ejecución completa

```bash
python3 processor.py
```

El sistema procesa las consultas disponibles en `inbox/` y, si el servicio de correo electrónico está configurado, realiza también la recepción de nuevas consultas y el envío de respuestas.

### Ejecución sin correo electrónico

```bash
python3 processor.py --sin-correo
```

Esta modalidad permite procesar únicamente las consultas disponibles en el directorio `inbox/`, sin descargar ni enviar correos electrónicos.

### Ejecución con una configuración alternativa

```bash
python3 processor.py --config config.pruebas.json
```

Esta opción permite utilizar diferentes archivos de configuración, facilitando la realización de pruebas independientes sin modificar la configuración habitual del sistema. El archivo alternativo debe crearse previamente.

### Ayuda sobre los comandos disponibles

```bash
python3 processor.py --help
```

En Windows, según la instalación de Python, puede ser necesario utilizar `python` en lugar de `python3`.

### Resultados de la ejecución

Durante el procesamiento, el sistema informa en la terminal:

- Cantidad de consultas disponibles.
- Cantidad de consultas previamente finalizadas.
- Cantidad de consultas pendientes de procesamiento.
- Estado obtenido para cada consulta.
- Motivo de derivación o de error, cuando corresponda.
- Resumen de los resultados de la ejecución.

Ejemplo ilustrativo de una posible ejecución (los motivos de derivación se omiten en este ejemplo para simplificar la lectura):

```text
Consultas en inbox: 12 | ya finalizadas: 0 | a procesar: 12

  consulta_001: resolved
  consulta_002: resolved
  consulta_003: resolved
  consulta_004: resolved
  consulta_005: resolved
  consulta_006: resolved
  consulta_007: resolved
  consulta_008: resolved
  consulta_009: needs_review
  consulta_010: needs_review
  consulta_011: needs_review
  consulta_012: needs_review

Resumen: 8 resolved, 4 needs_review, 0 error
```

### Códigos de salida

El procesador devuelve un código de salida que permite identificar el resultado de la ejecución.

| Código | Significado |
|---|---|
| `0` | Ejecución finalizada sin errores técnicos en el procesamiento de consultas. |
| `1` | Una o más consultas presentaron errores técnicos y podrán reintentarse en una ejecución posterior. |
| `2` | Error que impide continuar con la ejecución, como una configuración inválida o un archivo de estado corrupto. |

Los errores relacionados con el servicio de correo electrónico se informan mediante avisos y se gestionan independientemente del estado de procesamiento de las consultas.

## Guía para la demo

Esta sección reúne los pasos para mostrar el sistema funcionando de principio a fin. Todos los comandos se ejecutan desde la raíz del repositorio.

### 1. Preparación (antes de la presentación)

1. Iniciar n8n y esperar a que el servicio esté disponible:

   ```bash
   docker compose up -d --wait
   ```

2. Ingresar a [http://localhost:5678](http://localhost:5678) y comprobar que el workflow esté **publicado** y con la credencial de Gemini configurada.
3. Comprobar que el workflow responde, con la consulta de prueba de la sección [Comprobar el funcionamiento del workflow](#4-comprobar-el-funcionamiento-del-workflow).
4. Partir de un estado vacío, para que las doce consultas se procesen desde cero. El archivo `data/state.json` no se versiona, por lo que conviene moverlo en lugar de borrarlo:

   ```bash
   mv data/state.json data/state_anterior.json
   ```

   En Windows (PowerShell): `Move-Item data\state.json data\state_anterior.json`.

   No mover `data/respuestas_enviadas.json`: evita que se vuelvan a responder correos ya contestados.

5. Verificar que `inbox/` contenga solo las consultas que se desean mostrar.
6. Si se va a mostrar el correo, comprobar que `.env` tenga las credenciales y que `config.json` incluya la dirección de prueba en `leer_solo_de` y en `responder_solo_a`.

### 2. Procesamiento de las consultas

```bash
python3 processor.py --sin-correo
```

Resultado esperado: las doce consultas se procesan y el resumen indica `8 resolved, 4 needs_review, 0 error`. Para cada consulta derivada, la terminal muestra el motivo.

Luego se puede abrir `data/state.json` para mostrar la respuesta completa de una consulta resuelta (por ejemplo, `consulta_008`) y el motivo de una derivada (por ejemplo, `consulta_010`).

### 3. Persistencia del estado

Ejecutar nuevamente el mismo comando:

```bash
python3 processor.py --sin-correo
```

Resultado esperado: `ya finalizadas: 12 | a procesar: 0`. Las consultas `resolved` y `needs_review` no se vuelven a enviar a n8n.

### 4. Consulta por correo electrónico

1. Desde la dirección configurada en `leer_solo_de`, enviar un correo a la casilla configurada en `.env`, con una consulta en el cuerpo (por ejemplo, "¿Programación Inicial tiene costo?"). No abrir el correo en la casilla receptora, ya que el sistema descarga solo los mensajes no leídos.
2. Ejecutar el procesador con correo:

   ```bash
   python3 processor.py
   ```

3. Resultado esperado: la terminal informa `Correos nuevos guardados en inbox/: 1`, procesa la consulta `mail_<uid>` y muestra `Respuestas enviadas por correo: 1`.
4. Mostrar la respuesta recibida en la casilla remitente, dentro del mismo hilo. Si la consulta resultó `needs_review`, la respuesta informa que una persona la revisará.

Los correos de otros remitentes no se descargan y permanecen sin leer en el servidor.

### 5. Manejo de errores (opcional)

**Entrada inválida.** n8n rechaza una consulta sin `question` sin llamar a Gemini:

```bash
curl -i -X POST http://localhost:5678/webhook/consultas \
-H "Content-Type: application/json" \
-d '{"id":"demo_invalida"}'
```

Resultado esperado: `HTTP/1.1 400`.

**Fallo técnico y reintento.** Se agrega una consulta nueva, se detiene n8n y se ejecuta el procesador:

```bash
echo "¿Cómo puedo contactar al área administrativa?" > inbox/demo_error.txt
docker compose stop n8n
python3 processor.py --sin-correo
```

Resultado esperado: `demo_error` queda en `error`, el procesador termina con código `1` y las consultas ya finalizadas no se modifican. Luego se vuelve a iniciar n8n y se ejecuta otra vez:

```bash
docker compose up -d --wait
python3 processor.py --sin-correo
```

Resultado esperado: solo se reintenta `demo_error`, que pasa a `resolved`. Al terminar, borrar `inbox/demo_error.txt`.

### Problemas frecuentes durante la demo

| Situación | Causa probable | Qué hacer |
|---|---|---|
| Una consulta queda en `error` con HTTP 502 | Se superó el límite de 15 solicitudes por minuto del plan gratuito de Gemini | Esperar un minuto y volver a ejecutar; solo se reintentan las consultas en `error` |
| Todas las consultas quedan en `error` | n8n no está iniciado o el workflow no está publicado | Ejecutar `docker compose up -d --wait` y publicar el workflow |
| `ya finalizadas: 12 \| a procesar: 0` en la primera ejecución | Quedó el `data/state.json` de una ejecución anterior | Moverlo como se indica en la preparación |
| `Login IMAP rechazado` | Credenciales incorrectas en `.env` | Revisar `IMAP_USER` y la contraseña de aplicación |
| `Correos nuevos guardados en inbox/: 0` | El correo se abrió antes de ejecutar o el remitente no está en `leer_solo_de` | Marcarlo como no leído en la casilla receptora o revisar `config.json` |

## Gestión de estados y persistencia

Cada consulta se identifica mediante el nombre de su archivo de texto, sin la extensión `.txt`. Este identificador permite asociar la consulta con su resultado y mantener un registro de su procesamiento.

### Estados de las consultas

| Estado | Descripción | Comportamiento en ejecuciones posteriores |
|---|---|---|
| `resolved` | La consulta fue respondida utilizando la documentación institucional. | No se vuelve a procesar. |
| `needs_review` | La consulta requiere revisión humana. | No se vuelve a procesar. |
| `error` | Se produjo un fallo técnico durante el procesamiento. | Se vuelve a intentar en la siguiente ejecución. |

Los estados `resolved` y `needs_review` son resultados válidos devueltos por n8n. El estado `error` es registrado por Python cuando se produce un fallo técnico.

### Almacenamiento de resultados

Los resultados se almacenan en el archivo `data/state.json`, mediante un diccionario indexado por el identificador de cada consulta.

Ejemplo:

```json
{
  "consulta_004": {
    "id": "consulta_004",
    "category": "cursos",
    "status": "resolved",
    "answer": "El curso Programación Inicial es gratuito.",
    "reason": null,
    "sources": ["cursos"]
  }
}
```

El archivo se actualiza después de procesar cada consulta, conservando los resultados anteriores.

Para reducir el riesgo de pérdida de información durante la escritura, el sistema utiliza un archivo temporal que posteriormente reemplaza al archivo original.

### Comportamiento entre ejecuciones

- En la primera ejecución, si no existe un archivo de estado, se comienza con un registro vacío.
- Las consultas nuevas se procesan normalmente.
- Las consultas con estado `resolved` o `needs_review` se omiten.
- Las consultas con estado `error` se reintentan una vez por ejecución, registrando la cantidad de intentos fallidos.
- Si el archivo de estado está corrupto o presenta una estructura inválida, se informa el problema y se detiene el procesamiento sin sobrescribirlo.

Este mecanismo permite conservar los resultados, evitar solicitudes innecesarias a Gemini y recuperar las consultas que presentaron fallos técnicos.

## Pruebas del sistema

El proyecto cuenta con pruebas automatizadas desarrolladas mediante `unittest`, perteneciente a la biblioteca estándar de Python.

Para ejecutar las pruebas desde la raíz del repositorio:

**macOS o Linux**

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

**Windows (PowerShell)**

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

Los casos de prueba, resultados esperados, resultados obtenidos, evidencias y conclusiones se documentan en [docs/pruebas.md](docs/pruebas.md).

## Limitaciones del sistema

- Las respuestas se generan a partir de la documentación institucional disponible.
- El sistema no resuelve las consultas que requieren decisiones o gestiones administrativas por parte de una persona.
- La validación del contrato JSON garantiza el cumplimiento de las reglas estructurales implementadas, pero no garantiza la exactitud del contenido generado por Gemini.
- El procesamiento de consultas depende de la disponibilidad de n8n, del servicio de Gemini y de la conexión a Internet.
- La persistencia se realiza mediante archivos JSON, sin utilizar una base de datos.
- El sistema constituye un prototipo académico desarrollado para una institución ficticia y no está destinado a un entorno de producción.
