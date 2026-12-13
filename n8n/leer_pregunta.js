const raw = $input.first().json;
const body = raw.body ?? raw;

const consultaId = body.id ?? body.consulta_id ?? null;
const pregunta = String(
  body.question ?? body.pregunta ?? body.texto ?? ''
).trim();

return [
  {
    json: {
      id: consultaId,
      pregunta,
    },
  },
];
