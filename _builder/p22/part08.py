from common import form_page, lesson8
from text import P

def code(o):
    form_page(o, P, '''
class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["title", "category", "condition", "age_years", "original_price",
                  "price", "area", "description", "contact"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
''')
    o.replace("market/templates/market/product_list.html", '''Products</h1>
''', '''Products</h1>
  <a class="btn btn-brand" href="{% url 'product_create' %}">Sell something</a>
''')

LESSON = lesson8(P, "Product", "The form asks for the title, category, condition, age, two prices, area, description and contact", "Add a placeholder text to the title field.", form_lines=6)
LESSON["code"][0][4][:] = ["Only the listed `fields` appear.", "`category` becomes a dropdown because it is a ForeignKey.", "The validators of the model also work in the form."]
