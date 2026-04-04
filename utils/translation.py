import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1"


def build_prompt(texts):
    numbered = "\n".join([f"{i+1}. {t}" for i, t in enumerate(texts)])

    return f"""
You are an expert subtitle translator.

RULES:
- Translate into natural spoken English
- Keep sentences short
- No explanations
- No brackets
- Return ONLY JSON

FORMAT:
{{ "translations": ["...", "..."] }}

INPUT:
{numbered}
"""


def call_llm(prompt):
    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    })

    return response.json()["response"]


def parse_output(output, expected_len):
    try:
        json_start = output.find("{")
        json_end = output.rfind("}") + 1
        json_str = output[json_start:json_end]

        data = json.loads(json_str)
        translations = data.get("translations", [])

        cleaned = []
        for t in translations:
            if isinstance(t, list):
                cleaned.append(" ".join(map(str, t)))
            else:
                cleaned.append(str(t))

        if len(cleaned) == expected_len:
            return cleaned
    except Exception:
        pass

    return [output] * expected_len


def translate_texts(texts, raw_mode=False):
    # 🔥 RAW MODE (for idioms)
    if raw_mode:
        prompt = texts[0]
        raw_output = call_llm(prompt)

        try:
            json_start = raw_output.find("{")
            json_end = raw_output.rfind("}") + 1
            json_str = raw_output[json_start:json_end]

            data = json.loads(json_str)
            translations = data.get("translations", [])

            if translations:
                parsed = translations[0]
            else:
                parsed = raw_output

        except Exception:
            parsed = raw_output

        return {
            "prompt": prompt,
            "raw_output": raw_output,
            "translations": [parsed]
        }

    # 🔥 NORMAL MODE
    prompt = build_prompt(texts)
    raw_output = call_llm(prompt)
    parsed = parse_output(raw_output, len(texts))

    return {
        "prompt": prompt,
        "raw_output": raw_output,
        "translations": parsed
    }



# हाथ धो बैठा → He lost the opportunity
# दिल हार बैठा → He fell in love