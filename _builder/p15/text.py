from kit import Kit

K = Kit(app="journal", brand="Wellness Journal", ent="entry", ents="entries", Model="Entry", Form="EntryForm", url="entries",
        label="entry", labels="entries", a_label="an entry", Label="Entry", Menu="Journal",
        browse="Open the journal", heading="Journal", color="#1d6f8a")

TEXT = {
    "name": "Mental Wellness Journal", "brand": "Wellness Journal", "app": "journal",
    "headline": "A quiet place for your thoughts",
    "subline": "Write how you feel, keep it private, and notice what helps you on good days.",
    "subline_short": "Write how you feel and keep it private.",
    "about_short": "A private mood journal.",
    "about_long": "This app keeps a private journal, shows patterns in your mood\n   and suggests small, safe activities. It is not a medical tool and does not diagnose anything.",
    "step1": "Check in", "step1_text": "Choose your mood and write a few lines.",
    "step2": "Keep it private", "step2_text": "Only you can open it. A PIN is optional.",
    "step3_long": "Notice your patterns", "step3": "Notice patterns", "step3_text": "See which words appear on better days.",
    "entity": "entry", "form": "EntryForm", "jobs_word": "entries", "add_url": "/entries/add/",
    "color": "#1d6f8a", "color_dark": "#134e63", "color_soft": "#eff8fb", "color_border": "#b9dfe9",
    "tests": "18 tests", "demo_steps": "sign up, write an entry, open the patterns, set a PIN, export the data, open the API",
    "private_note": "A journal is very personal. Use made-up entries for a college demo.",
    "uploads_note": "SQLite data and journal entries",
    "more": {
        "dark teal": "dark blue", "light teal": "light blue", "that does one job": "that does one task",
        "What is the job of": "What is the work of", "add the link to your resume": "add the link to your portfolio",
        "Resumes are personal data": "Journals are personal data", "/jobs/": "/entries/",
    },
}
