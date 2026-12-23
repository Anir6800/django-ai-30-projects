from common import *

more, LESSON = part9("amount", '''
    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if not 0 < amount <= MAX_AMOUNT:
            raise forms.ValidationError(f"Please enter 0.01 to {MAX_AMOUNT} rupees.")
        return amount
''', rule="amounts of zero or less", n_clean=5, extra="Do not allow a note that has only numbers.",
    shell_after='''    <p class="text-secondary">{{ expense.get_category_display }} | {{ expense.date|date:"d M Y" }}</p>
''')


def code(o):
    o.replace(M, "CATEGORIES = [", "MAX_AMOUNT = 1_000_000  # the biggest amount we accept, in rupees\nCATEGORIES = [")
    o.replace(F, "import Expense\n", "import MAX_AMOUNT, Expense\n")
    more(o)
