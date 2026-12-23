import kit
from text import K

def code(o): kit.part09(K.ops(o))

LESSON = K.lesson(kit.L09,
    goal="Complete the CRUD features and check that every phrase has at least two words.",
    code=[(kit.F, "def clean_text", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`split()` cuts the text into words, so we can count them.", "Always return the cleaned value."])] + kit.C09,
    build=["Add `clean_text` to `PhraseForm`.", "Write the `phrase_update` and `phrase_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A phrase with one word shows an error"],
    task=["Add an edit page for phrases.", "Add a delete page that asks for confirmation.", "Do not accept phrases with only one word.", "Show a success message after each action."],
    done=["You can add, edit and delete a phrase", "A phrase with one word is refused with a clear message"],
    extra="Do not allow a phrase that has numbers in it.")
