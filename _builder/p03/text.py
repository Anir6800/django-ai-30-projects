from kit import Kit

TEXT = {
    "name": "AI Mock Interview Room", "brand": "Mock Interview Room", "app": "interview",
    "headline": "Practise your interview before the real one",
    "subline": "Answer five questions by voice or typing and see which points you missed.",
    "subline_short": "Answer real-style questions and get a score.",
    "about_short": "Practise interview questions.",
    "about_long": "This app asks five interview questions, checks each answer for key points,\n   length and filler words, and tells you what to improve.",
    "step1": "Choose a role", "step1_text": "Python, web, data or HR.",
    "step2": "Answer 5 questions", "step2_text": "Speak or type your answer.",
    "step3_long": "See your score and tips", "step3": "See your score", "step3_text": "Get missed points and tips.",
    "entity": "question", "form": "QuestionForm", "jobs_word": "questions",
    "color": "#4338ca", "color_dark": "#312e81", "color_soft": "#eef2ff", "color_border": "#c7d2fe",
    "tests": "17 tests", "demo_steps": "sign up, start an interview, answer five questions, open the dashboard, open the API",
    "private_note": "Interview answers are personal. Do not type real private details in a college demo.",
    "uploads_note": "SQLite data and saved interviews",
    "more": {"does one job": "does one task", "dark teal": "dark indigo", "light teal": "light indigo"},
}

CARD = '''        <h2 class="h6 mb-2">{{ question.text }}</h2>
        <p class="text-secondary mb-2">
          {{ question.role }} | {{ question.get_level_display }}
        </p>'''
DETAIL = '''    <p class="text-secondary">{{ question.role }} | {{ question.get_level_display }}</p>
    <h1 class="h4">{{ question.text }}</h1>
    <h2 class="h6 mt-4">Key points of a good answer</h2>
    <p>{{ question.key_points }}</p>'''

K = Kit(
    app="interview", brand="Mock Interview Room", Model="Question", Form="QuestionForm",
    e="question", E="Question", es="questions", Es="Questions", a_e="a question",
    list_title="Interview questions", read_more="See key points", card=CARD, detail=DETAIL,
    fields='"role", "level", "text", "key_points"',
    widgets='"text": forms.Textarea(attrs={"rows": 3}),\n                   "key_points": forms.Textarea(attrs={"rows": 3})',
    seed_key="text=text", color="#4338ca", tests=17,
    clean='''
    def clean_key_points(self):
        points = [p.strip() for p in self.cleaned_data["key_points"].split(",") if p.strip()]
        if len(points) < 2:
            raise forms.ValidationError("Please write at least 2 key points with commas.")
        return ", ".join(points)
''',
)
