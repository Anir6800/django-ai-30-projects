from common import *

code, LESSON = part8(
    fields='["product", "rating", "text"]', widgets='widgets = {"text": forms.Textarea(attrs={"rows": 6})}',
    shows="Product, Rating and Review text", empty_name="product")
