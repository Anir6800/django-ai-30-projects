"""Uses the trained model in plain Python. scikit-learn is needed only for training."""
import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .similarity import get_words

FOLDER = Path(__file__).resolve().parent.parent / "training"
SAMPLES_FILE = FOLDER / "samples.csv"
MODEL_FILE = FOLDER / "model.json"


@lru_cache
def load_model():
    return json.loads(MODEL_FILE.read_text(encoding="utf-8"))


def predict(text):
    """How much the words look like our suspicious samples, from 0 to 100."""
    model = load_model()
    counts = Counter(word for word in get_words(text) if word in model["words"])
    values = {word: n * model["words"][word][0] for word, n in counts.items()}
    size = math.sqrt(sum(value * value for value in values.values())) or 1
    total = model["bias"]
    for word, value in values.items():
        total += value / size * model["words"][word][1]
    return round(100 / (1 + math.exp(-total)))


def join_scores(rule_score, model_score):
    """The rules count more, because the model has learned from only a few samples."""
    return round(0.7 * rule_score + 0.3 * model_score)
