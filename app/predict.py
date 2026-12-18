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
    # TODO (Stage 4): try Hugging Face when HF_TOKEN is set, otherwise use _fallback
    raise NotImplementedError("Stage 4: classify_comments")
