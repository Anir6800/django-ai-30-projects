from common import C9, L9, M9, Q9, edit_delete
from text import K


def code(o):
    o = K.ops(o)
    edit_delete(o, '''
    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 30:
            raise forms.ValidationError("Please describe the book in at least 30 characters.")
        return text
''')


LESSON = K.lesson(L9,
    goal="Complete the CRUD features and check that every book has a useful description.",
    analogy="A librarian adds a card, reads it, corrects a wrong spelling, and removes the card when the book is lost. Before throwing a card away, she checks the title once more.",
    code=[("books/forms.py", "def clean_description", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."])] + C9,
    build=["Add `clean_description` to `BookForm`.", "Write the `book_update` and `book_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form with the right moods ticked", "A green message appears after each change", "A short description shows an error"],
    mistakes=M9,
    task=["Add an edit page for books.", "Add a delete page that asks for confirmation.", "Do not accept descriptions under 30 characters.", "Show a success message after each action."],
    done=["You can add, edit and delete a book", "A short description is refused with a clear message"],
    extra="Do not allow two of your books with the same title and author.", quiz=Q9)
