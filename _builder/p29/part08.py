from common import form_page, lesson8
from text import P

def code(o):
    form_page(o, P, '''
class PlantForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Plant
        fields = ["name", "local_name", "plant_type", "leaf_shape", "leaf_edge",
                  "leaf_size", "leaf_smell", "leaf_colour", "care"]
        widgets = {"care": forms.Textarea(attrs={"rows": 3})}
''')
    o.replace("plantid/templates/plantid/plant_list.html", '''Plants</h1>
''', '''Plants</h1>
  <a class="btn btn-brand" href="{% url 'plant_create' %}">Add plant</a>
''')

LESSON = lesson8(P, "Plant", "The form shows the names, the plant type, five leaf questions and Care", "Add a placeholder text to the name field.", form_lines=6)
LESSON["code"][0][4][:] = ["Only the listed `fields` appear.", "Fields with `choices` become dropdowns.", "`widgets` makes the text box smaller."]
