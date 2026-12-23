from common import *

code, LESSON = part8(
    fields='["title", "goal", "code"]', widgets='widgets = {"code": forms.Textarea(attrs={"rows": 10})}',
    shows="Title, What should it do? and Python code", empty_name="title")
