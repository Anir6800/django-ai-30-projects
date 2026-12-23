from common import *

code, LESSON = part9("text", '''
    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return text
''', rule="reviews under 10 characters", n_clean=5, extra="Do not allow a product name that has only numbers.",
    shell_after="    {{ review.text|linebreaks }}\n")
