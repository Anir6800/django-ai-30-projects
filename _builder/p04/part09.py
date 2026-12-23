import kit
from text import K

def code(o): kit.part09(K.ops(o))

LESSON = K.lesson(kit.L09,
    goal="Complete the CRUD features and check that a transcript is long enough to make notes.",
    code=[(kit.F, "def clean_transcript", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`split()` cuts the text into words, so we can count them.", "Always return the cleaned value."])] + kit.C09,
    build=["Add `clean_transcript` to `LectureForm`.", "Write the `lecture_update` and `lecture_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A short transcript shows an error"],
    task=["Add an edit page for lectures.", "Add a delete page that asks for confirmation.", "Do not accept transcripts under 50 words.", "Show a success message after each action."],
    done=["You can add, edit and delete a lecture", "A short transcript is refused with a clear message"],
    extra="Do not allow a title that has only numbers.")
