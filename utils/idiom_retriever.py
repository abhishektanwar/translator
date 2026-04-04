import json
from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

with open("idioms_full.json", "r", encoding="utf-8") as f:
    IDIOMS = json.load(f)

idiom_embeddings = model.encode(
    [i["hindi"] for i in IDIOMS],
    convert_to_tensor=True
)


def find_relevant_idioms(text):
    matches = []

    text_clean = text.replace(" ", "")

    for idiom in IDIOMS:
        idiom_clean = idiom["hindi"].replace(" ", "")

        # 🔥 STRICT match only
        if idiom_clean in text_clean:
            matches.append(idiom)

    return matches