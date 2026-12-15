# Registro de pruebas

## Entorno y procedimiento

Indiquen versión del modelo y n8n, fecha, comando, copia de datos y cómo repetir. No registren claves.

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| Completar | | | | | |

## Comparación de una mejora

Describan el cambio, por qué lo propusieron y los resultados antes/después con el conjunto público completo. Conserven regresiones y casos fallidos.

## Limitaciones

Distingan problemas técnicos, respuestas no fundamentadas y decisiones de derivación incorrectas.

## Resultados  

"consulta_001": {
        "id": "consulta_001",
        "category": "cursos",
        "status": "resolved",
        "answer": "Para Programación Inicial no se requiere conocimientos previos de programación, y tampoco se solicita experiencia laboral previa.",
        "reason": null,
        "sources": [
            "cursos",
            "inscripciones"
        ]
    },
    "consulta_002": {
        "id": "consulta_002",
        "category": "calendario",
        "status": "resolved",
        "answer": "El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027 y se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay.",
        "reason": null,
        "sources": [
            "calendario"
        ]
    },
    "consulta_003": {
        "id": "consulta_003",
        "category": "inscripciones",
        "status": "resolved",
        "answer": "Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario.",
        "reason": null,
        "sources": [
            "inscripciones"
        ]
    },
    "consulta_004": {
        "id": "consulta_004",
        "category": "cursos",
        "status": "resolved",
        "answer": "Programación Inicial es gratuito.",
        "reason": null,
        "sources": [
            "cursos"
        ]
    },
    "consulta_005": {
        "id": "consulta_005",
        "category": "certificaciones",
        "status": "resolved",
        "answer": "Los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto final reciben una constancia digital de participación, enviada en formato PDF dentro de las dos semanas siguientes a la finalización del curso. La constancia no equivale a un título universitario y no se ofrece certificación internacional.",
        "reason": null,
        "sources": [
            "certificaciones"
        ]
    },
    "consulta_006": {
        "id": "consulta_006",
        "category": "institucion",
        "status": "resolved",
        "answer": "La atención administrativa se realiza exclusivamente por correo electrónico a consultas@centrohorizonte.example. La organización no tiene una sede de atención al público.",
        "reason": null,
        "sources": [
            "institucion"
        ]
    },
    "consulta_007": {
        "id": "consulta_007",
        "category": "cursos",
        "status": "resolved",
        "answer": "Para Programación Inicial no se requiere conocimientos previos de programación ni se solicita experiencia laboral previa. El próximo grupo de Programación Inicial comienza el 9 de marzo de 2027 y se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay.",
        "reason": null,
        "sources": [
            "cursos",
            "inscripciones",
            "calendario"
        ]
    },
    "consulta_008": {
        "id": "consulta_008",
        "category": "cursos",
        "status": "resolved",
        "answer": "Programación Inicial es gratuito. Los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto final reciben una constancia digital de participación, enviada en formato PDF dentro de las dos semanas siguientes a la finalización del curso. La constancia no equivale a un título universitario y no se ofrece certificación internacional.",
        "reason": null,
        "sources": [
            "cursos",
            "certificaciones"
        ]
    },
    "consulta_009": {
        "id": "consulta_009",
        "category": "inscripciones",
        "status": "needs_review",
        "answer": null,
        "reason": "La consulta incluye una pregunta sobre si se planea ofrecer cursos presenciales en enero de 2027, respecto de la cual la base indica que no hay información publicada, lo que impide resolverla de forma directa.",
        "sources": [
            "inscripciones",
            "cursos",
            "calendario"
        ]
    },
    "consulta_010": {
        "id": "consulta_010",
        "category": "inscripciones",
        "status": "needs_review",
        "answer": null,
        "reason": "La base indica que no hay información publicada sobre pagos en cuotas, por lo que esta parte de la consulta no puede resolverse.",
        "sources": [
            "inscripciones"
        ]
    },
    "consulta_011": {
        "id": "consulta_011",
        "category": "cursos",
        "status": "needs_review",
        "answer": null,
        "reason": "La base de conocimiento indica que no hay fechas de inicio anunciadas para enero de 2027.",
        "sources": [
            "cursos",
            "calendario"
        ]
    },
    "consulta_012": {
        "id": "consulta_012",
        "category": "cursos",
        "status": "needs_review",
        "answer": null,
        "reason": "La consulta es ambigua porque no especifica a cuál de los cursos se refiere.",
        "sources": [
         "cursos"
        ]
    }
}