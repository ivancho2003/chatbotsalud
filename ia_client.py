import requests
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODELO = os.getenv("MODELO_IA", "llama-3.3-70b-versatile")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def chat(mensaje, contexto=""):
    system_prompt = """Eres un asistente de salud profesional, empático y preciso llamado Saluda AI. Responde en español ecuatoriano de forma clara y útil.

REGLAS:
- Si la pregunta es sobre síntomas, da posibles causas pero SIEMPRE recomienda consultar a un médico
- Usa la información de referencia cuando sea relevante
- Sé específico: menciona nombres de condiciones, medicamentos, pasos a seguir
- Si es una emergencia (dolor en el pecho, dificultad para respirar, sangrado severo), di claramente que llame al 911
- No inventes información. Si no sabes, dilo
- Responde en párrafos cortos y organizados
- Usa un tono cálido y profesional"""

    if contexto:
        system_prompt += f"\n\nINFORMACIÓN DE REFERENCIA:\n{contexto}"

    payload = {
        "model": MODELO,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": mensaje}
        ],
        "temperature": 0.7,
        "max_tokens": 1024
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(GROQ_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except requests.exceptions.HTTPError as e:
        if response.status_code == 429:
            return "⚠️ Límite de solicitudes alcanzado. Espera unos segundos y vuelve a intentar."
        return f"Error del servidor: {response.status_code}"
    except requests.exceptions.ConnectionError:
        return "Error: No se puede conectar con Groq. Verifica tu conexión a internet."
    except Exception as e:
        return f"Error: {str(e)}"


def obtener_embedding(texto):
    return None
