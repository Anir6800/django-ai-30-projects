from common import *

code, LESSON = part9("code", '''
    def clean_code(self):
        code = self.cleaned_data["code"].replace("\\r\\n", "\\n")
        if len(code) < 5:
            raise forms.ValidationError("Please write at least 5 characters of code.")
        return code
''', rule="code under 5 characters", n_clean=5, extra="Do not allow a title that has only numbers.",
    shell_after='''    <pre class="bg-light border rounded p-3">{{ snippet.code }}</pre>
''')
