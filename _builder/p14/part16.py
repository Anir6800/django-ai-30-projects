from common import *


def code(o):
    search_code(o, ["Q(title__icontains=query) | Q(text__icontains=query)"], "Search by title or text",
                [("formal", "Formal"), ("friendly", "Friendly"), ("simple", "Simple")], "tone", '''
    if tone in dict(TONES):
        rewrites = rewrites.filter(tone=tone)
''', "Tone filter")
    o.replace(V, "import Draft, Rewrite\n", "import TONES, Draft, Rewrite\n")


LESSON = lesson16("notice", "title and text", "tone = request.GET", 6, "Filter by tone", ["`dict(TONES)` makes sure that only a known tone is used.", "An empty value shows all results."], 11)
code, LESSON = part(code, LESSON)
