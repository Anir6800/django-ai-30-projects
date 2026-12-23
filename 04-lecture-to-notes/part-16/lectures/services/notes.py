"""Makes notes by counting words. No AI needed."""
import random
import re
from collections import Counter

COMMON_WORDS = set("""
a about above after again all also an and another any are as at away back be because been before
being below between both but by called can certain change changes could did different do does down each
ends every example examples first for from get gets give gives given go goes good had has have help
her here his how if in into is it its let like make makes many may mean means more morning most much
must need needs new next no not now of on one only or other our out over own people please point
remember same say says see she should so some study such take takes than that the their them then
there these they think this three through time to today together too two under unless up us use
uses usually very want was way we well were what when where which while who will with without you
your learn class lecture hello everyone
""".split())


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 3 and word not in COMMON_WORDS]


def best_sentences(sentences, counts, how_many):
    """Chooses the sentences whose words are used most often in the whole lecture."""
    def score(sentence):
        words = key_words(sentence)
        # Very short sentences say little, so they get no points.
        return sum(counts[word] for word in words) / len(words) if len(words) > 2 else 0

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order


def make_sections(sentences, counts, size=5):
    sections = []
    for start in range(0, len(sentences), size):
        part = sentences[start:start + size]
        # The heading is made from the two most common words of this part.
        top = Counter(key_words(" ".join(part))).most_common(2)
        heading = ", ".join(word for word, _ in top).capitalize() or "Notes"
        sections.append({"heading": heading, "points": best_sentences(part, counts, 3)})
    return sections


def make_questions(sentences, counts, how_many=5):
    """Hides one important word in a sentence and offers four choices."""
    chooser = random.Random(0)  # the same lecture always gives the same quiz
    words = [word for word, _ in counts.most_common(25)]
    questions, used = [], set()
    # "This is called..." is unclear without the sentence before it, so we skip such sentences.
    clear = [s for s in sentences if s.split()[0] not in ("This", "These", "It", "They")]
    for sentence in best_sentences(clear, counts, how_many * 2):
        inside = [word for word in words if word in key_words(sentence) and word not in used]
        if not inside or len(questions) == how_many:
            continue
        answer = inside[0]
        # A wrong choice must not be in the sentence or look like the answer.
        wrong = [w for w in words if w not in key_words(sentence) and w[:4] != answer[:4]]
        if len(wrong) < 3:
            continue
        used.add(answer)
        text = re.sub(rf"\b{answer}\b", "_____", sentence, flags=re.IGNORECASE)
        options = chooser.sample(wrong, 3) + [answer]
        chooser.shuffle(options)
        questions.append({"text": text, "options": options, "answer": answer})
    return questions


def make_notes(text):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    return {
        "summary": best_sentences(sentences, counts, 4),
        "sections": make_sections(sentences, counts),
        "questions": make_questions(sentences, counts),
    }
