"""Fills caption sentences with the facts of a photo."""

SENTENCES = {
    "happy": ["{title}. Today was a good day, and here is the proof.",
              "Some days need no filter, only {light} light and a big smile.",
              "Saving this one for a bad day: {title}."],
    "calm": ["{title}. Slow down, breathe, look again.",
             "A little {colour}, a little quiet. That is enough for today.",
             "{Light} light, no hurry."],
    "funny": ["{title}. No, I will not explain.",
              "I came for the photo and stayed for the snacks.",
              "Plot twist: this took 47 tries. {title}."],
    "proud": ["{title}. It took time, and it was worth it.",
              "Small steps, long days, and now this.",
              "Remember this {light} moment. We earned it."],
}


def make_captions(title, mood, facts):
    colour = facts["colours"][0] if facts["colours"] else "colourful"
    values = {
        "title": title.strip().rstrip("."), "colour": colour,
        "light": facts["light"], "Light": facts["light"].capitalize(),
    }
    return [upper_first(sentence.format(**values)) for sentence in SENTENCES[mood]]


def upper_first(text):
    return text[:1].upper() + text[1:]


def make_hashtags(topic, mood, facts):
    tags = topic.hashtags.split()
    tags += [f"#{colour.replace(' ', '')}" for colour in facts["colours"][:2]]
    tags += [f"#{mood}", f"#{facts['light']}light"]
    return list(dict.fromkeys(tags))[:10]
