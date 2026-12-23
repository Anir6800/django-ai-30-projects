import kit
from text import K

def code(o): kit.part07(K.ops(o))

LESSON = K.lesson(kit.L07,
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=kit.L07["code"] + [(kit.T + "question_list.html", "{% for question", 11, "Show each question", ["`get_level_display` shows Easy, not easy.", "`question.role` prints the name of the linked role.", "`{% url %}` builds the link with the question's number."])],
    expected=["`/questions/` shows 32 question cards", "See key points opens one question", "`/questions/999/` shows Page not found"])
