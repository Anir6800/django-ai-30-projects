from kit import Kit

TEXT = {
    "name": "Smart Document Summarizer", "brand": "Smart Summary", "app": "docs",
    "headline": "Read a long document in one minute",
    "subline": "Upload a PDF, Word or text file, then get a summary, keywords and questions.",
    "subline_short": "Get a summary, keywords and questions from any document.",
    "about_short": "Make long documents short.",
    "about_long": "This app reads the text of a document, finds the most important sentences,\n   and shows a short summary with keywords and practice questions.",
    "step1": "Add a document", "step1_text": "PDF, Word, text file or pasted text.",
    "step2": "Choose the length", "step2_text": "Short, medium or long summary.",
    "step3_long": "Read the summary and keywords", "step3": "Read the summary", "step3_text": "With keywords and questions.",
    "entity": "document", "form": "DocumentForm", "jobs_word": "documents",
    "color": "#b45309", "color_dark": "#92400e", "color_soft": "#fffbeb", "color_border": "#fde68a",
    "tests": "17 tests", "demo_steps": "sign up, upload the sample PDF, make a summary, open the dashboard, open the API",
    "private_note": "Do not upload private documents, such as identity cards, to a college demo.",
    "uploads_note": "SQLite data and uploaded documents",
    "more": {"does one job": "does one task", "dark teal": "dark brown", "light teal": "light yellow"},
}

CARD = '''        <h2 class="h5 mb-1">{{ document.title }}</h2>
        <p class="text-secondary mb-2">
          {{ document.category }} | {{ document.text|wordcount }} words
        </p>
        <p>{{ document.text|truncatewords:18 }}</p>'''
DETAIL = '''    <h1 class="h3">{{ document.title }}</h1>
    <p class="text-secondary">
      {{ document.category }} | {{ document.text|wordcount }} words | Added {{ document.created_at|date:"d M Y" }}
    </p>
    {{ document.text|linebreaks }}'''

K = Kit(
    app="docs", brand="Smart Summary", Model="Document", Form="DocumentForm",
    e="document", E="Document", es="documents", Es="Documents", a_e="a document",
    list_title="Documents", read_more="Read document", card=CARD, detail=DETAIL,
    fields='"title", "category", "text"', widgets='"text": forms.Textarea(attrs={"rows": 10})',
    seed_key="title=title", color="#b45309", tests=17,
    clean='''
    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text
''',
)
