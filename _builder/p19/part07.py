import kit
from text import K

def code(o): kit.part07(K.ops(o))

LESSON = K.lesson(kit.L07,
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=kit.L07["code"] + [(kit.T + "document_list.html", "{% for document", 12, "Show each document", ["`wordcount` counts the words, and `truncatewords:18` shows only the start.", "`{% url %}` builds the link with the document's number."])],
    expected=["`/documents/` shows five document cards", "Read document opens the full text", "`/documents/999/` shows Page not found"])
