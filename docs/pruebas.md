# Registro de pruebas

## Entorno y procedimiento

Indiquen versión del modelo y n8n, fecha, comando, copia de datos y cómo repetir. No registren claves.

## Casos y resultados

| Caso | Entrada | Comportamiento esperado según la documentación | Resultado comunicado | Fuentes declaradas | Conclusión |
|---|---|---|---|---|---|
| 001 | ¿Necesito saber programar para inscribirme en Programación Inicial? | `resolved`: no se requieren conocimientos previos de programación. | `resolved`: no requiere conocimientos previos ni experiencia laboral. | `cursos`, `inscripciones` | Coincide; agrega un dato institucional pertinente. |
| 002 | ¿Qué días y a qué hora se dicta Programación Inicial en marzo de 2027? | `resolved`: martes y jueves de 19 a 21 h. | `resolved`: inicio 09/03/2027, martes y jueves de 19 a 21 h, hora uruguaya. | `calendario` | Coincide. |
| 003 | ¿Qué datos necesito para completar la inscripción? | `resolved`: correo y datos del formulario; edad mínima de 16 años. | `resolved`: indica los tres requisitos. | `inscripciones` | Coincide. |
| 004 | ¿Programación Inicial tiene costo? | `resolved`: es gratuito. | `resolved`: es gratuito. | `cursos` | Coincide. |
| 005 | ¿Cómo consigo la constancia digital? | `resolved`: completar al menos 80 % de actividades obligatorias y entregar el proyecto final; envío en PDF dentro de dos semanas. | `resolved`: informa requisitos, plazo y alcance de la constancia. | `certificaciones` | Coincide. |
| 006 | ¿Cómo puedo contactar al área administrativa? | `resolved`: correo institucional; no hay sede de atención al público. | `resolved`: indica correo y ausencia de sede. | `institucion` | Coincide. |
| 007 | ¿Piden experiencia para Programación Inicial y cuál es su horario? | `resolved`: sin experiencia laboral previa; martes y jueves de 19 a 21 h. | `resolved`: responde ambas preguntas y agrega fecha de inicio. | `cursos`, `inscripciones`, `calendario` | Coincide; categoría principal `cursos` razonable. |
| 008 | ¿Programación Inicial es gratuito y entregan algún certificado? | `resolved`: gratuito; constancia digital bajo las condiciones indicadas en la base. | `resolved`: responde costo, requisitos, plazo y alcance de la constancia. | `cursos`, `certificaciones` | Coincide; categoría principal `cursos` razonable. |
| 009 | Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027? | `needs_review`: cumple la edad mínima, pero no hay información publicada sobre la oferta presencial solicitada; derivar toda la consulta. | `needs_review`: explica la falta de información sobre cursos presenciales. | `inscripciones`, `cursos`, `calendario` | Coincide; no corresponde responder parcialmente. |
| 010 | ¿Cómo me inscribo y puedo pagar en cuotas? | `needs_review`: existe información sobre inscripción, pero no sobre pagos en cuotas; derivar toda la consulta. | `needs_review`: indica que falta información sobre cuotas. | `inscripciones` | Coincide. |
| 011 | ¿Habrá cursos presenciales durante enero de 2027? | `needs_review`: no hay información publicada sobre presencialidad para el verano ni fechas anunciadas para enero. | `needs_review`: indica que no hay fechas anunciadas para enero. | `cursos`, `calendario` | Estado correcto; el motivo debería mencionar también la modalidad presencial. |
| 012 | ¿Cuánto dura el curso? | `needs_review`: falta identificar el curso. | `needs_review`: explica la ambigüedad. | `cursos` | Coincide. |

## Resultados

| Resultado | Cantidad |
|---|---:|
| `resolved` | 8 |
| `needs_review` | 4 |
| `error` comunicado | 0 |
| Total | 12 |

## Comparación de una mejora

Describan el cambio, por qué lo propusieron y los resultados antes/después con el conjunto público completo. Conserven regresiones y casos fallidos.

## Limitaciones

Distingan problemas técnicos, respuestas no fundamentadas y decisiones de derivación incorrectas.

## Registro de pruebas
"consulta_001": 
"id": "consulta_001",
"category": "cursos",
"status": "resolved",
"answer": "Para Programación Inicial no se requiere conocimientos previos de programación, y tampoco se solicita experiencia laboral previa.",
"reason": null,
"sources": 
"cursos",
"inscripciones"
        

"consulta_002": {
"id": "consulta_002",
"category": "calendario",
"status": "resolved",
"answer": "El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027 y se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay.",
"reason": null,
"sources": 
"calendario"
        
    
"consulta_003": 
        "id": "consulta_003",
"category": "inscripciones",
"status": "resolved",
"answer": "Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario.",
"reason": null,
"sources": 
"inscripciones"
        

"consulta_004": 
"id": "consulta_004",
"category": "cursos",
"status": "resolved",
"answer": "Programación Inicial es gratuito.",
"reason": null,
"sources": 
"cursos"


"consulta_005": 
"id": "consulta_005",
"category": "certificaciones",
"status": "resolved",
"answer": "Los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto final reciben una constancia digital de participación, enviada en formato PDF dentro de las dos semanas siguientes a la finalización del curso. La constancia no equivale a un título universitario y no se ofrece certificación internacional.",
"reason": null,
"sources": 
"certificaciones"
        

"consulta_006": 
"id": "consulta_006",
"category": "institucion",
"status": "resolved",
"answer": "La atención administrativa se realiza exclusivamente por correo electrónico a consultas@centrohorizonte.example. La organización no tiene una sede de atención al público.",
"reason": null,
"sources": 
"institucion"
        
    
"consulta_007": 
"id": "consulta_007",
"category": "cursos",
"status": "resolved",
"answer": "Para Programación Inicial no se requiere conocimientos previos de programación ni se solicita experiencia laboral previa. El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027 y se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay.",
"reason": null,
"sources": 
"cursos",
"inscripciones",
"calendario"
        
    
"consulta_008": 
"id": "consulta_008",
"category": "cursos",
"status": "resolved",
"answer": "Programación Inicial es gratuito. Los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto final reciben una constancia digital de participación, enviada en formato PDF dentro de las dos semanas siguientes a la finalización del curso. La constancia no equivale a un título universitario y no se ofrece certificación internacional.",
"reason": null,
"sources":
"cursos",
"certificaciones"

"consulta_009": 
"id": "consulta_009",
"category": "inscripciones",
"status": "needs_review",
"answer": null,
"reason": "La consulta incluye una pregunta sobre si se planea ofrecer cursos presenciales en enero de 2027, respecto de la cual la base indica que no hay información publicada, lo que impide resolverla de forma directa.",
"sources": 
"inscripciones",
"cursos",
"calendario"

"consulta_010": 
"id": "consulta_010",
"category": "inscripciones",
"status": "needs_review",
"answer": null,
"reason": "La base indica que no hay información publicada sobre pagos en cuotas, por lo que esta parte de la consulta no puede resolverse.",
"sources": 
"inscripciones"
        
"consulta_011": 
"id": "consulta_011",
"category": "cursos",
"status": "needs_review",
"answer": null,
"reason": "La base de conocimiento indica que no hay fechas de inicio anunciadas para enero de 2027.",
"sources": 
"cursos",
"calendario"
        
"consulta_012": 
"id": "consulta_012",
"category": "cursos",
"status": "needs_review",
"answer": null,
"reason": "La consulta es ambigua porque no especifica a cuál de los cursos se refiere.",
"sources": 
"cursos"
        
