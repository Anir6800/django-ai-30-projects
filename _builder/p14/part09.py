from common import *

code, LESSON = part9("text", '''
    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 3:
            raise forms.ValidationError("Please write at least 3 words.")
        return text
''', rule="texts under 3 words", n_clean=5, extra="Do not allow a title that has only numbers.",
    shell_after="    {{ draft.text|linebreaks }}\n")
