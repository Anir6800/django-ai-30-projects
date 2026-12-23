P = {
    "app": "reviews", "brand": "Review Detector", "color": "#4338ca",
    "e": "review", "E": "Review", "F": "ReviewForm", "Q": "ReviewQuerySet", "v": "review", "vs": "reviews", "rel": "reviews",
    "eh": "review", "Eh": "Review", "ah": "a review", "es": "reviews", "Es": "Reviews", "url": "reviews",
    "r": "check", "R": "Check", "rs": "checks", "Rh": "Check", "n_tests": 17,
}
TEXT = {
    "name": "Fake Product Review Detector", "brand": P["brand"], "app": "reviews",
    "headline": "Spot suspicious product reviews",
    "subline": "Check a review for warning signs, such as copied text or too many sales words, and see every reason.",
    "subline_short": "Check a review and see every warning sign.",
    "about_short": "Find suspicious signs in product reviews.",
    "about_long": "This app reads a product review, looks for warning signs such as copied text,\n   and explains each reason. It shows suspicious signs. It never proves that a review is fake.",
    "step1": "Add a review", "step1_text": "Type one or import a CSV file.",
    "step2": "Run the check", "step2_text": "Rules and a small model read it.",
    "step3_long": "See the reasons", "step3": "See the reasons", "step3_text": "Get a score and every sign found.",
    "entity": "review", "form": "ReviewForm", "jobs_word": "reviews",
    "color": P["color"], "color_dark": "#312e81", "color_soft": "#eef2ff", "color_border": "#c7d2fe",
    "tests": f"{P['n_tests']} tests", "demo_steps": "sign up, import the sample CSV file, check a review, open the dashboard, open the API",
    "private_note": "Reviews can contain names. Use made-up reviews for a college demo.",
    "uploads_note": "SQLite data and saved checks",
    "more": {"does one job": "does one piece of work", "link to your resume": "link to your CV", "dark teal": "dark indigo", "light teal": "light indigo"},
}
