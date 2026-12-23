import kit
from text import K

def code(o): kit.part07(K.ops(o))

LESSON = K.lesson(kit.L07,
    analogy="A list page is like the front page of a newspaper. It shows only headlines. The page number beside a headline (pk) tells you where to find the full story.",
    code=kit.L07["code"] + [(kit.T + "article_list.html", "{% for article", 12, "Show each article", ["`article.category` prints the name of the linked category.", "`{% url %}` builds the link with the article's number."])],
    expected=["`/articles/` shows six article cards", "Read article opens the full story", "`/articles/999/` shows Page not found"])
