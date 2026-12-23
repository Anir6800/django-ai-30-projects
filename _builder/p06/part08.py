from common import form_page, lesson8
from text import P

def code(o):
    form_page(o, P, '''
class DiseaseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Disease
        fields = ["crop", "name", "main_sign", "signs", "care"]
        widgets = {
            "signs": forms.Textarea(attrs={"rows": 3}),
            "care": forms.Textarea(attrs={"rows": 3}),
        }
''')
    o.replace("plantcare/templates/plantcare/disease_list.html", '''Plant diseases</h1>
''', '''Plant diseases</h1>
  <a class="btn btn-brand" href="{% url 'disease_create' %}">Add disease</a>
''')

LESSON = lesson8(P, "Disease", "The form shows Crop, Name, Main sign, Signs and Care", "Add a placeholder text to the name field.", form_lines=8)
LESSON["code"][0][4][:] = ["Only the listed `fields` appear.", "`crop` becomes a dropdown because it is a ForeignKey.", "`widgets` makes the text boxes smaller."]
