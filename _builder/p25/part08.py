from common import L8, add_form
from text import K


def code(o):
    o = K.ops(o)
    add_form(o, '["title", "meal", "servings", "minutes", "steps"]', '''        widgets = {"steps": forms.Textarea(attrs={"rows": 6})}
''')


LESSON = K.lesson(L8,
    analogy="A form is like a blank recipe card from a cooking class. It has fixed boxes: name, people, time, steps. The teacher checks the card before it goes into the file.",
    expected=["The form shows title, meal, servings, minutes and steps", "Saving opens the new recipe's page. Ingredients come on Day 12", "An empty title is not accepted"],
    extra="Add an optional notes field, for example: Dadi likes less salt.")
