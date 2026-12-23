from common import EDIT_LINKS, edit_delete, fill, lesson9
from text import P

def code(o):
    o.append("market/forms.py", '''
    def clean_price(self):
        price = self.cleaned_data["price"]
        original_price = self.cleaned_data.get("original_price")
        if original_price and price > original_price:
            raise forms.ValidationError("A used item cannot cost more than a new one.")
        return price
''')
    edit_delete(o, P)
    o.replace("market/templates/market/product_detail.html", "    {{ product.description|linebreaks }}\n", "    {{ product.description|linebreaks }}\n" + fill(EDIT_LINKS, P))

LESSON = lesson9(P, "Your own rule", "Complete the CRUD features and check that the price makes sense.", "clean_price", 6,
    "A price above the new price shows an error", "Do not accept a price that is higher than the price when new.",
    "A price that is too high is refused with a clear message", "Do not accept a title that has only capital letters.")
LESSON["code"][0][4][:] = ["The name must be `clean_` plus the field name.", "`original_price` comes earlier in the field list, so it is already checked.", "Always return the cleaned value."]
