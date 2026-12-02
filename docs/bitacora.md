# Bitácora del equipo

> Los campos **[Completar]** y las casillas sin marcar están pendientes. Registren solo lo que realmente hicieron y acordaron.

## Integrantes y acuerdos

### Responsabilidades (propuesta a confirmar)

| Área | Tareas y entregables | Responsable | Revisa |
|---|---|---|---|
| A. Python | `processor.py`: archivos, validación, estado y errores | [Completar] | Responsable de B |
| B. n8n | Entorno, `workflow.json`, lectura de la base y errores HTTP | [Completar] | Responsable de C |
| C. Gemini | Prompt, salida estructurada, fuentes y política de estados | [Completar] | Responsable de D |
| D. Pruebas y documentación | `docs/pruebas.md`, README, `presentacion/README.md` y seguimiento de la bitácora | [Completar] | Responsable de A |

**Según el tamaño del equipo:** con 4 integrantes, un área por persona. Con 3, una persona toma B y C, y otra revisa ambas. Con 2, una toma A y D, la otra B y C, y cada una revisa el trabajo de la otra. Ajusten la columna "Revisa" para que nadie revise su propio trabajo.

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

## Registro de trabajo

### Sesión 1: análisis y diseño inicial

- **Fecha y participantes:** [Completar]. El borrador se generó el 2026-12-01.
- **Propósito de la sesión:** analizar la documentación y las doce consultas, y preparar un primer diseño.
- **Cambios realizados y evidencia asociada:** se crearon los borradores de [`docs/diseno.md`](diseno.md) y `docs/bitacora.md`. Todavía no se implementó ni se ejecutó la solución. Commit: [Completar].
- **Decisiones y motivos:** las propuestas D1–D9 y sus alternativas están en el diseño. Decisiones aprobadas por el equipo: [Completar].
- **Dificultades y cómo se investigaron:** la IA marcó `consulta_007` y `consulta_010` para revisar; el detalle está en el diseño. Conclusión y otras dificultades del equipo: [Completar].
- **Uso de IA o ayuda externa y cómo se verificó:** Claude Code leyó los materiales del starter, propuso el diseño, el análisis de las consultas y la organización del trabajo, y redactó ambos borradores. Verificación del equipo: [Completar quién revisó, qué comparó y qué encontró].
- **Material generado que se corrigió o descartó y motivo:** [Completar después de la revisión].
- **Próximos pasos y responsables:**
  - [ ] Comparar las doce consultas con la base y revisar los resultados esperados. Responsable: [Completar]
  - [ ] Confirmar o modificar los roles, los acuerdos y las decisiones D1–D9. Responsable: todo el equipo
  - [ ] Pasar los resultados esperados a `docs/pruebas.md` y definir tres casos adicionales. Responsable: [Completar]
  - [ ] Seguir `guia_de_inicio.md` y registrar las verificaciones del entorno, sin claves. Responsable: [Completar]

### Plantilla para las próximas sesiones

Copien este bloque para cada sesión relevante.

- **Fecha y participantes:**
- **Propósito de la sesión:**
- **Cambios realizados y evidencia asociada:**
- **Decisiones y motivos:**
- **Dificultades y cómo se investigaron:**
- **Uso de IA o ayuda externa y cómo se verificó:**
- **Material generado que se corrigió o descartó y motivo:**
- **Próximos pasos y responsables:**
