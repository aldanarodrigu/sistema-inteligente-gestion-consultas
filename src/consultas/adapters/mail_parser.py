# Extrae solo el texto de la pregunta de un mail (sin encabezados, HTML ni adjuntos).
import email
import email.policy

def extract_question(content: bytes) -> str:
    msg = email.message_from_bytes(content, policy=email.policy.default)

    body = msg.get_body(preferencelist=("plain", "html"))
    
    if(body is None):
        return ""
    
    text = body.get_content()

    return text
