# Bitácora del equipo

## Integrantes y acuerdos

### Responsabilidades

El equipo dividió el trabajo por módulos en la Reunión N° 2. Cada documento tiene una persona que lo redacta y otra que lo revisa.

| Integrante | Módulo | Tareas y entregables | Documentación |
|---|---|---|---|
| Aldana Rodriguez | Orquestación y flujo del correo | `cli.py`, que une todo el recorrido; `processor.py`; `__main__.py` y `__init__.py`; `mail_client.py`, que descarga los correos por IMAP; `mail_parser.py`; los tests de esos módulos (`test_mail_parser.py`); los correos de ejemplo en HTML; el archivo `.env` con las variables de IMAP y SMTP. En la Reunión N° 3, el nodo de Gemini del flujo de n8n con su prompt. | Redacta la bitácora (la revisa Valentina) y revisa el trabajo de Bruno. |
| Valentina Martinez | Reglas, estado y diseño | `models.py`, `selector.py`, `validator.py`, `state.py` y sus tests (`test_selector.py`, `test_validator.py`, `test_state.py`). En la Reunión N° 3, la exportación del flujo de n8n. | Redacta el documento de diseño y revisa `pruebas.md` y la bitácora. |
| Bruno Castro | Estructura general en n8n | `workflow.json`, la carpeta `inbox`, `config.json`, `config.example.json`, `docker-compose.yml` y `pruebas.md`. En la Reunión N° 3, los nodos de lectura del flujo de n8n. | Redacta `pruebas.md` (lo revisa Valentina). |

Cada integrante registra sus propios avances. La persona responsable de D revisa que la bitácora esté al día, pero no la escribe por todo el equipo.

### Acuerdos iniciales (propuesta a confirmar)

Marquen cada acuerdo cuando el equipo lo apruebe. Si cambian alguno, anoten el motivo.

- [ ] Respetar el contrato de `especificacion_tecnica.md` y avisar al equipo antes de cambiar la comunicación entre componentes.
- [ ] Usar `error` solo para fallos técnicos y registrarlo siempre desde Python.
- [ ] Derivar toda la consulta si alguna parte requiere revisión.
- [ ] No interpretar "no hay información publicada" como un "no".
- [ ] Revisar las decisiones D1–D9 de [`diseno.md`](diseno.md#decisiones).
- [ ] Anotar los resultados esperados en `docs/pruebas.md` **antes** de la primera ejecución.
- [ ] Pedir que otra persona revise cada cambio y pueda explicarlo antes de integrarlo.
- [ ] Registrar los avances en cada sesión, incluidos los fallos y las pruebas que no salieron bien.
- [ ] Revisar el material generado con IA antes de aceptarlo, y registrar qué se corrigió o descartó.
- [ ] No subir claves ni credenciales, y revisar `workflow.json` antes de cada commit.

**Fecha de aprobación y participantes:** [Completar]
**Canal y frecuencia de reunión:** [Completar]
**Cambios a la propuesta y motivos:** [Completar]

## Bitácora de reuniones

**Proyecto:** flujo automatizado en n8n conectado con Gemini mediante una API key, con integración de correo electrónico.

**Integrantes del equipo:** Aldana Rodriguez, Valentina Martinez y Bruno Castro.

Esta bitácora registra las cuatro reuniones que el equipo realizó durante el desarrollo del proyecto, desde la definición inicial hasta la preparación de la defensa.

### Reunión N° 1

- **Fecha:** 01 / 12 / 2026
- **Modalidad / lugar:** presencial, en clase.
- **Participantes:** Aldana Rodriguez, Valentina Martinez y Bruno Castro.
- **Objetivo de la reunión:** definir el alcance general del proyecto y comprender el flujo de trabajo que debía implementarse.
- **Temas tratados y actividades realizadas:**
  - El equipo definió a grandes rasgos el propósito del proyecto y lo que se esperaba construir.
  - Se analizó el flujo general del trabajo, es decir, cómo debía funcionar el sistema de principio a fin.
  - Se configuró la API key de Gemini.
  - Se realizó la conexión entre Gemini y n8n.
- **Decisiones tomadas:**
  - Se acordó la idea general del proyecto y el funcionamiento esperado del flujo.
  - Se resolvió utilizar Gemini, mediante una API key, como servicio de inteligencia artificial integrado en n8n.
- **Tareas asignadas / próximos pasos:**
  - Definir el proyecto en detalle en un encuentro posterior.
  - No se asignaron tareas.

### Reunión N° 2

- **Fecha:** 05 / 12 / 2026
- **Modalidad / lugar:** virtual
- **Participantes:** Aldana Rodriguez y Valentina Martinez.
- **Objetivo de la reunión:** completar la definición detallada del proyecto y organizar el trabajo del equipo.
- **Temas tratados y actividades realizadas:**
  - Se terminó de definir en detalle el alcance y el funcionamiento del proyecto.
  - Se armó la estructura de carpetas del proyecto.
  - Se preparó todo lo necesario para organizar el trabajo.
  - Se repartieron las tareas entre los tres integrantes.
- **Decisiones tomadas:**
  - Se acordó la definición final del proyecto.
  - Se estableció la estructura de carpetas con la que trabajaría el equipo.
  - Se definió la distribución de tareas que figura a continuación.
  - Se acordó organizar la documentación de modo que cada integrante se encargara de un documento y otro lo revisara:
    - Valentina redacta el documento de diseño.
    - Bruno redacta `pruebas.md` y Valentina lo revisa.
    - Aldana revisa el trabajo de Bruno.
    - Aldana redacta la bitácora y Valentina la revisa.
- **Tareas asignadas / próximos pasos:** el trabajo se dividió por módulos.

  | Integrante | Módulo | Tareas asignadas |
  |---|---|---|
  | Aldana Rodriguez | Orquestación y flujo del correo | `cli.py`, que une todo el recorrido; `processor.py`; `__main__.py` y `__init__.py`; `mail_client.py`, que descarga los correos por IMAP; `mail_parser.py`; los tests de esos módulos (`test_mail_parser.py`); los correos de ejemplo en HTML; el archivo `.env` con las variables de IMAP y SMTP. |
  | Valentina Martinez | Reglas, estado y diseño | `models.py`, `selector.py`, `validator.py`, `state.py` y sus tests (`test_selector.py`, `test_validator.py`, `test_state.py`). |
  | Bruno Castro | Estructura general en n8n | `workflow.json`, la carpeta `inbox`, `config.json`, `config.example.json`, `docker-compose.yml` y `pruebas.md`. |

  - Comunicar al integrante ausente la definición del proyecto y las tareas que se le asignaron. [Confirmar o quitar.]

### Trabajo individual entre reuniones

- **Período:** del 05 / 12 / 2026 al 13 / 12 / 2026
- **Modalidad:** trabajo individual, con comunicación permanente entre los integrantes.
- **Actividades realizadas:**
  - Cada integrante avanzó de forma individual con las tareas que se le asignaron en la Reunión N° 2.
  - El código se fue revisando a medida que se incorporaba al proyecto.
  - Ante cualquier duda, los integrantes se consultaron entre sí para resolverla.

### Reunión N° 3

- **Fecha:** 13 / 12 / 2026
- **Modalidad / lugar:** virtual
- **Participantes:** Aldana Rodriguez, Valentina Martinez y Bruno Castro
- **Objetivo de la reunión:** construir el flujo en n8n y completar la integración con el correo electrónico.
- **Temas tratados y actividades realizadas:**
  - El equipo armó de forma conjunta el flujo en n8n, con la siguiente distribución dentro del trabajo:
    - Aldana Rodriguez realizó el nodo de Gemini, incluido el prompt.
    - Valentina Martinez realizó la exportación del flujo.
    - Bruno Castro realizó la lectura de los datos en el flujo.
  - Se terminó de ajustar la parte de correo electrónico.
  - Se configuraron las credenciales de correo que todavía faltaban.
- **Decisiones tomadas:**
  - Se dio por armado el flujo en n8n.
  - Se completó la configuración de credenciales necesaria para el funcionamiento del correo.
- **Tareas asignadas / próximos pasos:**
  - Preparar la defensa del proyecto.
  - Quedo pendiente enviar correos automaticos.

### Reunión N° 4

- **Fecha:** 14 / 12 / 2026
- **Modalidad / lugar:** virtual
- **Participantes:** Aldana Rodriguez, Valentina Martinez y Bruno Castro.
- **Objetivo de la reunión:** preparar la defensa del proyecto.
- **Temas tratados y actividades realizadas:**
  - El equipo definió cómo se iba a presentar el proyecto.
  - Se distribuyeron entre los integrantes los temas que cada uno explicaría durante la defensa.
- **Decisiones tomadas:**
  - Se acordó la forma de presentación del proyecto.
  - Se definió la distribución de la exposición que figura a continuación.
- **Tareas asignadas / próximos pasos:**

  | Integrante | Parte de la defensa a su cargo |
  |---|---|
  | Bruno Castro | Presentacion e introduccion al |
  | Valentina Martinez | Explicacion tecnica. |
  | Aldana Rodriguez | Explicacion tecnica. |

  - Cada integrante prepara la parte que le corresponde para la defensa.

### Uso de inteligencia artificial

El equipo utilizó la inteligencia artificial en dos roles distintos: como parte del sistema y como asistente durante el desarrollo.

**Como parte del sistema (Gemini).** El flujo de n8n envía cada consulta a Gemini (modelo `gemini-3.5-flash-lite`, con temperatura 0) junto con la base de conocimiento del centro. Gemini clasifica la consulta, redacta la respuesta e indica las secciones de la base que utilizó. Para limitar sus errores se tomaron estas medidas:

- El prompt le indica responder solo con lo que figura en la base y derivar a revisión humana (`needs_review`) toda consulta que la base no responda por completo.
- La respuesta se obtiene en un formato estructurado con valores permitidos fijos, y Python la valida antes de guardarla. Si no cumple el contrato, no se acepta.
- El prompt se ajustó en varias versiones. Una de ellas resolvió consultas que debían derivarse, por lo que se corrigió hasta que las doce consultas de prueba dieron el resultado esperado.

**Como asistente de desarrollo (Claude Code).** El equipo utilizó Claude Code para:

- Analizar la documentación inicial y proponer un primer borrador del diseño.
- Agregar y corregir nodos del flujo de n8n, por ejemplo la validación de la entrada y la versión del nodo Webhook.
- Revisar y mejorar el prompt de Gemini, y ejecutar las doce consultas de prueba para comprobar los resultados.
- Implementar el filtro de correos por fecha y la respuesta automática por correo, con sus pruebas.
- Preparar la presentación para la defensa y redactar esta bitácora.

El material generado se verificó con las pruebas automáticas del proyecto y con ejecuciones completas del sistema. Los errores detectados, como la versión del nodo Webhook no compatible con la instancia de n8n o la regresión de una versión del prompt, se corrigieron antes de integrarlos. Las credenciales y la API key no se subieron al repositorio: la API key de Gemini se guarda solo como credencial de n8n y las del correo en el archivo `.env`, que no se versiona.

### Conclusión

El trabajo del equipo avanzó de manera progresiva y ordenada a lo largo de las cuatro reuniones. En el primer encuentro se definió la idea general y se resolvió la base técnica, al configurar la API key y conectar Gemini con n8n. La segunda reunión permitió precisar el proyecto, organizar su estructura y distribuir las tareas entre los integrantes.

Con esa organización, el equipo construyó de forma conjunta el flujo en n8n y completó la integración del correo electrónico. Finalmente, se preparó la defensa con una distribución clara de los temas a exponer. La alternancia entre instancias de trabajo grupal y de organización facilitó que cada etapa partiera de acuerdos previos y que el proyecto llegara completo a su presentación.
