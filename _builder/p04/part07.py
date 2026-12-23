import kit
from text import K

def code(o): kit.part07(K.ops(o))

LESSON = K.lesson(kit.L07,
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=kit.L07["code"] + [(kit.T + "lecture_list.html", "{% for lecture", 10, "Show each lecture", ["`truncatewords:18` shows only the start.", "`lecture.subject` prints the name of the linked subject.", "`{% url %}` builds the link with the lecture's number."])],
    expected=["`/lectures/` shows five lecture cards", "Read lecture opens the full text", "`/lectures/999/` shows Page not found"])
