import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1"

def build_prompt(texts):
    numbered = "\n".join([f"{i+1}. {t}" for i, t in enumerate(texts)])

    return f"""
You are an expert subtitle translator.

You MUST follow this process internally for each sentence:
1. Understand the full conversational context
2. Identify if the sentence contains an idiom or figurative language
3. Determine the actual meaning (NOT literal words)
4. Convert that meaning into natural spoken English

IMPORTANT RULES:
- NEVER translate word-by-word
- ALWAYS translate meaning
- Idioms must be converted into their real meaning
- Keep conversational tone (like real people speak)
- Maintain continuity across sentences

Examples:
दिल टूट गया → My heart is broken
तुम क्या कर रहे हो → What are you up to?

STRICT OUTPUT:
Return ONLY JSON

FORMAT:
{{ "translations": ["...", "..."] }}

INPUT:
{numbered}
"""
def translate_texts(texts):
    prompt = build_prompt(texts)

    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
          "temperature": 0.1,
          "top_p": 0.9
        }
    })

    output = response.json()["response"]

    return safe_parse(output, len(texts))

def refine_translations(hindi_texts, english_texts):
    combined = "\n".join([
        f"Hindi: {h}\nEnglish: {e}"
        for h, e in zip(hindi_texts, english_texts)
    ])

    prompt = f"""
You are reviewing subtitle translations.

Fix issues where:
- Translation is too literal
- Idioms are incorrectly translated
- Meaning is not natural

Return ONLY corrected English lines in JSON.

FORMAT:
{{ "translations": ["...", "..."] }}

INPUT:
{combined}
"""

    response = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    })

    output = response.json()["response"]

    return safe_parse(output, len(english_texts))


def safe_parse(output, expected_len):
    try:
        json_start = output.find("{")
        json_end = output.rfind("}") + 1

        json_str = output[json_start:json_end]

        data = json.loads(json_str)

        translations = data.get("translations", [])

        # 🔥 FLATTEN if nested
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

    return fallback_split(output, expected_len)


def fallback_split(text, expected_len):
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    if len(lines) >= expected_len:
        return lines[:expected_len]

    return [text] * expected_len