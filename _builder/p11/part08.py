from common import form_page, lesson8
from text import P

def code(o):
    form_page(o, P, '''
class PostForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "topic", "mood", "caption", "hashtags"]
        help_texts = {"hashtags": "Example: #travel #weekend"}
        widgets = {"caption": forms.Textarea(attrs={"rows": 3})}
''')
    o.replace("captions/templates/captions/post_list.html", '''Posts</h1>
''', '''Posts</h1>
  <a class="btn btn-brand" href="{% url 'post_create' %}">New post</a>
''')

LESSON = lesson8(P, "Post", "The form shows Title, Topic, Mood, Caption and Hashtags", "Add a placeholder text to the title field.", form_lines=6)
LESSON["code"][0][4][:] = ["Only the listed `fields` appear.", "`topic` becomes a dropdown because it is a ForeignKey.", "`help_texts` shows a small hint under the field."]
