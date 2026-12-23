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
