"""
predict.py: a small predictive model from Hugging Face.

The model reads a passenger comment and predicts POSITIVE or NEGATIVE.
It runs on Hugging Face's servers through the Inference API, so you do not
need to download a large model or install PyTorch on your laptop.

If you have no HF_TOKEN, or the network call fails, a tiny keyword model
runs instead and the result says model_source = "fallback". The agent
still works, and you can see exactly which model produced the numbers.
"""

import os

from dotenv import load_dotenv

load_dotenv()

HF_MODEL = os.getenv("HF_MODEL", "distilbert/distilbert-base-uncased-finetuned-sst-2-english")

NEGATIVE_WORDS = {"delayed", "delay", "rude", "broken", "terrible", "cold", "dirty", "lost",
                  "unhelpful", "chaotic", "slow", "frustrating", "missed", "cramped"}
POSITIVE_WORDS = {"warm", "lovely", "great", "excellent", "comfortable", "spotless",
                  "friendly", "smooth", "pleasant", "quick", "early", "attentive"}


def _fallback(text: str) -> dict:
    """Count happy and unhappy words. Crude, but deterministic and offline."""
    words = {w.strip(".,!").lower() for w in text.split()}
    neg, pos = len(words & NEGATIVE_WORDS), len(words & POSITIVE_WORDS)
    label = "NEGATIVE" if neg > pos else "POSITIVE"
    return {"label": label, "score": 0.5 + 0.1 * abs(neg - pos)}


def classify_comments(comments: list[str]) -> tuple[list[dict], str]:
    """Return one {label, score} per comment, plus which model produced them."""
    token = os.getenv("HF_TOKEN", "").strip()
    if token:
        try:
            from huggingface_hub import InferenceClient

            client = InferenceClient(token=token, timeout=20)
            results = []
            for text in comments:
                top = client.text_classification(text, model=HF_MODEL)[0]
                results.append({"label": top.label.upper(), "score": round(float(top.score), 3)})
            return results, f"huggingface:{HF_MODEL}"
        except Exception as exc:
            print(f"[predict] Hugging Face call failed, using fallback: {exc}")
    return ([_fallback(comment) for comment in comments], "fallback")
