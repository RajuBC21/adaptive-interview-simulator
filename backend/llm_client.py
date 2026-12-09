import json
from google import genai
from backend.config import GEMINI_API_KEY, MODEL_NAME

client = genai.Client(api_key=GEMINI_API_KEY)


def ask_llm(prompt: str) -> str:
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text


def ask_llm_json(prompt: str) -> dict:
    text = ask_llm(prompt).strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)
