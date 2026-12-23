from common import EDIT_LINKS, edit_delete, fill, lesson9
from text import P

def code(o):
    o.replace("captions/forms.py", "from django import forms\n", "import re\n\nfrom django import forms\n")
    o.replace("captions/forms.py", '''

class PostForm(''', '''
MAX_HASHTAGS = 10


def tidy_hashtags(text):
    """Turns "travel, #Trip travel" into "#travel #trip"."""
    words = re.findall(r"\\w+", text.lower())
    return [f"#{word}" for word in dict.fromkeys(words)]  # dict.fromkeys removes repeats


class PostForm(''')
    o.append("captions/forms.py", '''
    def clean_hashtags(self):
        tags = tidy_hashtags(self.cleaned_data["hashtags"])
        if len(tags) > MAX_HASHTAGS:
            raise forms.ValidationError(f"Please use at most {MAX_HASHTAGS} hashtags.")
        return " ".join(tags)
''')
    edit_delete(o, P)
    o.replace("captions/templates/captions/post_detail.html", '''    <p class="hashtags">{{ post.hashtags }}</p>
''', '''    <p class="hashtags">{{ post.hashtags }}</p>
''' + fill(EDIT_LINKS, P))

LESSON = lesson9(P, "Clean the hashtags", "Complete the CRUD features and clean the hashtags before they are saved.", "clean_hashtags", 5,
    "`Travel, trip travel` is saved as `#travel #trip`", "Clean the hashtags and allow at most 10.",
    "More than 10 hashtags are refused with a clear message", "Do not allow a caption without any letters.")
LESSON["code"].insert(0, ("captions/forms.py", "def tidy_hashtags", 4, "Tidy up what the user typed", ["`\\w+` finds each word and ignores commas and # signs.", "`dict.fromkeys` removes repeated words and keeps the order."]))
LESSON["outcomes"][2] = "Clean user input before saving"
