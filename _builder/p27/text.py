from kit import Kit

TEXT = {
    "name": "AI Language Pronunciation Assistant", "brand": "Speak Better", "app": "speaking",
    "headline": "Practise speaking, one phrase at a time",
    "subline": "Listen to a phrase, say it, and see which words were understood.",
    "subline_short": "Listen, speak and see which words to practise.",
    "about_short": "Practise speaking new languages.",
    "about_long": "This app plays a phrase, listens to you through the browser,\n   and compares the words it understood with the words of the phrase.",
    "step1": "Choose a phrase", "step1_text": "English, Hindi, French or Spanish.",
    "step2": "Listen and speak", "step2_text": "Use the microphone or type.",
    "step3_long": "See which words to practise", "step3": "See your words", "step3_text": "Correct, close and missed words.",
    "entity": "phrase", "form": "PhraseForm", "jobs_word": "phrases",
    "color": "#9d174d", "color_dark": "#831843", "color_soft": "#fdf2f8", "color_border": "#fbcfe8",
    "tests": "16 tests", "demo_steps": "sign up, open a phrase, listen, speak, explain the result, open the dashboard, open the API",
    "private_note": "Tell users that the browser may send their voice to its maker's servers.",
    "uploads_note": "SQLite data and saved attempts",
    "more": {"does one job": "does one task", "dark teal": "dark pink", "light teal": "light pink"},
}

CARD = '''        <h2 class="h5 mb-1" lang="{{ phrase.language.code }}">{{ phrase.text }}</h2>
        <p class="mb-2">{{ phrase.meaning }}</p>
        <p class="text-secondary mb-2">
          {{ phrase.language }} | {{ phrase.get_level_display }}
        </p>'''
DETAIL = '''    <p class="text-secondary">{{ phrase.language }} | {{ phrase.get_level_display }}</p>
    <h1 class="h3" lang="{{ phrase.language.code }}">{{ phrase.text }}</h1>
    <p>{{ phrase.meaning }}</p>'''

K = Kit(
    app="speaking", brand="Speak Better", Model="Phrase", Form="PhraseForm",
    e="phrase", E="Phrase", es="phrases", Es="Phrases", a_e="a phrase",
    list_title="Phrases", read_more="Open phrase", card=CARD, detail=DETAIL,
    fields='"language", "level", "text", "meaning"', widgets='"text": forms.TextInput(attrs={"placeholder": "Good morning"})',
    seed_key="text=text", color="#9d174d", tests=16,
    clean='''
    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 2:
            raise forms.ValidationError("Please write at least 2 words.")
        return text
''',
)
