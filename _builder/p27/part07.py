import kit
from text import K

def code(o): kit.part07(K.ops(o))

LESSON = K.lesson(kit.L07,
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=kit.L07["code"] + [(kit.T + "phrase_list.html", '<h2 class="h5 mb-1" lang', 6, "Show each phrase", ["`lang` tells the browser the language of the text.", "`get_level_display` shows Easy, not easy.", "`{% url %}` builds the link with the phrase's number."])],
    expected=["`/phrases/` shows 24 phrase cards", "Open phrase shows one phrase and its meaning", "`/phrases/999/` shows Page not found"])
