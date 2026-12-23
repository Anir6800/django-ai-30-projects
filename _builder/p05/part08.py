from common import L8, add_form
from text import K


def code(o):
    o = K.ops(o)
    add_form(o, '["title", "diet", "minutes", "servings", "ingredients", "steps"]', '''        widgets = {
            "ingredients": forms.Textarea(attrs={"rows": 6}),
            "steps": forms.Textarea(attrs={"rows": 5}),
        }
''')


LESSON = K.lesson(L8,
    analogy="A form is like giving an order to a waiter. The waiter reads it back and asks if something is missing. Only a complete order goes to the kitchen.",
    expected=["The form shows title, diet, minutes, servings, ingredients and steps", "Saving opens the new recipe's page", "An empty title is not accepted"],
    extra="Add a photo link field and show the picture on the recipe page.")
