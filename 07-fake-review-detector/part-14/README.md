# Part 14: Train a small machine learning model

**Project:** Fake Product Review Detector | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Train a text model on invented reviews, test it honestly and add its opinion to the score.

After this part you can:

- Split data into training and test samples
- Train a text classifier with scikit-learn
- Report the real accuracy

## The idea in simple words

A student practises with 75 solved questions and then writes an exam with 25 new ones. The exam marks tell the truth. Marks on the practice questions do not.

- **Training data:** Examples with the correct answer. We use 100 invented reviews.
- **Logistic regression:** Gives every word a plus or minus weight and adds the weights.
- **Held-out test:** Samples hidden during training, used only to measure accuracy.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
pip install -r requirements-train.txt
python manage.py migrate
python manage.py seed_demo
python manage.py train_model
python manage.py runserver
```

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Install scikit-learn from `requirements-train.txt`.
2. Read the invented samples in `reviews/training/samples.csv`.
3. Write the `train_model` command.
4. Run it. It writes `model.json`.
5. Write `services/model.py` to use that file.
6. Show both scores and the accuracy on the page.

## Files in this part

| File | Status |
|---|---|
| `requirements-train.txt` | new |
| `reviews/management/commands/train_model.py` | new |
| `reviews/services/model.py` | new |
| `reviews/templates/reviews/_result.html` | changed |
| `reviews/training/model.json` | new |
| `reviews/training/samples.csv` | new |
| `reviews/views.py` | changed |

## Code explained

### Train on 75, test on 25

`reviews/management/commands/train_model.py`

```python
# Keep 25% of the samples away from training. They are the exam paper.
train_x, test_x, train_y, test_y = train_test_split(
    texts, labels, test_size=0.25, random_state=42, stratify=labels)

vectorizer = TfidfVectorizer(token_pattern=r"[a-z0-9']+")
model = LogisticRegression()
model.fit(vectorizer.fit_transform(train_x), train_y)
correct = sum(model.predict(vectorizer.transform(test_x)) == test_y)
```

- `stratify` keeps the same mix of both labels.
- `fit` learns the word weights from the training part only.

### Use the model without scikit-learn

`reviews/services/model.py`

```python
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
```

- The saved JSON file has two numbers for each word.
- We add them up and turn the total into 0 to 100.
- The website stays small and starts fast.

### Join both scores

`reviews/services/model.py`

```python
def join_scores(rule_score, model_score):
    """The rules count more, because the model has learned from only a few samples."""
    return round(0.7 * rule_score + 0.3 * model_score)
```

- The rules can be explained, so they count more.

## Expected output

- `train_model` prints `Correct on 16 of 25 new samples (64%).`
- The result shows a rule score and a model score
- The page says honestly that this is a small teaching model

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `No module named 'sklearn'` | Run `pip install -r requirements-train.txt`. |
| Accuracy is almost 100% | You are testing on the training samples. Use only the held-out part. |
| New weights are not used | Restart the server. The model file is read only once. |

## Quick quiz

1. Why do we not test on the training samples?

   <details><summary>Answer</summary>The model has already seen the answers, so the result would look too good.</details>

2. Why is 64% not a great result?

   <details><summary>Answer</summary>Guessing gives about 50%. We have few samples and some are really hard.</details>

3. What is saved in model.json?

   <details><summary>Answer</summary>Two numbers for each word, the bias and the test result.</details>

---

Next: [Part 15](../part-15/README.md)
