from kit import Kit

TEXT = {
    "name": "AI News Summary and Bias Detector", "brand": "Fair Reader", "app": "news",
    "headline": "See how a news story is written",
    "subline": "Paste a story, read a short summary, and see words that show feelings or only one side.",
    "subline_short": "Get a short summary and see emotional or one-sided words.",
    "about_short": "Read news with open eyes.",
    "about_long": "This app makes a short summary of a news story and marks emotional,\n   absolute and one-sided words. It shows language signs, not truth.",
    "step1": "Add a story", "step1_text": "Paste text or the text of an RSS feed.",
    "step2": "Check the words", "step2_text": "Marked words come with a reason.",
    "step3_long": "Read the summary and decide yourself", "step3": "Decide yourself", "step3_text": "Signs in the language are not proof.",
    "entity": "article", "form": "ArticleForm", "jobs_word": "articles",
    "color": "#334155", "color_dark": "#1e293b", "color_soft": "#f1f5f9", "color_border": "#cbd5e1",
    "tests": "18 tests", "demo_steps": "sign up, open a sample article, check it, explain the marked words, open the dashboard, open the API",
    "private_note": "News text belongs to the newspaper. Paste it only for study, and do not publish it again on a public site.",
    "uploads_note": "SQLite data",
    "more": {"does one job": "does one task", "dark teal": "dark grey", "light teal": "light grey"},
}

CARD = '''        <h2 class="h5 mb-1">{{ article.title }}</h2>
        <p class="text-secondary mb-2">
          {{ article.source_name }} | {{ article.category }}
        </p>
        <p>{{ article.text|truncatewords:18 }}</p>'''
DETAIL = '''    <h1 class="h3">{{ article.title }}</h1>
    <p class="text-secondary">
      {{ article.source_name }} | {{ article.category }} | Added {{ article.created_at|date:"d M Y" }}
    </p>
    {{ article.text|linebreaks }}'''

K = Kit(
    app="news", brand="Fair Reader", Model="Article", Form="ArticleForm",
    e="article", E="Article", es="articles", Es="Articles", a_e="an article",
    list_title="Articles", read_more="Read article", card=CARD, detail=DETAIL,
    fields='"title", "source_name", "category", "text"', widgets='"text": forms.Textarea(attrs={"rows": 10})',
    seed_key="title=title", color="#334155", tests=18,
    clean='''
    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text.split()) < 50:
            raise forms.ValidationError("Please write at least 50 words.")
        return text
''',
)
