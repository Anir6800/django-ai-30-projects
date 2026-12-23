from pathlib import Path
from common import *


def code(o):
    o.write("requirements-train.txt", '''
# Needed only for "python manage.py train_model". The website itself does not need it.
scikit-learn>=1.5
''')
    o.write("reviews/training/samples.csv", (Path(__file__).parent / "samples.csv").read_text())
    o.write("reviews/management/commands/train_model.py", '''
"""Trains a small text model with scikit-learn and saves it as a JSON file."""
import csv
import json

from django.core.management.base import BaseCommand

from reviews.services.model import MODEL_FILE, SAMPLES_FILE


class Command(BaseCommand):
    help = "Train the review model (needs: pip install -r requirements-train.txt)"

    def handle(self, *args, **options):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import train_test_split

        with open(SAMPLES_FILE, encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        texts = [row["text"] for row in rows]
        labels = [row["label"] == "suspicious" for row in rows]

        # Keep 25% of the samples away from training. They are the exam paper.
        train_x, test_x, train_y, test_y = train_test_split(
            texts, labels, test_size=0.25, random_state=42, stratify=labels)

        vectorizer = TfidfVectorizer(token_pattern=r"[a-z0-9']+")
        model = LogisticRegression()
        model.fit(vectorizer.fit_transform(train_x), train_y)
        correct = sum(model.predict(vectorizer.transform(test_x)) == test_y)

        words = vectorizer.get_feature_names_out()
        data = {
            "trained_on": len(train_x), "tested_on": len(test_x), "correct": int(correct),
            "accuracy": round(100 * correct / len(test_x)),
            "bias": round(float(model.intercept_[0]), 6),
            "words": {
                word: [round(float(idf), 6), round(float(weight), 6)]
                for word, idf, weight in zip(words, vectorizer.idf_, model.coef_[0])
            },
        }
        MODEL_FILE.write_text(json.dumps(data, indent=1), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(
            f"Trained on {len(train_x)} samples. "
            f"Correct on {correct} of {len(test_x)} new samples ({data['accuracy']}%)."
        ))
''')
    o.write("reviews/services/model.py", '''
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
''')
    out = o.run("manage.py", "train_model"); print("  ", out.strip())
    import json; m = json.loads((o.root / "reviews/training/model.json").read_text())
    assert (m["trained_on"], m["tested_on"], m["correct"], m["accuracy"]) == (75, 25, 16, 64), out
    o.changed["reviews/training/model.json"] = "new"
    o.replace(V, "from .services.rules import", "from .services.model import join_scores, load_model, predict\nfrom .services.rules import")
    o.replace(V, '''        context["result"] = {"review": review, "signs": signs, "score": add_points(signs)}
''', '''        rule_score, model_score = add_points(signs), predict(review.text)
        context["result"] = {
            "review": review, "signs": signs, "rule_score": rule_score, "model_score": model_score,
            "score": join_scores(rule_score, model_score),
        }
''')
    o.replace(V, '''    context = {"form": form}
    if''', '''    context = {"form": form, "model": load_model()}
    if''')
    o.append(T + "_result.html", '''<div class="card card-body mt-3">
  <h3 class="h6">How the score is made</h3>
  <p class="mb-2">Rules: <strong>{{ result.rule_score }}</strong> (counts 70%).
    Trained model: <strong>{{ result.model_score }}</strong> (counts 30%).</p>
  <small class="text-secondary">
    This is a small teaching model. It learned from {{ model.trained_on }} invented reviews and was right
    on {{ model.correct }} of {{ model.tested_on }} reviews it had never seen ({{ model.accuracy }}%).
  </small>
</div>
''')


LESSON = dict(
    title="Train a small machine learning model",
    goal="Train a text model on invented reviews, test it honestly and add its opinion to the score.",
    outcomes=["Split data into training and test samples", "Train a text classifier with scikit-learn", "Report the real accuracy"],
    analogy="A student practises with 75 solved questions and then writes an exam with 25 new ones. The exam marks tell the truth. Marks on the practice questions do not.",
    concepts=[("Training data", "Examples with the correct answer. We use 100 invented reviews."),
              ("Logistic regression", "Gives every word a plus or minus weight and adds the weights."),
              ("Held-out test", "Samples hidden during training, used only to measure accuracy.")],
    code=[("reviews/management/commands/train_model.py", "# Keep 25%", 8, "Train on 75, test on 25", ["`stratify` keeps the same mix of both labels.", "`fit` learns the word weights from the training part only."]),
          ("reviews/services/model.py", "def predict", 11, "Use the model without scikit-learn", ["The saved JSON file has two numbers for each word.", "We add them up and turn the total into 0 to 100.", "The website stays small and starts fast."]),
          ("reviews/services/model.py", "def join_scores", 3, "Join both scores", ["The rules can be explained, so they count more."])],
    run=["pip install -r requirements.txt", "pip install -r requirements-train.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py train_model", "python manage.py runserver"],
    open=URL + "check/",
    build=["Install scikit-learn from `requirements-train.txt`.", "Read the invented samples in `reviews/training/samples.csv`.", "Write the `train_model` command.", "Run it. It writes `model.json`.", "Write `services/model.py` to use that file.", "Show both scores and the accuracy on the page."],
    expected=["`train_model` prints `Correct on 16 of 25 new samples (64%).`", "The result shows a rule score and a model score", "The page says honestly that this is a small teaching model"],
    mistakes=[("`No module named 'sklearn'`", "Run `pip install -r requirements-train.txt`."),
              ("Accuracy is almost 100%", "You are testing on the training samples. Use only the held-out part."),
              ("New weights are not used", "Restart the server. The model file is read only once.")],
    task=["Read the 100 samples and add 10 of your own.", "Train the model with a 75/25 split.", "Write down the accuracy on the test part.", "Show the rule score, the model score and the final score."],
    done=["The accuracy comes from samples the model never saw", "The website still works after you uninstall scikit-learn"],
    extra="Print the 10 words with the highest weight. Do they make sense to you?",
    quiz=[("Why do we not test on the training samples?", "The model has already seen the answers, so the result would look too good."),
          ("Why is 64% not a great result?", "Guessing gives about 50%. We have few samples and some are really hard."),
          ("What is saved in model.json?", "Two numbers for each word, the bias and the test result.")])
code, LESSON = part(code, LESSON)
