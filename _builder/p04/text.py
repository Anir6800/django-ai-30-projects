from kit import Kit

TEXT = {
    "name": "Voice Lecture-to-Notes Converter", "brand": "Lecture Notes", "app": "lectures",
    "headline": "Turn a long lecture into short notes",
    "subline": "Upload audio or paste the text of a lecture, then get a summary, notes and a quiz.",
    "subline_short": "Get a summary, notes and a quiz from any lecture.",
    "about_short": "Turn lectures into notes.",
    "about_long": "This app reads the text of a lecture, finds the most important sentences,\n   and makes a summary, notes with headings and a short quiz.",
    "step1": "Add a lecture", "step1_text": "Audio file or pasted text.",
    "step2": "Make notes", "step2_text": "Summary and clear headings.",
    "step3_long": "Test yourself with a quiz", "step3": "Take the quiz", "step3_text": "Check what you remember.",
    "entity": "lecture", "form": "LectureForm", "jobs_word": "lectures",
    "color": "#1d4ed8", "color_dark": "#1e3a8a", "color_soft": "#eff6ff", "color_border": "#bfdbfe",
    "tests": "18 tests", "demo_steps": "sign up, open a sample lecture, make notes, take the quiz, open the dashboard, open the API",
    "private_note": "Ask your teacher before you record a lecture. Do not upload private talks to a college demo.",
    "uploads_note": "SQLite data and uploaded audio files",
    "more": {"does one job": "does one task", "dark teal": "dark blue", "light teal": "light blue"},
}

CARD = '''        <h2 class="h5 mb-1">{{ lecture.title }}</h2>
        <p class="text-secondary mb-2">{{ lecture.subject }}</p>
        <p>{{ lecture.transcript|truncatewords:18 }}</p>'''
DETAIL = '''    <h1 class="h3">{{ lecture.title }}</h1>
    <p class="text-secondary">
      {{ lecture.subject }} | Added {{ lecture.created_at|date:"d M Y" }}
    </p>
    {{ lecture.transcript|linebreaks }}'''

K = Kit(
    app="lectures", brand="Lecture Notes", Model="Lecture", Form="LectureForm",
    e="lecture", E="Lecture", es="lectures", Es="Lectures", a_e="a lecture",
    list_title="Lectures", read_more="Read lecture", card=CARD, detail=DETAIL,
    fields='"title", "subject", "transcript"', widgets='"transcript": forms.Textarea(attrs={"rows": 10})',
    seed_key="title=title", color="#1d4ed8", tests=18,
    clean='''
    def clean_transcript(self):
        text = self.cleaned_data["transcript"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text
''',
)
