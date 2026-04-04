# utils/idiom_detector.py

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import torch.nn.functional as F
import os

# Adjust path to your sibling folder
MODEL_PATH = os.path.abspath("../indicbert-idiom-classification/final_model")

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

model.eval()


def detect_idiom(text, threshold=0.75):
    print("🧠 inside Detecting idioms...")
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)

    probs = F.softmax(outputs.logits, dim=1)

    pred = torch.argmax(probs, dim=1).item()
    confidence = probs.max().item()

    if confidence < threshold:
        return "uncertain", confidence

    return ("idiom" if pred == 1 else "literal"), confidence