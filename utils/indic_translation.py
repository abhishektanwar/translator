from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch

MODEL_NAME = "ai4bharat/indictrans2-indic-en-1B"

device = "mps" if torch.backends.mps.is_available() else "cpu"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME, trust_remote_code=True).to(device)


def translate_indic_to_en(texts):
    processed_texts = [f"hin_Deva eng_Latn {t}" for t in texts]

    inputs = tokenizer(
        processed_texts,
        padding=True,
        truncation=True,
        return_tensors="pt"
    ).to(device)

    outputs = model.generate(
        **inputs,
        max_length=256,
        num_beams=4
    )

    return tokenizer.batch_decode(outputs, skip_special_tokens=True)