import kit
from text import K

def code(o): kit.part09(K.ops(o))

LESSON = K.lesson(kit.L09,
    goal="Complete the CRUD features and check that a story is long enough to study.",
    code=[(kit.F, "def clean_text", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`split()` cuts the text into words, so we can count them.", "Always return the cleaned value."])] + kit.C09,
    build=["Add `clean_text` to `ArticleForm`.", "Write the `article_update` and `article_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A short story shows an error"],
    task=["Add an edit page for articles.", "Add a delete page that asks for confirmation.", "Do not accept stories under 50 words.", "Show a success message after each action."],
    done=["You can add, edit and delete an article", "A short story is refused with a clear message"],
    extra="Do not allow a title that has only capital letters.")
