import kit
from text import K

def code(o): kit.part09(K.ops(o))

LESSON = K.lesson(kit.L09,
    goal="Complete the CRUD features and make sure every question has at least two key points.",
    code=[(kit.F, "def clean_key_points", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."])] + kit.C09,
    build=["Add `clean_key_points` to `QuestionForm`.", "Write the `question_update` and `question_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "Only one key point shows an error"],
    task=["Add an edit page for questions.", "Add a delete page that asks for confirmation.", "Do not accept fewer than 2 key points.", "Show a success message after each action."],
    done=["You can add, edit and delete a question", "A question with one key point is refused with a clear message"],
    extra="Do not allow a question that has fewer than 10 letters.")
