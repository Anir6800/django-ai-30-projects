from common import *

code, LESSON = part8(
    fields='["note", "category", "amount", "date"]',
    widgets='widgets = {"date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}',
    shows="What did you buy, Category, Amount and Date", empty_name="amount",
    extra="Add an example text such as 250.00 to the amount field.")
