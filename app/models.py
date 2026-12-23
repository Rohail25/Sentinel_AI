
"""Deterministic local/mock models: no external API or downloaded weights required."""
import re

POSITIVE = {"good", "great", "excellent", "love", "amazing", "happy", "wonderful", "best", "enjoy", "easy", "helpful", "fast", "perfect", "recommend", "smooth", "fantastic", "pleasant"}
NEGATIVE = {"bad", "terrible", "awful", "hate", "poor", "sad", "worst", "broken", "slow", "difficult", "disappoint", "rude", "problem", "waste", "late", "annoying", "unhelpful"}

def _tokens(text):
    return re.findall(r"[a-z']+", text.lower())

def baseline_predict(text: str):
    tokens = _tokens(text)
    pos = sum(t in POSITIVE for t in tokens)
    neg = sum(t in NEGATIVE for t in tokens)
    if pos > neg:
        return "positive", min(0.99, 0.68 + 0.08 * (pos - neg))
    if neg > pos:
        return "negative", min(0.99, 0.68 + 0.08 * (neg - pos))
    return "neutral", 0.60

def candidate_predict(text: str):
    """Candidate adds phrase-aware handling and negation to improve the baseline."""
    tokens = _tokens(text)
    joined = " ".join(tokens)
    # Common phrases where individual words can mislead a bag-of-words baseline.
    if any(p in joined for p in ("not good", "not great", "not helpful", "never recommend", "not worth")):
        return "negative", 0.88
    if any(p in joined for p in ("not bad", "not terrible", "no problem")):
        return "positive", 0.82
    # Negation flips the immediately following sentiment word.
    pos = neg = 0
    for i, token in enumerate(tokens):
        negated = i > 0 and tokens[i - 1] in {"not", "never", "hardly"}
        if token in POSITIVE:
            if negated: neg += 1
            else: pos += 1
        elif token in NEGATIVE:
            if negated: pos += 1
            else: neg += 1
    if pos > neg:
        return "positive", min(0.99, 0.72 + 0.07 * (pos - neg))
    if neg > pos:
        return "negative", min(0.99, 0.72 + 0.07 * (neg - pos))
    return "neutral", 0.62

def predict(text: str, model_version: str):
    if model_version == "baseline":
        return baseline_predict(text)
    if model_version == "candidate":
        return candidate_predict(text)
    raise ValueError(f"Unknown model version: {model_version}")
